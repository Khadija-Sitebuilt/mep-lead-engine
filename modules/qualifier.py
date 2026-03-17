KEYWORDS_REQUIRED = [
    "mep",
    "mechanical",
    "electrical",
    "plumbing"
]

BOOST_KEYWORDS = [
    "revit",
    "bim",
    "building services"
]


def qualifies(text):

    text = text.lower()

    score = 0

    for k in KEYWORDS_REQUIRED:
        if k in text:
            score += 2

    for k in BOOST_KEYWORDS:
        if k in text:
            score += 1

    return score >= 2