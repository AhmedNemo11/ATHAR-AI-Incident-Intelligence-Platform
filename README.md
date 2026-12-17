# ATHAR AI — Incident Intelligence Platform

A bilingual (Arabic/English) prototype that imports public service requests, stores reports locally, and detects potentially related reports using text similarity.

## Current scope
- Streamlit web dashboard
- NYC Open Data 311 public dataset ingestion
- SQLite storage
- Rule-based priority triage (prototype only)
- TF-IDF similarity baseline for related-report discovery
- Manual report submission
- Arabic/English UI labels

## Important limitations
This is a hackathon MVP, not an emergency-response system. Similarity scores are not proof of a common incident. Priority rules are not a validated risk model. Human review is required. NYC 311 data represents service requests directed to city agencies, not emergency dispatch records.

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Setup (macOS/Linux)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. Go to **Live data** and click **Fetch public data**.

## Data source
NYC Open Data — 311 Service Requests from 2020 to Present:
https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9

API endpoint:
https://data.cityofnewyork.us/resource/erm2-nwe9.json

## Git
```bash
git init
git add .
git commit -m "Initial ATHAR AI MVP"
```

## Planned next steps
1. Replace TF-IDF with multilingual sentence embeddings.

## Live Demao   
https://athar-ai-incident-intelligence-platform-477jg9zb3phue2imk7c9ja.streamlit.app/
3. Add time/location-aware incident correlation.
4. Add explainable risk scoring with calibrated, evaluated labels.
5. Add evidence image analysis.
6. Add tests, Docker, authentication, and deployment.
