import requests
import os
from dotenv import load_dotenv
from utils.domain_utils import extract_domain, is_valid_domain

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

SEARCH_QUERIES = [
    "MEP engineering firm Texas",
    "Mechanical electrical plumbing consultants Florida",
    "HVAC design firm California",
    "Building services engineering Arizona",
    "MEP engineering North Carolina"
]


def search_google(query):

    url = "https://serpapi.com/search"

    params = {
        "engine": "google",
        "q": query,
        "num": 50,
        "api_key": SERPAPI_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    domains = []

    for r in data.get("organic_results", []):
        link = r.get("link")

        if link and is_valid_domain(link):
            domains.append(extract_domain(link))

    return domains


def collect_domains():

    all_domains = set()

    for query in SEARCH_QUERIES:

        print("Searching:", query)

        domains = search_google(query)

        for d in domains:
            all_domains.add(d)

    return list(all_domains)