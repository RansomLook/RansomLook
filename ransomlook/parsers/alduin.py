import os
from datetime import datetime, timezone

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

            for card in soup.find_all("article", class_="card"):
                head = card.find(class_="card-header")
                title_el = head.find(["h1", "h2", "h3", "h4"]) if head else None
                title = title_el.get_text(" ", strip=True) if title_el else ""
                if not title:
                    continue

                parts = []
                date = head.find(class_="date") if head else None
                if date and date.get_text(strip=True):
                    parts.append("Date: " + date.get_text(" ", strip=True))
                body = card.find(class_="card-body")
                para = body.find("p") if body else None
                if para and para.get_text(strip=True):
                    parts.append(para.get_text(" ", strip=True))
                time_el = card.find(attrs={"data-end": True})
                if time_el and time_el.get("data-end"):
                    try:
                        ts = datetime.fromtimestamp(int(str(time_el["data-end"])), tz=timezone.utc)
                        parts.append("Until release: " + ts.strftime("%Y-%m-%d %H:%M UTC"))
                    except ValueError:
                        pass
                footer = card.find(class_="card-footer")
                if footer:
                    locked = footer.find(class_="locked")
                    if locked and locked.get_text(strip=True):
                        parts.append(locked.get_text(" ", strip=True))

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
