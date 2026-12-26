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
            # No link: the victim page shows personal data (CRM samples)
            for row in soup.select("#ransoms-body tr"):
                sector, _, files, status = [td.get_text(" ", strip=True) for td in row.select("td")[1:5]]
                flag = row.select_one("img.country-flag")
                deadline = row.select_one("time[datetime]")
                parts = [sector, flag["alt"] if flag else "", files, status]
                if deadline:
                    parts.append("Deadline: " + deadline["datetime"])
                list_div.append({
                    "title": row.select_one("td.target").get_text(" ", strip=True),
                    "description": " | ".join(p for p in parts if p),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
