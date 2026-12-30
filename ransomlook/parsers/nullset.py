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
            for victim in soup.select("#list div.v"):
                title = victim.select_one("div.vname")
                if not title:
                    continue
                # First line only: who the victim is. The rest details the stolen data
                text = victim.select_one("div.blurb")
                description = text.get_text().strip().split("\n")[0].strip() if text else ""
                list_div.append({
                    "title": title.get_text(" ", strip=True),
                    "description": description,
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
