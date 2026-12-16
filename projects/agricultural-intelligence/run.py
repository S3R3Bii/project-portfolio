"""From the repository root: python run.py rebuild | serve | verify | refresh."""

from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from argparse import ArgumentParser
import sys, subprocess, os, webbrowser, hashlib, json

ROOT = Path(__file__).resolve().parent


def step(*args):
    print("Running", *args, flush=True)
    subprocess.run([sys.executable, "-X", "utf8", *args], check=True, cwd=ROOT)


def artifacts():
    return [
        p
        for group in ["data", "results", "app", "release"]
        for p in (ROOT / group).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")
    ]


def snapshot():
    return {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(artifacts())
    }


def rebuild(download=False):
    for name in ["results", "app", "release"]:
        (ROOT / name).mkdir(exist_ok=True)
    step("ingest.py", *(["--download"] if download else []))
    for script in ["forecast.py", "diagnose.py", "finance.py", "workbook.py", "report.py"]:
        step(script)
    step("-m", "unittest", "discover", "-s", "tests", "-v")


class LocalHandler(SimpleHTTPRequestHandler):
    # This server is a read-only viewer. Never expose .git, local downloads or review files.
    def send_head(self):
        path = Path(self.translate_path(self.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            return self.send_error(404)
        rel = path.relative_to(ROOT)
        if rel.parts[0] not in (
            "app",
            "results",
            "docs",
            "data",
            "release",
            "README.md",
            "PROTOCOL.md",
        ) or any(k.startswith(".") for k in rel.parts):
            return self.send_error(404)
        return super().send_head()


def serve(port, open_browser):
    url = f"http://127.0.0.1:{port}/app/index.html"
    with ThreadingHTTPServer(("127.0.0.1", port), partial(LocalHandler, directory=str(ROOT))) as server:
        print(url, flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument(
        "action",
        choices=["rebuild", "serve", "verify", "refresh", "all", "hashes"],
        default="serve",
        nargs="?",
    )
    args.add_argument("--core-only", action="store_true", help="Explicitly select the research build, the only mode in this distribution.")
    args.add_argument("--no-browser", action="store_true")
    args.add_argument("--port", type=int, default=8729)
    opt = args.parse_args()
    os.chdir(ROOT)
    for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
        os.environ[k] = "1"
    if opt.action in ["rebuild", "verify", "all"] and not (ROOT / ".local/worldbank.xlsx").is_file():
        args.error("First run python run.py refresh --core-only to obtain the study data.")
    if opt.action == "serve" and not (ROOT / "app/data.js").is_file():
        args.error("Run python run.py refresh --core-only before launching the local application.")
    if opt.action in ["all", "refresh", "rebuild"]:
        rebuild(download=opt.action == "refresh")
    if opt.action in ["all", "serve"]:
        serve(opt.port, not opt.no_browser)
    if opt.action == "verify":
        step("-m", "unittest", "discover", "-s", "tests", "-v")
    if opt.action == "hashes":
        print(json.dumps(snapshot(), indent=2))
