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
            for card in soup.select("article.breach-card"):
                h3 = card.find("h3")
                title = h3.get_text(" ", strip=True) if h3 else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                desc = card.select_one("p.breach-description")
                if desc and desc.get_text(strip=True):
                    parts.append(desc.get_text(" ", strip=True))
                status = card.select_one(".breach-status")
                if status and status.get_text(strip=True):
                    parts.append("Status: " + status.get_text(" ", strip=True))
                top = [s for s in card.select(".breach-card-top > span") if "breach-status" not in (s.get("class") or [])]
                if top and top[-1].get_text(strip=True):
                    parts.append("Size: " + top[-1].get_text(" ", strip=True))
                footer = card.select_one(".breach-card-footer > span")
                if footer and footer.get_text(strip=True):
                    parts.append("Records: " + footer.get_text(" ", strip=True).removesuffix(" records"))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                a = card.select_one('.breach-card-footer a[href^="/publications/"]')
                if a:
                    entry["link"] = a["href"].strip()
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
