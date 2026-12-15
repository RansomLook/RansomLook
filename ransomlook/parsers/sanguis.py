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
            for card in soup.select("a.card"):
                nm = card.select_one(".nm")
                title = nm.get_text(" ", strip=True) if nm else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                cc = card.select_one(".cc")
                if cc and cc.get_text(strip=True):
                    parts.append(cc.get_text(" ", strip=True))
                pill = card.select_one(".pill")
                if pill and pill.get_text(strip=True):
                    parts.append("Status: " + pill.get_text(" ", strip=True))
                meta = card.select_one(".meta")
                if meta:
                    for label in meta.find_all("i"):
                        value = label.next_sibling
                        val = value.strip() if isinstance(value, str) else ""
                        if val:
                            parts.append(label.get_text(strip=True).capitalize() + ": " + val)
                pr = card.select_one(".pr")
                if pr and pr.get_text(strip=True):
                    parts.append("Price: " + " ".join(pr.get_text(" ", strip=True).split()).removeprefix("ask "))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                href = (card.get("href") or "").strip()
                if href and not href.startswith(("http://", "https://", "#", "javascript:", "mailto:")):
                    entry["link"] = href
                list_div.append(entry)
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
