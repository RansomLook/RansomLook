import os
import re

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
            for card in soup.select("article.card"):
                h3 = card.find("h3")
                title = h3.get_text(" ", strip=True) if h3 else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                headline = card.select_one(".card-headline")
                if headline and headline.get_text(strip=True):
                    parts.append(headline.get_text(" ", strip=True))
                cid = card.select_one(".card-id")
                if cid and cid.get_text(strip=True):
                    parts.append("ID: " + cid.get_text(strip=True))
                badge = card.select_one(".badge")
                if badge and badge.get_text(strip=True):
                    parts.append("Status: " + badge.get_text(" ", strip=True))
                for row in card.select("dl.card-meta > div"):
                    dt, dd = row.find("dt"), row.find("dd")
                    if dt and dd and dd.get_text(strip=True):
                        parts.append(dt.get_text(strip=True).capitalize() + ": " + " ".join(dd.get_text(" ", strip=True).split()))
                tags = [c.get_text(strip=True) for c in card.select(".card-tags .chip") if c.get_text(strip=True)]
                if tags:
                    parts.append("Tags: " + ", ".join(tags))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                data_id = (card.get("data-id") or "").strip()
                if re.fullmatch(r"TMPST-\d+", data_id, re.I):
                    entry["link"] = "#" + data_id
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
