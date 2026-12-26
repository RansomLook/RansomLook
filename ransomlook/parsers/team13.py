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
            for card in soup.select("a.li-item"):
                # .li-meta: "<icon>$300M <icon>6.15 TB", a dash when unknown
                meta = card.select_one(".li-meta").get_text("|", strip=True).split("|")
                parts = [f"{label}: {value.strip()}" for label, value in zip(("Revenue", "Data"), meta) if value.strip() != "—"]
                parts += [badge.get_text(strip=True).lstrip("★ ") for badge in card.select(".li-right .b")]
                list_div.append({
                    "title": card.select_one(".li-name").get_text(" ", strip=True),
                    "description": " | ".join(parts),
                    "link": card["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
