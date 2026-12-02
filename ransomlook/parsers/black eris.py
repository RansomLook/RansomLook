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

            for card in soup.find_all(class_="lb-card"):
                name = card.find(class_="lb-company-name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title:
                    continue

                timer = card.find(class_="lb-card-timer")
                description = ""
                if timer:
                    tx = timer.get_text(" ", strip=True)
                    if tx:
                        description = "[%s]" % tx

                entry = {"title": title, "description": description, "slug": filename}
                href = card.get("href") if card.name == "a" else None
                if not href:
                    a = card.find("a", href=True)
                    href = a["href"] if a else None
                if href:
                    entry["link"] = href
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
