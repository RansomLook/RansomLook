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
            for card in soup.select("article.fixture"):
                title = card.select_one(".team").get_text(strip=True)  # type: ignore[union-attr]
                # Names under negotiation are masked and revealed letter by letter
                if "\u2022" in title:
                    continue
                description = card.select_one(".group-brief").get_text(strip=True)  # type: ignore[union-attr]
                list_div.append({"title": title, "description": description, "slug": filename})
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
