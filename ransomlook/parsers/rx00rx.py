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
            # Single-victim page: the name is on the notice button
            # ("> DENTONS/SIROTE — NOTICE"). The file tree is left out.
            button = soup.select_one("#btnCase")
            if not button:
                continue
            size = soup.select_one("a.dl .small")
            deadline = soup.select_one("div.date")
            parts = [size.get_text(" ", strip=True)] if size else []
            if deadline:
                parts.append("Deadline: " + deadline.get_text(strip=True))
            list_div.append({
                "title": button.get_text(" ", strip=True).lstrip("> ").split(" — ")[0],
                "description": " | ".join(parts),
                "slug": filename,
            })
        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)
    logger.debug(list_div)
    return list_div
