"""Rebuild the README's screenshots in docs/images from a generated store.

    py scripts/capture_screenshots.py [--store PATH] [--pages-only]

The store is a `teachermodel dev-simulate` store (decision 0020): 26 weeks of generated use, outside the repo. It takes
about 25 minutes to build the first time and is reused after that. Its people are generated, so nothing shown is
personal data. Needs Playwright: `py -m pip install playwright`, then `py -m playwright install chromium`.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
END = "2026-10-27"
WIDTH = 1100  # the surfaces are designed for desktop use

# (image name, a page or glob under the store, height limit in px, the heading to start from if not the top)
SHOTS = (
    ("clearance-matrix", "views/clearance-matrix.html", 1050, None),
    ("observation-form", "pages/observe--*.html", 1400, None),
    ("clearer-decision", "pages/clearer-decision-1--*.html", 960, None),
    ("calibration", "pages/calibration-score--*.html", 1200, None),
    ("quality-review", "views/quality-review.html", 480, "u4f7m"),
    ("instructor-record", "views/instructors/u4f7m.html", 760, None),
)

# The bottom of the last block that fits, so an image never ends halfway through a row or a line.
FIT = """(limit) => Math.max(...[...document.querySelectorAll('tr, p, li, h1, h2, h3, label, fieldset, section, dd')]
    .map(e => e.getBoundingClientRect().bottom + scrollY).filter(b => b <= limit)) + 1"""


def teachermodel(*args: str) -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"}
    subprocess.run([sys.executable, "-m", "teachermodel.cli", *args], check=True, env=env, stdout=subprocess.DEVNULL)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--store", type=Path, default=Path.home() / "teachermodel-demo")
    ap.add_argument("--pages-only", action="store_true", help="use the store's pages as they are")
    a = ap.parse_args()
    if not (a.store / "simulation.json").exists():
        print(f"Building the store in {a.store} (about 25 minutes) ...", flush=True)
        teachermodel("dev-simulate", "--store", str(a.store), "--end", END)
    if not a.pages_only:
        teachermodel("views", "--private-dir", str(a.store))
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": 900}, color_scheme="light", device_scale_factor=1.5)
        for name, pattern, limit, heading in SHOTS:
            found = sorted(a.store.glob(pattern))
            if not found:
                print(f"{name}: nothing matches {pattern}")
                return 1
            page.goto(found[0].resolve().as_uri())
            page.wait_for_timeout(400)
            top = 0
            if heading:
                top = page.evaluate("(t) => [...document.querySelectorAll('h2')].find(e => e.textContent.includes(t))"
                                    ".getBoundingClientRect().top + scrollY - 16", heading)
            height = page.evaluate(FIT, top + limit) - top
            page.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 0, "y": top, "width": WIDTH, "height": height},
                            full_page=True)
            print(f"{name}: {found[0].name}, {height} px")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
