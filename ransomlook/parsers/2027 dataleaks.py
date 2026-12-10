"""
Parser for the "2027 Dataleaks" leak site (group: 2027 dataleaks),
clearnet https://2027-dataleaks.at/, server-rendered.

Victims are ul.post-list > li:

  li > a                          victim name, href "/leak/<slug>/"
  li p.summary                    description
  li .countdown-timer             countdown ("58h left")

`link` = the "/leak/<slug>/" href, an internal HTML detail page
(title, description, download counter), and drives the per-victim
screenshot.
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
            for item in soup.select("ul.post-list > li"):
                a = item.find("a", href=True)
                title = a.get_text(" ", strip=True) if a else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                summary = item.select_one("p.summary")
                if summary:
                    parts.append(summary.get_text("\n", strip=True))
                timer = item.select_one(".countdown-timer")
                if timer and timer.get_text(strip=True):
                    parts.append("Countdown: " + timer.get_text(" ", strip=True))

                entry = {
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                }
                if a["href"].startswith("/leak/"):
                    entry["link"] = a["href"]
                list_div.append(entry)

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
