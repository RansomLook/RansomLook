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

            for card in soup.select("article.entry"):
                title_el = card.find(["h1", "h2", "h3", "h4"])
                title = title_el.get_text(" ", strip=True) if title_el else ""
                if not title:
                    continue

                parts = []
                for para in card.find_all("p", class_="copy"):
                    text = para.get_text(" ", strip=True)
                    # drop the bare "A sample is available at: <onion .7z>" line
                    if text and not text.lower().startswith("a sample is available"):
                        parts.append(text)
                deadline = card.find(class_="countdown-details")
                if deadline:
                    t = deadline.find("time")
                    if t and t.get("datetime"):
                        parts.append("Publication deadline: " + str(t["datetime"]))

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
