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
            for row in soup.select("tr.victim"):
                title = row.select_one("span.name")
                if not title:
                    continue
                # First two lines of the detail row: website and total size
                detail = row.find_next_sibling("tr", class_="detail")
                lines = [p.get_text(" ", strip=True).split(": ", 1)[-1] for p in detail.select("p")[:2]] if detail else []
                list_div.append({
                    "title": title.get_text(" ", strip=True),
                    "description": " · ".join(line for line in lines if line),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
