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

            for card in soup.select("a.victim-card"):
                name = card.find(class_="victim-name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title:
                    continue

                parts = []
                stats = card.find(class_="card-stats")
                if stats and stats.get_text(strip=True):
                    parts.append(stats.get_text(" ", strip=True))
                cd = card.find(attrs={"data-deadline": True})
                if cd and cd.get("data-deadline"):
                    parts.append("Full publication: " + str(cd["data-deadline"]))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                if card.get("href"):
                    entry["link"] = card["href"]
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
