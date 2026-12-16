"""Interactive regressions. Run from the repository root with python tests/check_dashboard.py.

Optional dependency: playwright 1.60.0 with its Chromium binary installed.
The isolated browser profile never reads or changes a user's review history.
Screenshots are opt-in and captured before test-only review decisions are entered.
"""
import argparse
import csv
import io
import json
import math
import sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
VIEWS = ("overview", "forecasts", "drivers", "finance", "scenarios", "review", "governance")
SIZES = (1440, 1140, 880, 768, 390, 320)


def switch(page, view):
    page.locator(f'#nav a[href="#{view}"]').click()
    page.locator(f'#nav a[aria-current="page"][href="#{view}"]').wait_for()
    assert page.locator("#heading").inner_text() != "Planning paused"


def download(page, selector):
    with page.expect_download() as request:
        page.locator(selector).click()
    return request.value.path().read_text(encoding="utf-8")


def rows(page, source):
    return list(csv.DictReader(io.StringIO(download(page, f'[data-csv="{source}"]'))))


def close(got, expected, tolerance=1e-7):
    assert math.isclose(float(got), float(expected), abs_tol=tolerance, rel_tol=0), (got, expected)


def layouts(page, screenshots):
    for width in SIZES:
        page.set_viewport_size({"width": width, "height": 1040})
        for view in VIEWS:
            switch(page, view)
            text = page.locator("#workspace").inner_text()
            assert all(term not in text for term in ("NaN", "undefined", "Infinity", "Snapshot check failed"))
            assert page.evaluate("document.body.scrollWidth") <= width, (view, width)
            assert page.locator("#workspace .panel").count()
            # Horizontal scrolling within wide financial tables is intentional.
            problems = page.evaluate("""() => {
                const nodes = [...document.querySelectorAll('.metric, .panel, .layout, #controls')];
                return nodes.filter(el => el.scrollWidth > el.clientWidth+2)
                            .map(el => [el.className, el.innerText.slice(0,30)]);
            }""")
            assert not problems, (view, width, problems)
            assert page.locator("main svg:not([role=img])").count() == 0
            assert page.evaluate("""() => Array.from(document.querySelectorAll('input,select,textarea'))
                .every(el => el.labels.length > 0 || el.ariaLabel)""")
            if screenshots and width == 1440 and view in ("overview", "drivers", "scenarios", "review"):
                page.mouse.move(0, 0)
                page.screenshot(path=APP / "screenshots" / f"{view}.png", animations="disabled")
    page.set_viewport_size({"width": 1440, "height": 1040})
    print(f"Layout checks passed on {len(VIEWS)} pages at {len(SIZES)} widths.")


def check_results(page):
    switch(page, "overview")
    slider = page.locator(".scrub input")
    initial = page.locator(".scrub output").inner_text()
    slider.press("ArrowLeft")
    assert page.locator(".scrub output").inner_text() != initial
    assert slider.evaluate("el => getComputedStyle(el).outlineStyle") != "none"
    note = page.locator(".panel").filter(has=page.locator("#save-note")).locator(":scope > p")
    assert note.inner_text() in download(page, "#save-note")
    switch(page, "forecasts")
    for h in (1, 3, 6):
        page.locator(f"#h-{h}").press("Enter")
        page.locator("#period").select_option("0")
        page.locator("#model").select_option("naive")
        forecasts = rows(page, "forecasts")
        totals = rows(page, "scores")
        for r in forecasts:
            assert int(r["h"]) == h
            assert r["model"] == "naive"
        errors = [abs(float(r["actual"])-float(r["pred"])) for r in forecasts if r["actual"]]
        close(next(r["mae"] for r in totals if r["model"] == "naive"), sum(errors)/len(errors))
        assert len(totals) == page.locator("#model option").count()
    switch(page, "drivers")
    for h in (1, 3, 6):
        page.locator(f"#h-{h}").press("Enter")
        ranks = rows(page, "drivers")
        assert all(r["permutation"] and r["ablation"] for r in ranks)
        page.locator("#driver-limit").select_option("99")
        page.locator("#inspect").select_option(index=1)
        page.locator("summary").filter(has_text="Inspect the inputs").click()
        explanation = rows(page, "attributions")
        assert len(explanation) == len(ranks)
        estimate = float(explanation[0]["base"]) + sum(float(r["phi"]) for r in explanation)
        page.locator("[data-review]").first.click()
        page.locator("#review-target").wait_for()
        assert page.locator("#review-target").input_value() == explanation[0]["target"]
        assert f"{estimate:.4f}" in page.locator("#workspace").inner_text()
        switch(page, "drivers")
    switch(page, "finance")
    statements = rows(page, "statements")
    assert len(statements) == 3
    for r in statements:
        result = float(r["revenue"])-float(r["procurement_cost"])-float(r["variable_cost"])-float(r["fixed"])
        close(result, r["operating_profit"], .01)
    assert (ROOT / "release" / "Planning.xlsx").is_file()
    print("Keyboard chart, forecasts, SHAP bridge, historical review links and P&L reconcile.")


def check_plant(page):
    reference = json.loads((ROOT / "results" / "finance.json").read_text(encoding="utf-8"))
    aliases = {"mean_spread": "spread", "tail_mean_profit": "lower_tail_mean",
               "p_below_budget": "p_below_flat", "worst_draw_profit": "worst_draw",
               "expected_shortfall_to_plan": "expected_shortfall"}
    switch(page, "scenarios")
    for case in reference["risk"]:
        page.locator(f"#h-{case['horizon']}").click()
        page.locator("#case").select_option(case["scenario"])
        sheet = rows(page, "scenario")[0]
        for key, expected in case.items():
            if key in ("scenario", "horizon"):
                continue
            close(sheet[aliases.get(key, key)], expected, 1e-8 if key.startswith("p_") else .01)
    draw_rows = rows(page, "paths")
    assert len(draw_rows) == len(reference["paths"][str(case["horizon"])])
    close(sum(float(r["operating_profit"]) for r in draw_rows)/len(draw_rows), sheet["mean_profit"], .01)
    page.locator("#reset-case").click()
    page.locator("summary").filter(has_text="Facility").click()
    page.locator("#input-utilization").fill("101")
    assert page.locator("#scenario-output .danger").count() == 1
    page.locator("#input-utilization").fill("0")
    idle = rows(page, "scenario")[0]
    assert idle["breakeven_spread"] == ""
    close(idle["operating_profit"], -float(idle["fixed"]))
    assert "No production" in page.locator("#scenario-output").inner_text()
    page.locator("#reset-case").click()
    page.locator("#input-bean_shock").fill("5")
    stress = rows(page, "scenario")[0]
    assert page.locator("#case").input_value() == "Custom"
    close(stress["bean_shock"], .05)
    base = next(r for r in reference["risk"] if r["scenario"] == "Base" and r["horizon"] == int(stress["h"]))
    assert float(stress["p_loss"]) >= float(base["p_loss"])
    print(f"Python and browser agree on {len(reference['risk'])} scenarios, including joint-tail risk.")


def check_policies(page):
    with (ROOT / "results" / "review_value.csv").open(encoding="utf-8") as file:
        comparison = {(int(r["h"]), r["policy"]): r for r in csv.DictReader(file)}
    switch(page, "review")
    for h in (1, 3, 6):
        page.locator(f"#h-{h}").click()
        policies = rows(page, "policies")
        assert len(policies) == 4
        for rule in policies:
            expected = comparison[(h, rule["policy"])]
            for field in ("mae", "regret", "improved", "worse", "worse_decision"):
                close(rule[field], expected[field], .01 if field == "regret" else 1e-7)
    print("All four simulated intervention policies match Python at all three horizons.")


def check_reviews(page):
    with (ROOT / "data" / "prices.csv").open(encoding="utf-8") as file:
        actuals = {row["month"]: float(row["spread"]) for row in csv.DictReader(file)}
    switch(page, "review")
    page.locator("#h-1").click()
    page.locator("#queue").select_option("flagged")
    assert page.locator("#review-target option").count() > 0
    page.locator("#queue").select_option("open")
    assert page.locator("#review-target").input_value() not in actuals
    page.locator("input[value=Accept]").press("Space")
    page.locator("#review-form button").click()
    assert not page.locator("#export-review").count()
    page.locator("#reason").fill("Pending quote. Preserve baseline for audit exercise.")
    page.locator("#review-form button").press("Enter")
    page.locator("#queue").select_option("recent")
    page.locator("#review-target").select_option(max(actuals))
    page.locator("input[value=Adjust]").check()
    page.locator("input[name=proposal]").fill("1.40")
    page.locator("#reason").fill("Retrospective example <b id='test-markup'>text</b>")
    page.locator("#review-form button").click()
    page.locator("input[value=Reject]").check()
    page.locator("#reason").fill("Request another quote.")
    page.locator("#review-form button").click()
    page.reload()
    audit = json.loads(download(page, "#export-review"))
    assert len(audit) == len({r["id"] for r in audit}) == 3
    assert page.locator("#test-markup").count() == 0
    cases = {r["decision"]: r for r in audit}
    pending, adjusted, rejected = (cases[k] for k in ("Accept", "Adjust", "Reject"))
    assert pending["actual"] is None and pending["original"] == pending["proposal"]
    assert rejected["proposal"] is None and rejected["revisedError"] is None
    assert rejected["original"] == adjusted["original"] and adjusted["proposedVolume"] == 600000
    actual = actuals[adjusted["target"]]
    close(adjusted["actual"], actual)
    close(adjusted["changeInAbsoluteError"], abs(1.4-actual)-abs(adjusted["original"]-actual))
    assert adjusted["sourceHash"] == adjusted["outcomeSnapshot"]
    assert all(r["created"] and r["reason"] and r["version"] for r in audit)
    print("All three local decisions survive reload. Outcomes and changed errors match the monthly CSV.")


def guardrails(browser):
    # Corrupt only the in-memory snapshot in isolated negative tests.
    for defect in ("d.prices.pop()", "d.prices[4].oil=null", "d.prices[0]=d.prices[1]",
                   "d.forecasts.filter(r=>r.model==='ml')[0].target='1900-01'"):
        page = browser.new_page()
        page.add_init_script("""let snapshot;
            Object.defineProperty(window, 'STUDY', {
                get(){return snapshot}, set(d){snapshot=d;""" + defect + """;}
            })""")
        page.goto((APP / "index.html").as_uri())
        assert page.locator("#heading").inner_text() == "Planning paused", defect
        assert not page.locator("#controls button").count()
        page.close()
    print("The app blocks stale, incomplete, duplicated and misaligned test inputs.")


def check_localhost(browser):
    # Test the same loopback-only handler as run.py without taking over the user's port.
    sys.path.insert(0, str(ROOT))
    from run import LocalHandler

    class TestHandler(LocalHandler):
        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), partial(TestHandler, directory=str(ROOT))) as server:
        url = f"http://127.0.0.1:{server.server_port}/app/index.html"
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            page = browser.new_page()
            page.goto(url)
            switch(page, "review")
            assert not page.locator("#export-review").count()
            check_reviews(page)
            switch(page, "finance")
            with page.expect_download() as request:
                page.locator('main a[download]').click()
            assert request.value.path().read_bytes() == (ROOT / "release" / "Planning.xlsx").read_bytes()
            page.close()
        finally:
            server.shutdown()
            thread.join()
    print("Loopback server passed review persistence and byte-for-byte workbook export.")


def main():
    from playwright.sync_api import sync_playwright
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1040}, reduced_motion="reduce")
        page.set_default_timeout(4500)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
        page.goto((APP / "index.html").as_uri())
        layouts(page, args.screenshots)
        check_results(page)
        check_plant(page)
        check_policies(page)
        check_reviews(page)
        assert not errors, errors
        guardrails(browser)
        check_localhost(browser)
        print(f"PASS · Chromium {browser.version} · file and localhost · no external requests in file mode")
        browser.close()


if __name__ == "__main__":
    main()
