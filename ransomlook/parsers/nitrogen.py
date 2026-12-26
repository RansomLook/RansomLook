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
            for card in soup.select("div.card"):
                status = card.h2.b.extract() if card.h2.b else None  # "[ ALL STOLEN DATA ]"
                parts = [status, *card.select("p.card-text")]
                list_div.append({
                    "title": card.h2.get_text(" ", strip=True),
                    "description": "\n".join(p.get_text(" ", strip=True) for p in parts if p),
                    "link": card.select_one('a[href^="/posts/"]')["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
