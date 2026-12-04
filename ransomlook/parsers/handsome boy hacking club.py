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

            for card in soup.find_all("article", class_="card"):
                name = card.find(class_="company-name")
                title = name.get_text(" ", strip=True) if name else ""
                if not title:
                    continue

                parts = []
                state = card.find(class_="record-state")
                if state and state.get_text(strip=True):
                    parts.append(state.get_text(" ", strip=True))
                loc = card.find(class_="location")
                if loc and loc.get_text(strip=True):
                    parts.append("Location: " + loc.get_text(" ", strip=True))
                industry = card.find(class_="industry-badge")
                if industry and industry.get_text(strip=True):
                    parts.append("Industry: " + industry.get_text(" ", strip=True))
                desc = card.find(class_="card-description")
                if desc and desc.get_text(strip=True):
                    parts.append(desc.get_text(" ", strip=True))
                timer = card.find(class_="countdown-timer")
                if timer and timer.get_text(strip=True):
                    parts.append("Disclosure countdown: " + timer.get_text(" ", strip=True))

                list_div.append({
                    "title": title,
                    "description": "\n".join(parts),
                    "slug": filename,
                })

        except Exception as e:
            logger.error("Error parsing %s: %s", filename, e)

    logger.debug(list_div)
    return list_div
