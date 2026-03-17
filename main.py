from pathlib import Path
import time
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from modules.ai_extractor import extract_contacts
from modules.crawler import crawl_domain
from modules.email_generator import generate_emails
from modules.exporter import export_csv
from modules.qualifier import qualifies
from modules.search_collector import collect_domains


class RunRequest(BaseModel):
    domains: Optional[List[str]] = None
    max_domains: int = Field(default=20, ge=1, le=200)
    delay_seconds: float = Field(default=1.0, ge=0.0, le=10.0)


def build_leads(domains: List[str], delay_seconds: float = 1.0) -> List[dict]:
    leads: List[dict] = []

    for domain in domains:
        print(f"Processing: {domain}")

        text, source = crawl_domain(domain)
        if not text:
            continue

        if not qualifies(text):
            continue

        contacts = extract_contacts(text)

        for contact in contacts:
            name = contact.get("name", "")
            emails = generate_emails(name, domain) if name else []

            lead = {
                "Company Name": domain,
                "Website": domain,
                "Contact Name": name,
                "Title": contact.get("title", ""),
                "Role Type": contact.get("role_type", ""),
                "Email1": emails[0] if len(emails) > 0 else "",
                "Email2": emails[1] if len(emails) > 1 else "",
                "Email3": emails[2] if len(emails) > 2 else "",
                "Source URL": source,
            }
            leads.append(lead)

        time.sleep(delay_seconds)

    return leads


def run() -> List[dict]:
    domains = collect_domains()
    leads = build_leads(domains)
    export_csv(leads)
    return leads


app = FastAPI(title="MEP Lead Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/run")
def run_lead_generation(payload: RunRequest) -> dict:
    domains = payload.domains if payload.domains else collect_domains()
    selected_domains = domains[: payload.max_domains]

    leads = build_leads(selected_domains, payload.delay_seconds)
    export_csv(leads)

    return {
        "domain_count": len(selected_domains),
        "lead_count": len(leads),
        "leads": leads,
        "csv_path": "data/mep_leads_week1.csv",
    }


FRONTEND_DIST = Path(__file__).resolve().parent / "frontend" / "dist"
INDEX_FILE = FRONTEND_DIST / "index.html"
ASSETS_DIR = FRONTEND_DIST / "assets"

if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="frontend-assets")


@app.get("/")
def serve_frontend_root():
    if INDEX_FILE.exists():
        return FileResponse(INDEX_FILE)

    return {
        "message": "Frontend not built yet. Run `npm install` and `npm run build` inside `frontend/`."
    }


@app.get("/{full_path:path}")
def frontend_fallback(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Not Found")

    requested_file = FRONTEND_DIST / full_path
    if requested_file.exists() and requested_file.is_file():
        return FileResponse(requested_file)

    if INDEX_FILE.exists():
        return FileResponse(INDEX_FILE)

    return {
        "message": "Frontend not built yet. Run `npm install` and `npm run build` inside `frontend/`."
    }


if __name__ == "__main__":
    run()
