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
            # No page per victim on this site, so no link
            for row in soup.select("tr.company-row"):
                title = row.select_one("a.company-name")
                if not title:
                    continue
                # Industry, revenue and data size
                cells = [td.get_text(" ", strip=True) for td in row.select("td")[:3]]
                list_div.append({
                    "title": title.get_text(" ", strip=True).rstrip("↗").strip(),
                    "description": " · ".join(cell for cell in cells if cell),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
