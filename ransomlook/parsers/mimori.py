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
            for card in soup.select("#organizations div.bg-card"):
                name = card.h2
                link = card.select_one('a[href^="/organizations/"]')
                if not name or not link:
                    continue
                # The visible text is cut by the CSS, the title attribute is complete
                description = card.select_one("p.line-clamp-3")
                list_div.append({
                    "title": name.get_text(" ", strip=True),
                    "description": description.get("title", "").strip() if description else "",
                    "link": link["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
