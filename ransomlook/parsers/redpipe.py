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
            for row in soup.select("tr[onclick*='/case/']"):
                title = row.select_one("td.name").get_text(" ", strip=True)
                case_id = row.select_one("td.id-col").get_text(strip=True)
                # The svg flag holds a "?" when the country is unknown
                region = row.select_one("td.flag-col").find_all(string=True, recursive=False)
                list_div.append({
                    # Fully masked name: use the case ID
                    "title": title if title.strip("█ ") else case_id,
                    "description": case_id + " · " + "".join(region).strip(),
                    "link": row["onclick"].split("'")[1],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
