import re

MAX_HASHTAGS = 10

# "#" must not follow a letter/digit/underscore, "&", "/" or another "#"
# (so URLs like site.com/page#top, "a#b" and HTML entities are ignored),
# and the tag can't run on into more than 50 word characters.
HASHTAG_RE = re.compile(r"(?<![\w&/#])#(\w{1,50})(?!\w)")


def is_real_tag(name):
    """A tag needs at least one letter: #1, #2024 and #_ are not hashtags."""
    return any(ch.isalpha() for ch in name)


def extract_hashtags(text, limit=None):
    """Lowercased, de-duplicated hashtag names in the order they appear."""
    names = []
    for match in HASHTAG_RE.finditer(text or ""):
        name = match.group(1)
        if not is_real_tag(name):
            continue
        name = name.lower()
        if name not in names:
            names.append(name)
    return names[:limit] if limit else names