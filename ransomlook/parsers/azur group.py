"""
Parser for the "Azur Group" leak site (group: azur group), server-rendered
single page.

Victims are <details data-status="..."> entries under "ls -l ./leaks":

  details[data-status]            leaked / waiting / for-sale
  summary span.name               victim name
  summary span.tag                archive size ("[800GB]")
  summary span.timer-sum          countdown, end date in data-end
  div.body > p                    description

There is no per-victim page, so no `link` is set.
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
            for entry in soup.select("details[data-status]"):
                name = entry.select_one("summary .name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title or title in seen:
                    continue
                seen.add(title)

                parts = ["Status: " + entry.get("data-status", "")]
                tag = entry.select_one("summary .tag")
                if tag:
                    parts.append("Size: " + tag.get_text("", strip=True).strip("[]"))
                timer = entry.select_one("summary .timer-sum")
                if timer and timer.get("data-end"):
                    parts.append("Deadline: " + timer["data-end"])
                for p in entry.select("div.body p"):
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
