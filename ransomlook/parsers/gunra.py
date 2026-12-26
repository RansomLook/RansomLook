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
            for card in soup.select("article.company-card"):
                facts = zip(card.select("dt"), card.select("dd"), strict=False)
                list_div.append({
                    "title": card.h3.get_text(" ", strip=True),
                    "description": "\n".join(f"{k.get_text(strip=True)}: {v.get_text(' ', strip=True)}" for k, v in facts),
                    "link": card.select_one("a.company-card__action")["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
