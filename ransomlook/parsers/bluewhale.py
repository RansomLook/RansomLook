import os
from urllib.parse import quote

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
            for card in soup.select("#victims-grid div.victim-card"):
                title = card.select_one("h3")
                if not title:
                    continue
                name = title.get_text().strip()
                # Industry, revenue and employees. The rest is the group's own prose
                text = card.select_one("p.victim-industry")
                list_div.append({
                    "title": name.replace("[.]", "."),
                    "description": text.get_text(" ", strip=True) if text else "",
                    # No page per victim: the init_script shows only the card named in the hash
                    "link": "#" + quote(name),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
