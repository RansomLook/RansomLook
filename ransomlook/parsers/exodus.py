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
            # No link: a leak opens in the page, without a URL of its own
            for card in soup.select("article.leak-card"):
                parts = [el.get_text(" ", strip=True) for el in card.select(".badge, .card-meta-line, .group-chip, .card-tg")]
                list_div.append({
                    "title": card.select_one(".card-title").get_text(" ", strip=True),
                    "description": " | ".join(p.lstrip("★✈ ") for p in parts),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
