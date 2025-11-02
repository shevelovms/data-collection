"""
Orchestrates a simple crawl of one category (then expand site-wide).
Run:
    python -m src.pipeline
"""
from pathlib import Path
from typing import Dict, List, Optional
import csv
from tqdm import tqdm
from .parse import parse_category_links

from .config import BASE_URL, DEFAULT_CATEGORY, RAW_DIR, PROCESSED_DIR
from .fetch import get
from .parse import parse_book_list_items, parse_book_detail, parse_pagination_next
from .utils import absolute_url

def save_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

import re

CURRENCY_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)")

def _num(txt: str):
    m = CURRENCY_RE.search(txt or "")
    return float(m.group(1)) if m else None

def _find_value(row: dict, *contains: str) -> str:
    """
    Return the first value whose key contains ALL substrings in `contains`
    (case-insensitive). Works even if keys contain parentheses/dots.
    """
    for k, v in row.items():
        k_norm = k.lower()
        if all(sub in k_norm for sub in contains):
            return v
    return ""

def _clean_row(row: dict) -> dict:
    # Primary price from list page, fallback to excl tax from detail page
    row["price_num"] = _num(row.get("price") or _find_value(row, "price", "excl"))

    # Numeric variants from detail table
    row["price_excl_tax_num"]  = _num(_find_value(row, "price", "excl"))
    row["price_incl_tax_num"]  = _num(_find_value(row, "price", "incl"))
    row["tax_num"]             = _num(_find_value(row, "tax"))

    # Availability like "In stock (22 available)" -> 22
    avail_txt = row.get("availability") or _find_value(row, "availability")
    m = re.search(r"(\d+)", avail_txt or "")
    row["availability_qty"] = int(m.group(1)) if m else None

    # Rating ensure int or None
    r = row.get("rating")
    row["rating"] = int(r) if isinstance(r, int) else (int(r) if str(r).isdigit() else None)

    return row

def scrape_category(category_slug: str = DEFAULT_CATEGORY) -> List[Dict]:
    """
    Step 1 — Fetch the first page of a category and parse book cards.
    Step 2 — Follow pagination to collect all list pages.
    Step 3 — For each book, fetch detail page and parse rich fields.
    """
    results: List[Dict] = []

    # 1) Build category URL (example: BASE/books/travel_2/index.html)
    category_url = absolute_url(BASE_URL, f"catalogue/category/books/{category_slug}/index.html")
    url = category_url

    while url:
        resp = get(url)
        if not resp:
            break
        html = resp.text
        # Save raw HTML for reproducibility
        out = RAW_DIR / "categories" / category_slug / f"{Path(url).name}.html"
        save_text(out, html)

        # Parse list items
        items = parse_book_list_items(html, url)

        # Enrich items with details
        for item in tqdm(items, desc=f"detail pages ({Path(url).name})"):
            if not item.get("detail_url"):
                continue
            dresp = get(item["detail_url"])
            if not dresp:
                continue
            dhtml = dresp.text
            # Save raw detail HTML
            detail_name = Path(item["detail_url"]).stem
            save_text(RAW_DIR / "details" / f"{detail_name}.html", dhtml)

            detail_data = parse_book_detail(dhtml, item["detail_url"])
            results.append(_clean_row({**item, **detail_data}))

        # Next page, if any
        url = parse_pagination_next(html, url)

    return results

def write_csv(rows: List[Dict], path: Path) -> None:
    if not rows:
        return
    keys = sorted({k for row in rows for k in row.keys()})
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

def get_all_categories() -> List[Dict]:
    """Fetch homepage and parse all category links/slugs."""
    index_url = absolute_url(BASE_URL, "index.html")
    resp = get(index_url)
    if not resp:
        print("[categories] Failed to fetch homepage")
        return []
    # Save raw (reproducibility)
    save_text(RAW_DIR / "homepage.html", resp.text)
    return parse_category_links(resp.text, BASE_URL)

def scrape_all_categories(merge: bool = True, max_passes: int = 3) -> List[Dict]:
    """
    Scrape all categories. If some return 0 rows (network hiccups),
    retry those categories up to max_passes.
    """
    all_rows: List[Dict] = []
    categories = get_all_categories()
    if not categories:
        print("[categories] None found")
        return []

    print(f"[categories] Found {len(categories)} categories")

    remaining = categories[:]
    pass_num = 1
    while remaining and pass_num <= max_passes:
        print(f"[retry] Pass {pass_num} on {len(remaining)} categories")
        next_round = []
        merged_this_pass = []

        for cat in tqdm(remaining, desc=f"categories (pass {pass_num})"):
            slug = cat["slug"]
            rows = scrape_category(slug)
            per_csv = PROCESSED_DIR / f"books_{slug}.csv"
            write_csv(rows, per_csv)
            print(f"  - {slug}: {len(rows)} rows")
            if rows:
                merged_this_pass.extend(rows)
            else:
                next_round.append(cat)

        if merge:
            all_rows.extend(merged_this_pass)

        # Prepare next pass with just the failures
        remaining = next_round
        pass_num += 1

    if remaining:
        print(f"[retry] Still failed after {max_passes} passes: {[c['slug'] for c in remaining]}")

    if merge and all_rows:
        merged_csv = PROCESSED_DIR / "books_all_categories.csv"
        write_csv(all_rows, merged_csv)
        print(f"[merge] Saved {len(all_rows)} rows to {merged_csv}")

    return all_rows

def main():
    # TODO (Lesson A): before running, inspect robots.txt manually.
    # TODO (Lesson B): run a single page fetch and confirm HTTP 200.
    # TODO (Lesson C): implement selectors inside parse.py and run the pipeline.

    from .fetch import get
    from .config import BASE_URL

    resp = get(BASE_URL)
    print("Homepage status:", resp.status_code if resp else "failed")
    # Optional: save raw HTML so we can parse from disk later
    from pathlib import Path
    (homepage_html := (Path(__file__).resolve().parents[1] / "data" / "raw" / "homepage.html")).write_text(resp.text, encoding="utf-8")
    print("Saved homepage to:", homepage_html)

    from .utils import absolute_url
    from .parse import parse_book_list_items

    cat_url = absolute_url(BASE_URL, "catalogue/category/books/travel_2/index.html")
    r = get(cat_url)
    items = parse_book_list_items(r.text, cat_url)
    print("Found", len(items), "items on first page.")
    print("First 2 items:", items[:2])  # sanity peek

    # Run ALL categories and also write a merged CSV
    all_rows = scrape_all_categories(merge=True)
    print(f"Total rows scraped: {len(all_rows)}")

if __name__ == "__main__":
    main()
