import os
import re

from bs4 import BeautifulSoup

from ransomlook.default.logging import get_logger

logger = get_logger(__name__)

PARSER_NAME = __name__.split(".")[-1]

RAW_EXT = (".zip", ".rar", ".7z", ".tar", ".gz", ".torrent", ".csv", ".txt", ".json", ".jsonl", ".pdf")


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
                href = (card.get("href") or "").strip()
                label = (card.get("aria-label") or "").strip()
                m = re.match(r"^View\s+(.+?)\s+release$", label, re.I)
                title = m.group(1) if m else label
                if not title:
                    img = card.select_one("img.card-bg")
                    title = (img.get("alt") or "").strip() if img else ""
                if not title and href:
                    title = re.sub(r"(-data)?\.html?$", "", href.rsplit("/", 1)[-1])
                if not title or title in seen:
                    continue
                seen.add(title)

                cat = card.select_one(".card-category")
                entry = {
                    "title": title,
                    "description": cat.get_text(" ", strip=True) if cat else "",
                    "slug": filename,
                }
                if href and not href.lower().endswith(RAW_EXT) and not href.startswith(("http://", "https://", "#", "javascript:")):
                    entry["link"] = href
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
