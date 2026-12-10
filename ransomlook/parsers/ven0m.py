"""
Parser for the "VEN0M" leak site (group: ven0m), server-rendered.

Victims are <article> cards in the #leaks section (CSS class names are
hashed per build, so the parser only relies on tags and attributes):

  article > p:first-child > span   "<flag> / <sector>", "[ FULL ]" / "[ LOCKED ]"
  article h2                       victim name (absent on LOCKED cards)
  article dl > div > dt/dd         Size, Website
  div[role=dialog][aria-label="<name> information"]
                                   "More information" modal (description)

LOCKED cards carry no victim name (only "Censored" and a countdown); they
are skipped until the name is revealed. There is no per-victim page: the
"Download Main" buttons point to raw .zip archives, so no `link` is set.
"""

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
            for card in soup.find_all("article"):
                if not card.find("dl"):  # news articles, LOCKED cards
                    continue
                name = card.find("h2")
                title = name.get_text(" ", strip=True) if name else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                head = card.find("p")
                if head:
                    for span in head.find_all("span", recursive=False):
                        txt = span.get_text(" ", strip=True)
                        if txt:
                            parts.append(txt)
                for row in card.select("dl > div"):
                    dt, dd = row.find("dt"), row.find("dd")
                    if dt and dd and dd.get_text(strip=True):
                        parts.append(dt.get_text(" ", strip=True) + " " + dd.get_text(" ", strip=True))

                dialog = soup.find("div", attrs={"role": "dialog", "aria-label": title + " information"})
                if dialog:
                    for p in dialog.find_all("p"):
                        txt = p.get_text(" ", strip=True)
                        if txt:
                            parts.append(txt)

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
