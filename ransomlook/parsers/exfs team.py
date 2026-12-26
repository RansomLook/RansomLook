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
            # Ongoing negotiations (ul.cards) only show masked names ("D*****"):
            # skipped, the real name comes with the publication (ul.log)
            for card in soup.select("ul.log > li"):
                parts = [el.get_text(" ", strip=True) for el in card.select(".when, .desc")]
                entry = {
                    "title": card.h3.get_text(" ", strip=True),
                    "description": " | ".join(parts),
                    "slug": filename,
                }
                button = card.select_one("a.btn")
                if button:
                    entry["link"] = button["href"].removeprefix(".")
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
