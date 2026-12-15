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

            seen = set()
            for card in soup.select("article.victim-card"):
                h3 = card.find("h3")
                title = h3.get_text(" ", strip=True) if h3 else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                for row in card.select("div.meta-row"):
                    label = row.select_one(".meta-label")
                    value = row.select_one(".meta-value")
                    if not label or not value:
                        continue
                    val = " ".join(value.get_text(" ", strip=True).split())
                    if val:
                        parts.append(label.get_text(" ", strip=True) + ": " + val)

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
