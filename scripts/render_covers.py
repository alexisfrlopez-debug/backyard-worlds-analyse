#!/usr/bin/env python3
"""Rend les couvertures HTML en PDF (Playwright, 794x1123 px -> A4)."""
import os

from playwright.sync_api import sync_playwright

DL = "/home/z/my-project/download"
DATA = "/home/z/my-project/data"

COVERS = {
    "couverture_backyard_worlds.html": "cover_rapport.pdf",
    "couverture_proposition_jwst.html": "cover_proposition.pdf",
    "couverture_proposition_jwst_en.html": "cover_proposition_en.pdf",
    "couverture_preparation_phase1.html": "cover_preparation.pdf",
    "couverture_plan_sol.html": "cover_plan_sol.pdf",
    "couverture_ddt_2027.html": "cover_ddt_2027.pdf",
}

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 794, "height": 1123})
    for html, out in COVERS.items():
        page.goto(f"file://{DL}/{html}")
        page.wait_for_timeout(2500)   # polices web + rendu
        page.pdf(path=f"{DATA}/{out}", width="794px", height="1123px",
                 print_background=True, page_ranges="1")
        print(f"OK : {out} ({os.path.getsize(os.path.join(DATA, out)) / 1024:.0f} Ko)")
    browser.close()
