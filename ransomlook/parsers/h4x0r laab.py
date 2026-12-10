"""
Parser for the "h4x0r LAaB" leak site (group: h4x0r laab), server-rendered
PHP, Italian markup.

Victims are details.voce entries:

  summary span.titolo             victim name
  summary span.stato              status (NOT YET EXPOSED / EXPOSED / ON SALE)
  summary span.countdown          deadline in data-scadenza (when present)
  div.corpo .corpo-domini .dom    victim domain(s)
  div.corpo .sector               sector
  div.corpo dl.metrics            dt/dd figures (affected individuals, ...)

The page has no per-victim page (anchors are #vendita-N / #gdpr-N modals
and "EXPOSED" entries link to Mega), so no `link` is set.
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
            for entry in soup.select("details.voce"):
                name = entry.select_one("summary .titolo")
                title = name.get_text(" ", strip=True) if name else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = []
                state = entry.select_one("summary .stato")
                if state and state.get_text(strip=True):
                    parts.append("Status: " + state.get_text(" ", strip=True).replace(" - CLICK ME", ""))
                timer = entry.select_one("summary .countdown[data-scadenza]")
                if timer:
                    parts.append("Deadline: " + timer["data-scadenza"])
                domains = [d.get_text(strip=True) for d in entry.select(".corpo-domini .dom")]
                if domains:
                    parts.append("Domain: " + ", ".join(domains))
                sector = entry.select_one(".corpo .sector")
                if sector:
                    parts.append("Sector: " + sector.get_text(" ", strip=True))
                for row in entry.select(".corpo dl.metrics > div"):
                    dt, dd = row.find("dt"), row.find("dd")
                    if dt and dd:
                        parts.append(dt.get_text(" ", strip=True) + ": " + dd.get_text("", strip=True))

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
