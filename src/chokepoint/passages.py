"""Find the sentences a coder should read. Search terms are fixed here so the search is repeatable."""
import re

GULF_STATES = r"Bahrain|Iran|Iraq|Kuwait|Oman|Qatar|Saudi Arabia|United Arab Emirates|UAE|Middle East"
TERMS = {
    ("Hormuz", "route"): r"Hormuz|Persian Gulf|Arabian Gulf",
    ("Suez / Red Sea", "route"): r"\bSuez\b|\bRed Sea\b|Bab[- ][ae]l[- ]Mandeb|Houthi|Gulf of Aden",
    ("Panama", "route"): r"Panama Canal",
    ("Hormuz", "footprint"): GULF_STATES,
    ("Hormuz", "price"): (
        r"(?:price|cost)s? (?:of|for) (?:crude|oil|fuel|natural gas|energy|bunker|diesel|jet fuel|LNG|NGL|raw material)"
        r"|(?:crude oil|fuel|natural gas|energy|commodity|diesel|bunker|nitrogen|ammonia|urea|ethylene|feedstock|freight)"
        r" (?:price|cost|expense|rate)s?|charter rates|freight rates|spot rates"
    ),
}


def sentences(text: str) -> list[str]:
    parts: list[str] = []
    for line in text.splitlines():
        parts += re.split(r"(?<=[.;?!])\s+(?=[A-Z\u2022\u201c(])", line)
    return parts


def find(text: str) -> dict[tuple[str, str], list[str]]:
    """Unique sentences matching each term group, in filing order."""
    hits: dict[tuple[str, str], list[str]] = {key: [] for key in TERMS}
    for sentence in sentences(text):
        for key, pattern in TERMS.items():
            if re.search(pattern, sentence, 0 if key[1] == "footprint" else re.IGNORECASE):
                if sentence not in hits[key]:
                    hits[key].append(sentence)
    return hits
