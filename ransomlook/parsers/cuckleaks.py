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
            # No page per victim on this site, so no link (the only url is the leak itself)
            for card in soup.select("#view-breaches section.card"):
                title = card.select_one("div.card-title h1")
                if not title:
                    continue
                text = card.select_one("div.description-content h4")
                list_div.append({
                    "title": title.get_text(" ", strip=True),
                    "description": text.get_text(" ", strip=True) if text else "",
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
