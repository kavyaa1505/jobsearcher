from fastapi import FastAPI
from app.models import FetchJobsRequest, FetchJobsResponse
from app.fetcher import fetch_jobs_from_sources

app = FastAPI(
    title="Job Fetch Service",
    description="Config-driven job aggregation API",
    version="1.0.0"
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/fetch-jobs", response_model=FetchJobsResponse)
def fetch_jobs(payload: FetchJobsRequest):
    jobs = fetch_jobs_from_sources(
        role=payload.role,
        location=payload.location,
        sources=payload.sources,
        limit=payload.limit_per_source
    )

    return FetchJobsResponse(jobs=jobs)
