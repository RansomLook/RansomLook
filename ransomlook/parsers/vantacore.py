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
            for card in soup.select("div.MuiCard-root"):
                name = card.select_one('a[href^="/post/"]')
                if not name:
                    continue
                parts = [card.p.get_text(" ", strip=True)] if card.p else []
                website = card.select_one('a[href^="http"]')
                if website:
                    parts.append("Website: " + website["href"])
                # Three unlabelled boxes on the card, in this order
                for label, box in zip(("Revenue", "Data", "Employees"), card.select("div.MuiBox-root > div.MuiBox-root")):
                    parts.append(label + ": " + " ".join(box.get_text(" ", strip=True).split()))
                date = card.select_one("span.MuiTypography-caption")
                if date:
                    parts.append("Published: " + date.get_text(strip=True))
                list_div.append({
                    "title": name.get_text(" ", strip=True),
                    "description": " | ".join(parts),
                    "link": name["href"],
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
