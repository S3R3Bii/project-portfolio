"""Refresh the checked-in Excel model with current quotes, forecasts and caches.

The template contains formatting, input checks and native Excel formulas. The
finance engine supplies values for preview software that cannot evaluate Excel.
"""
from datetime import date
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from finance import Plant, PRICES, TONNES_PER_POUND

MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ET.register_namespace("x", MAIN[1:-1])
ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")
TEMPLATE = Path(__file__).with_name("docs") / "Planning-template.xlsx"
INPUTS = ("cap", "utilization", "fixed", "kwh", "electric", "therms", "fuel", "freight",
          "labor", "other", "inventory_basis", "annual_rate", "days", "threshold", "premium")
LINKS = (18, 35, 42, 43, 44, 46, 47, 22, 48, 50, 51, 52, 53)


def column_values(record, inputs):
    """Cell row maps for one planning column. Zero and unavailable are distinct."""
    plant = Plant(**inputs)
    month = (date.fromisoformat(record["month"] + "-01") - date(1899, 12, 30)).days
    params = {i: inputs[name] for i, name in enumerate(INPUTS, 10)}
    prices = {i: record[name] for i, name in enumerate(PRICES, 10)}
    if min(prices.values()) <= 0 or not all(map(math.isfinite, prices.values())):
        raise ValueError("Missing or invalid price")
    forecast = {
        8: month, **prices,
        14: record["bean_per_bu"], 15: record["meal_per_bu"], 16: record["oil_per_bu"],
        17: record["revenue_per_bu"], 18: record["spread"],
        **{k + 10: v for k, v in params.items()},
        35: record["volume"], 36: plant.kwh * plant.electric,
        37: plant.therms * plant.fuel, 38: plant.direct,
        39: plant.inventory_basis * plant.annual_rate * plant.days / 360,
        40: plant.variable, 41: record["overtime"], 42: record["revenue"],
        43: record["procurement_cost"], 44: record["processing_cost"],
        45: record["variable_cost"], 46: record["gross_profit"], 47: record["contribution"],
        48: record["operating_profit"], 49: record["spread"] - plant.variable,
        50: record["breakeven_bu"], 51: record["breakeven_spread"],
        52: ("No break-even" if record["breakeven_bu"] is None else
             "Feasible" if record["breakeven_feasible"] else "Over capacity"),
        53: "Ready", 56: 60, 57: 44, 58: 11, 59: TONNES_PER_POUND,
    }
    overview = {8: month, **{i: forecast[src] for i, src in enumerate(LINKS, 10)}}
    return overview, {8: month, **params, 26: "Ready"}, forecast, {8: month, **prices, 14: "Ready"}


def cells(data):
    batches = [{}, {}, {}, {}]
    records = [data["budget"], data["actual"], *(data["forecast"][h] for h in ("1", "3", "6"))]
    for col, record in zip("CDEFG", records):
        inputs = data["close_inputs" if col == "D" else "defaults"]
        for sheet, values in zip(batches, column_values(record, inputs)):
            sheet.update({col + str(k): v for k, v in values.items()})
    contributions = [item["usd"] for item in data["bridge"]]
    gap = math.fsum(contributions[:-1]) - contributions[-1]
    if len(contributions) != 8 or abs(gap) >= .005:
        raise ValueError("The close does not reconcile to the budget")
    for i, value in enumerate(contributions + [0]):
        batches[0][f"D{25 + i}"] = batches[2][f"D{63 + i}"] = value
    return {f"xl/worksheets/sheet{i}.xml": values for i, values in enumerate(batches, 1)}


def populate(sheet, updates):
    root = ET.fromstring(sheet)
    index = {cell.get("r"): cell for cell in root.iter(MAIN + "c")}
    if any(c.find(MAIN + "f") is not None and addr not in updates for addr, c in index.items()):
        raise ValueError("Template has unmapped formulas")
    for addr, value in updates.items():
        cell = index[addr]
        if value is None:
            value = "n.a."
        if not isinstance(value, str) and not math.isfinite(value):
            raise ValueError(f"Non-finite cached value at {addr}")
        cell.set("t", "str" if isinstance(value, str) else "n")
        node = cell.find(MAIN + "v")
        if node is None:
            node = ET.SubElement(cell, MAIN + "v")
        node.text = str(value)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build(data, target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    updates = cells(data)
    with ZipFile(TEMPLATE) as src, ZipFile(target, "w") as dest:
        for name in src.namelist():
            content = src.read(name)
            if name in updates:
                content = populate(content, updates[name])
            dest.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    build(json.loads(Path("results/finance.json").read_text(encoding="utf-8")), "release/Planning.xlsx")
