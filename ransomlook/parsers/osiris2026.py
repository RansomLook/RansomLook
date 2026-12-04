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
            for card in soup.select("a.co-card"):
                name = card.find(class_="co-name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                timer = card.find(class_="co-timer")
                if timer and timer.get_text(strip=True):
                    label = timer.get_text(" ", strip=True)
                    parts.append(label if label == "PUBLISHED" else "Countdown: " + label)
                country = card.find(class_="co-country")
                if country and country.get_text(strip=True):
                    parts.append("Country: " + country.get_text(" ", strip=True))
                meta = [m.get_text(" ", strip=True) for m in card.select(".co-meta span.m")]
                labels = ["Views", "Size", "Date added"]
                for lab, val in zip(labels, meta):
                    if val:
                        parts.append(lab + ": " + val)
                for fact in card.select(".co-facts span.f"):
                    txt = fact.get_text(" ", strip=True)
                    if txt:
                        parts.append(txt)

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                href = card.get("href") or ""
                if "?post=" in href and href.split("?post=", 1)[1]:
                    entry["link"] = href
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
