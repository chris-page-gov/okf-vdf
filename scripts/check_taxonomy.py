"""Reconcile the OKF risk-factor graph to every named row in the pinned GOV.UK ODS."""

import hashlib
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "research/taxonomy-v0.3.ods"
WORKBOOK_SHA256 = "eff90bc45c81f32c6392a5ead670247781821faae5af96ca5b19483723610519"
TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"


def read_sheet(table):
    for number, row in enumerate(table.findall(TABLE + "table-row"), 1):
        cells = []
        for cell in row.findall(TABLE + "table-cell"):
            value = " ".join("".join(p.itertext()) for p in cell.findall(TEXT + "p"))
            repeat = int(cell.get(TABLE + "number-columns-repeated", "1"))
            cells.extend([value] * min(repeat, 4))
        if number > 1 and cells and cells[0]:
            yield number, (cells + [""] * 4)[:4]


def check_taxonomy(nodes):
    if hashlib.sha256(WORKBOOK.read_bytes()).hexdigest() != WORKBOOK_SHA256:
        raise ValueError("Risk-factor workbook differs from the pinned edition")
    with ZipFile(WORKBOOK) as archive:
        book = ElementTree.fromstring(archive.read("content.xml"))
    tables = {t.get(TABLE + "name"): t for t in book.iter(TABLE + "table")}
    records = {}
    for route, node in nodes.items():
        if node["type"] in {"Risk category", "Risk factor"}:
            key = (node["type"], node["title"].casefold())
            if key in records:
                raise ValueError(f"Duplicate taxonomy record {key}")
            records[key] = route
    expected_routes = set()
    for name, kind in [("Risk_Categories", "Risk category"), ("Risk_Factors", "Risk factor")]:
        for number, (label, parent, categories, definition) in read_sheet(tables[name]):
            route = records[(kind, label.casefold())]
            expected_routes.add(route)
            fm = nodes[route]["frontmatter"]
            if (fm["title"], fm["x-vdf-sheet"], fm["x-vdf-row"], fm.get("x-vdf-definition", "")) != (label, name, number, definition):
                raise ValueError(f"Label, definition or worksheet locator differs on {route}")
            expected = set()
            if parent:
                predicate = "extendsFactor" if kind == "Risk factor" else "subCategoryOf"
                expected.add((predicate, records[(kind, parent.casefold())]))
            for category in filter(None, (c.strip() for c in categories.split(";"))):
                expected.add(("inCategory", records[("Risk category", category.casefold())]))
            actual = {(r["predicate"], r["target"]) for r in fm["x-vdf-relationships"]
                      if r["predicate"] in {"extendsFactor", "inCategory", "subCategoryOf"}}
            if actual != expected:
                raise ValueError(f"Taxonomy relationships differ on {route}")
    if expected_routes != set(records.values()):
        raise ValueError("The bundle and workbook have different taxonomy inventories")
