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
            for row in soup.select("article.claim-row"):
                name = row.select_one("div.c-client a")
                ref = row.select_one("a.ref")
                if not name or not ref:
                    continue
                details = row.select_one("div.c-details")
                list_div.append({
                    # The reference tells the "Redacted" claims apart
                    "title": ref.get_text(strip=True) + " " + name.get_text(" ", strip=True),
                    "description": details.get_text(" ", strip=True) if details else "",
                    "link": name["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
