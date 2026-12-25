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
            for card in soup.select("article.card"):
                title = card.select_one(".dom").get_text(strip=True)  # type: ignore[union-attr]
                description = card.select_one(".desc").get_text().strip()  # type: ignore[union-attr]
                entry = {"title": title, "description": description, "slug": filename}
                # Per-victim screenshots: enable after the first import (gate API is rate limited)
                # entry["link"] = "#" + title
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
