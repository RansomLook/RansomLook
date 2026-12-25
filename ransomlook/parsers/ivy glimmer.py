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
            # The site is a single page about one victim
            h1 = soup.select_one(".hero h1")
            lede = soup.select_one(".hero .lede")
            if h1 and lede:
                list_div.append(
                    {
                        "title": h1.get_text(" ", strip=True),
                        "description": " ".join(lede.get_text().split()),
                        "slug": filename,
                    }
                )
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
