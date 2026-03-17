import requests
from bs4 import BeautifulSoup
import time
from utils.html_cleaner import clean_html

TEAM_PATHS = [
    "/about",
    "/team",
    "/leadership",
    "/our-team",
    "/management"
]


def crawl_domain(domain):

    headers = {"User-Agent": "Mozilla/5.0"}

    for path in TEAM_PATHS:

        url = f"https://{domain}{path}"

        try:
            r = requests.get(url, headers=headers, timeout=10)

            if r.status_code != 200:
                continue

            text = clean_html(r.text)

            if len(text) > 500:
                return text, url

            time.sleep(2)

        except:
            continue

    return None, None
