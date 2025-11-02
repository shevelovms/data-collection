from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from .utils import absolute_url

def parse_book_list_items(html: str, base_url: str) -> List[Dict]:
    """
    Parse a category or index page with multiple book cards.
    Returns a list of dicts with minimal fields, plus a detail URL to follow.
    TODO: Fill selectors for: title, price, rating, detail_url
    """
    soup = BeautifulSoup(html, "lxml")
    results = []

    # HINTS:
    # - Cards are usually under <article class="product_pod">
    # - Title may be in <h3> -> <a title="...">
    # - Price often inside <p class="price_color">
    # - Rating encoded as classes on <p class="star-rating ...">
    # - The detail page link is the <a href="..."> under the <h3>
    for card in soup.select("article.product_pod"):
        title = card.h3.a.get("title", "").strip() if card.h3 and card.h3.a else ""
        price = (card.select_one("p.price_color") or {}).get_text(strip=True) if card.select_one("p.price_color") else ""
        rating_tag = card.select_one("p.star-rating")
        rating = None
        if rating_tag:
            # star-rating Three -> 3, etc. You can map class names to numbers
            classes = rating_tag.get("class", [])
            for name, score in {"One":1, "Two":2, "Three":3, "Four":4, "Five":5}.items():
                if name in classes:
                    rating = score
                    break
        href = card.h3.a.get("href") if card.h3 and card.h3.a else None
        detail_url = absolute_url(base_url, href) if href else None

        results.append({
            "title": title,
            "price": price,
            "rating": rating,
            "detail_url": detail_url
        })

    return results

def parse_pagination_next(html: str, base_url: str) -> Optional[str]:
    """
    If there's a 'next' page link, return its absolute URL; else None.
    HINT: look for <li class="next"> <a href="...">.
    """
    soup = BeautifulSoup(html, "lxml")
    nxt = soup.select_one("li.next > a")
    if nxt and nxt.get("href"):
        return absolute_url(base_url, nxt.get("href"))
    return None

def parse_book_detail(html: str, page_url: str) -> Dict:
    """
    Parse a single book's detail page for structured fields.
    TODO: Fill selectors for: upc, product_type, price_excl_tax, price_incl_tax,
          tax, availability, number_of_reviews, description, category, image_url
    """
    soup = BeautifulSoup(html, "lxml")

    data = {}

    # Table with key/value specs: try selecting 'table.table.table-striped'
    table = soup.select_one("table.table")
    if table:
        for row in table.select("tr"):
            th = row.select_one("th")
            td = row.select_one("td")
            if not th or not td:
                continue
            
            import re
            key_raw = th.get_text(strip=True).lower()
            key = re.sub(r"[^a-z0-9]+", "_", key_raw).strip("_")
            val = td.get_text(strip=True)
            data[key] = val

    # Description (often under #product_description + following <p>)
    desc_header = soup.select_one("#product_description")
    if desc_header:
        p = desc_header.find_next("p")
        if p:
            data["description"] = p.get_text(strip=True)

    # Category breadcrumb (e.g., ul.breadcrumb li a)
    crumbs = [li.get_text(strip=True) for li in soup.select("ul.breadcrumb li a")]
    # Typically: Home > Books > <Category>
    data["category"] = crumbs[-1] if crumbs else None

    # Image URL (relative -> absolute)
    img = soup.select_one("div.item.active img")
    if img and img.get("src"):
        data["image_url"] = absolute_url(page_url, img.get("src"))

    return data

def parse_category_links(html: str, base_url: str) -> List[Dict]:
    """
    Return [{'name': 'Travel', 'slug': 'travel_2', 'url': '...'}, ...]
    """
    soup = BeautifulSoup(html, "lxml")
    cats = []
    # Left sidebar: ul.nav-list ul li a
    for a in soup.select("ul.nav-list ul li a"):
        name = a.get_text(strip=True)
        href = a.get("href")
        if not href:
            continue
        url = absolute_url(base_url, href)
        # href looks like 'catalogue/category/books/travel_2/index.html'
        # slug is the segment before 'index.html'
        # e.g., 'travel_2'
        parts = href.rstrip("/").split("/")
        slug = parts[-2] if len(parts) >= 2 else None
        if slug:
            cats.append({"name": name, "slug": slug, "url": url})
    return cats
