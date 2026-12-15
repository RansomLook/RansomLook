import json
import os
import re

from bs4 import BeautifulSoup

from ransomlook.default.logging import get_logger

logger = get_logger(__name__)

PARSER_NAME = __name__.split(".")[-1]

MODAL_RE = re.compile(r"openTextModal\((.*)\)\s*;?\s*$", re.S)


def full_description(card) -> str:
    btn = card.find("a", onclick=MODAL_RE)
    if not btn:
        return ""
    m = MODAL_RE.search(btn["onclick"])
    try:
        args = json.loads("[" + m.group(1) + "]")
        return str(args[1]).strip() if len(args) > 1 else ""
    except (ValueError, AttributeError):
        return ""


def main() -> list[dict[str, str]]:
    list_div: list[dict[str, str]] = []
    for filename in os.listdir("source"):
        if not filename.startswith(PARSER_NAME + "-"):
            continue
        try:
            with open(os.path.join("source", filename), encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")

            seen = set()
            for card in soup.select("div.grid > div.card"):
                h3 = card.find("h3")
                title = h3.get_text(" ", strip=True) if h3 else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                desc = full_description(card)
                if not desc:
                    p = card.find("p")
                    desc = p.get_text(" ", strip=True) if p else ""
                parts = [desc] if desc else []
                price = card.select_one(".price-tag")
                if price and price.get_text(strip=True) not in ("", "-"):
                    parts.append("Price: " + price.get_text(" ", strip=True))
                size = card.select_one(".size-tag")
                if size:
                    s = size.get_text(" ", strip=True)
                    if s and not s.endswith("—"):
                        parts.append(re.sub(r"^SIZE:", "Size:", s))

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
