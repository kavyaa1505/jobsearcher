from pydantic import BaseModel
from typing import List, Optional


class FetchJobsRequest(BaseModel):
    role: str
    location: str
    sources: List[str]
    limit_per_source: int = 5


class JobItem(BaseModel):
    id: Optional[str] = None
    job_title: Optional[str]
    company: Optional[str]
    location: Optional[str]
    apply_link: str
    source: str


class FetchJobsResponse(BaseModel):
    jobs: List[JobItem]
