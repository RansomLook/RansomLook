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

            for row in soup.select(".toc-row"):
                title_el = row.find(class_="toc-title") or row.find("a")
                title = title_el.get_text(" ", strip=True) if title_el else ""
                if not title:
                    continue
                label = row.find(class_="toc-label")
                description = ("Date: " + label.get_text(" ", strip=True)) if label and label.get_text(strip=True) else ""
                entry = {"title": title, "description": description, "slug": filename}
                href = title_el.get("href") if title_el and title_el.name == "a" else None
                if href and href not in ("", "#", "/"):
                    entry["link"] = href
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
