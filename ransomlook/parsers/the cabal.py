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

            for item in soup.select("ol.ledger > li"):
                anchor = item.find("a")
                name_el = item.find(class_="t")
                title = name_el.get_text(" ", strip=True) if name_el else ""
                if not title:
                    continue

                parts = []
                badge = item.find(class_="badge")
                if badge and badge.get_text(strip=True):
                    parts.append(badge.get_text(" ", strip=True))
                size = item.find(class_="sz")
                if size and size.get_text(strip=True):
                    parts.append("Size: " + size.get_text(" ", strip=True))
                date = item.find(class_="dt")
                if date and date.get_text(strip=True):
                    parts.append("Date: " + date.get_text(" ", strip=True))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                href = anchor.get("href") if anchor else None
                if href and href not in ("", "#", "/"):
                    entry["link"] = href
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
