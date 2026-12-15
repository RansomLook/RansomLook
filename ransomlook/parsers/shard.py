import os

from bs4 import BeautifulSoup

from ransomlook.default.logging import get_logger

logger = get_logger(__name__)

PARSER_NAME = __name__.split(".")[-1]


def main() -> list[dict[str, str]]:
    list_div: list[dict[str, str]] = []
    for filename in os.listdir("source"):
        if not filename.startswith(PARSER_NAME + "-"):
            continue
        try:
            with open(os.path.join("source", filename), encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")

            seen = set()
            for card in soup.select("a.card"):
                name = card.select_one(".card-name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                sub = card.select_one(".card-sub")
                if sub and sub.get_text(strip=True):
                    parts.append("Country: " + sub.get_text(" ", strip=True))
                desc = card.select_one(".card-desc")
                if desc and desc.get_text(strip=True):
                    parts.append(" ".join(desc.get_text(" ", strip=True).split()))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                href = (card.get("href") or "").strip()
                if href.startswith("/c/"):
                    entry["link"] = href
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
