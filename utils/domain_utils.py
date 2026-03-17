import tldextract

BAD_DOMAINS = [
    "yelp",
    "clutch",
    "zoominfo",
    "linkedin",
    "glassdoor",
    "indeed"
]

def extract_domain(url):
    ext = tldextract.extract(url)
    return f"{ext.domain}.{ext.suffix}"

def is_valid_domain(url):
    for bad in BAD_DOMAINS:
        if bad in url.lower():
            return False
    return True