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
            for card in soup.select("details.leak-card"):
                h3 = card.select_one("summary h3")
                title = h3.get_text(" ", strip=True) if h3 else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                meta = card.select_one("summary p.meta")
                if meta:
                    parts.append(" ".join(meta.get_text(" ", strip=True).split()))
                teaser = card.select_one("p.sum-teaser")
                if teaser:
                    parts.append(teaser.get_text(" ", strip=True))
                body_p = card.select_one("div.card-body > p")
                if body_p:
                    parts.append(" ".join(body_p.get_text(" ", strip=True).split()))

                list_div.append({
                    "title": title,
                    "description": "\n".join(p for p in parts if p),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
