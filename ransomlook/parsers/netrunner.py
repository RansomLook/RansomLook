import os
from bs4 import BeautifulSoup
from ransomlook.default.logging import get_logger

logger = get_logger(__name__)
PARSER_NAME = __name__.split(".")[-1]


def _field(card, cls):
    el = card.find("div", class_=cls)
    return el.get_text(" ", strip=True) if el else ""


def main() -> list[dict[str, str]]:
    list_div: list[dict[str, str]] = []
    for filename in os.listdir("source"):
        if not filename.startswith(PARSER_NAME + "-"):
            continue
        try:
            with open(os.path.join("source", filename), encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")

            for card in soup.find_all("div", class_="blog-item"):
                title = _field(card, "blog-item-title")
                if not title:
                    continue

                parts = []
                for label, cls in (("Website", "blog-item-info-website"),
                                   ("Location", "blog-item-info-location"),
                                   ("Stock", "blog-item-info-stock"),
                                   ("Revenue", "blog-item-info-revenue"),
                                   ("Employees", "blog-item-info-employee"),
                                   ("Status", "blog-item-info-status")):
                    value = _field(card, cls)
                    if value and value != "N/A":
                        parts.append(label + ": " + value)
                desc = _field(card, "blog-item-description")
                meta = " | ".join(parts)
                description = (meta + "\n" + desc).strip() if desc else meta

                entry = {"title": title, "description": description, "slug": filename}
                button = card.find("div", class_="blog-item-button")
                anchor = button.find("a") if button else None
                if anchor and anchor.get("href"):
                    entry["link"] = anchor["href"]
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
