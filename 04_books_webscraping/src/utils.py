from urllib.parse import urljoin
from slugify import slugify

def absolute_url(base: str, href: str) -> str:
    return urljoin(base, href)

def slug(text: str) -> str:
    return slugify(text or "", lowercase=True)