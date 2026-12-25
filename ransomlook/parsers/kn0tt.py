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
            for row in soup.select("a.row"):
                title = row.select_one(".row-name").get_text(strip=True)  # type: ignore[union-attr]
                # Removed victims are renamed "Deleted 1", "Deleted 2", ...
                if title.startswith("Deleted "):
                    continue
                sector = row.select_one(".row-sector").get_text(strip=True)  # type: ignore[union-attr]
                volume = row.select_one(".row-vol").get_text(strip=True)  # type: ignore[union-attr]
                list_div.append(
                    {
                        "title": title,
                        "description": " - ".join(x for x in (sector, volume) if x),
                        "link": str(row["href"]),
                        "slug": filename,
                    }
                )
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
