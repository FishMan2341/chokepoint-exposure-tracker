"""Exact quote matching. A quote counts only if it appears word for word in the filing."""
import re

MIN_QUOTE_CHARS = 30

# Typography only: these change how a character looks, never what the sentence says.
_TYPOGRAPHY = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-",
    "\u00ad": None, "\u200b": None, "\ufeff": None,
})


def normalize(text: str) -> str:
    """Collapse whitespace and unify quote marks and dashes. Case and wording are untouched."""
    return re.sub(r"\s+", " ", text.translate(_TYPOGRAPHY)).strip()


def quote_problem(quote: str, normalized_filing: str) -> str | None:
    """Return why a quote is unacceptable, or None if it is an exact match."""
    clean = normalize(quote)
    if len(clean) < MIN_QUOTE_CHARS:
        return "too short to be evidence"
    if "..." in clean or "\u2026" in clean:
        return "contains an ellipsis, so it is not a single continuous passage"
    if clean not in normalized_filing:
        return "not found in the filing text"
    return None
