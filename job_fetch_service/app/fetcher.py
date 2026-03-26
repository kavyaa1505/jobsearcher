import hashlib
from typing import List

from app.models import JobItem
from app.config import RSS_SOURCES
from app.feeds import (
    fetch_rss_jobs,
    fetch_remoteok_jobs,
    fetch_hn_jobs
)
from app.logger import logger


def fetch_jobs_from_sources(
    role: str,
    location: str,
    sources: List[str],
    limit: int
) -> List[JobItem]:

    role = role.lower().strip()
    location = location.lower().strip()

    all_jobs: List[JobItem] = []

    # ------------------------
    # RSS SOURCES
    # ------------------------
    for source, url in RSS_SOURCES.items():
        if source not in sources:
            continue

        rss_jobs = fetch_rss_jobs(source, url, role, location, limit)
        logger.info(f"[AGG] {source}: {len(rss_jobs)} jobs")

        for j in rss_jobs:
            all_jobs.append(
                JobItem(
                    id=hashlib.md5(j["link"].encode()).hexdigest(),
                    job_title=j["title"],
                    company=j["company"],
                    location=location,
                    apply_link=j["link"],
                    source=source
                )
            )

    # ------------------------
    # REMOTEOK
    # ------------------------
    if "RemoteOK" in sources:
        remote_jobs = fetch_remoteok_jobs(role, limit)
        logger.info(f"[AGG] RemoteOK: {len(remote_jobs)} jobs")

        for j in remote_jobs:
            all_jobs.append(
                JobItem(
                    id=hashlib.md5(j["link"].encode()).hexdigest(),
                    job_title=j["title"],
                    company=j["company"],
                    location="Remote",
                    apply_link=j["link"],
                    source="RemoteOK"
                )
            )

    # ------------------------
    # HACKERNEWS
    # ------------------------
    if "HackerNews" in sources:
        hn_jobs = fetch_hn_jobs(role, limit)
        logger.info(f"[AGG] HackerNews: {len(hn_jobs)} jobs")

        for j in hn_jobs:
            all_jobs.append(
                JobItem(
                    id=hashlib.md5(j["link"].encode()).hexdigest(),
                    job_title=j["title"],
                    company=j["company"],
                    location="Remote",
                    apply_link=j["link"],
                    source="HackerNews"
                )
            )

    logger.info(f"[FINAL] Total jobs before dedup: {len(all_jobs)}")

    # ------------------------
    # DEDUPLICATION (FIXED)
    # ------------------------
    unique = {}
    for job in all_jobs:
        key = job.apply_link.split("?")[0]
        unique[key] = job

    final_jobs = list(unique.values())
    logger.info(f"[FINAL] Total jobs after dedup: {len(final_jobs)}")

    return final_jobs
