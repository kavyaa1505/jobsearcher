import requests
import feedparser
from app.logger import logger


# ------------------------
# HELPER: DYNAMIC ROLE MATCH
# ------------------------

def role_matches(title: str, role: str) -> bool:
    """
    Check if any meaningful token from the role
    appears in the job title.
    """
    if not title or not role:
        return False

    title = title.lower()
    role_tokens = [
        token for token in role.lower().split()
        if len(token) > 2  # ignore very small words like 'of', 'in'
    ]

    return any(token in title for token in role_tokens)


# ------------------------
# RSS FETCHER
# ------------------------

def fetch_rss_jobs(source, url, role, location, limit):
    feed_url = url.format(
        role=role.replace(" ", "+"),
        location=location.replace(" ", "+")
    )

    logger.info(f"[RSS] Fetching {source} -> {feed_url}")

    feed = feedparser.parse(feed_url)
    jobs = []

    if not feed.entries:
        logger.warning(f"[RSS] No entries returned for {source}")
        return jobs

    for entry in feed.entries:
        title = entry.get("title", "")
        link = entry.get("link")

        if not link:
            continue

        # RSS feeds are already role-filtered by query
        jobs.append({
            "title": title,
            "company": entry.get("author"),
            "link": link,
            "source": source
        })

        if len(jobs) >= limit:
            break

    logger.info(f"[RSS] {source}: {len(jobs)} jobs fetched")
    return jobs


# ------------------------
# REMOTEOK API
# ------------------------

def fetch_remoteok_jobs(role, limit):
    logger.info("[RemoteOK] Fetching jobs")

    resp = requests.get("https://remoteok.com/api", timeout=20)
    data = resp.json()

    jobs = []

    for item in data:
        if not isinstance(item, dict):
            continue

        title = item.get("position", "")
        link = item.get("url")

        if not title or not link:
            continue

        if role_matches(title, role):
            jobs.append({
                "title": title,
                "company": item.get("company"),
                "link": link,
                "source": "RemoteOK"
            })

        if len(jobs) >= limit:
            break

    logger.info(f"[RemoteOK] {len(jobs)} jobs matched")
    return jobs


# ------------------------
# HACKER NEWS JOBS
# ------------------------

def fetch_hn_jobs(role, limit):
    logger.info("[HN Jobs] Fetching jobs")

    ids_resp = requests.get(
        "https://hacker-news.firebaseio.com/v0/jobstories.json",
        timeout=20
    )

    if ids_resp.status_code != 200:
        logger.error("[HN Jobs] Failed to fetch job IDs")
        return []

    ids = ids_resp.json()
    jobs = []

    for job_id in ids[:100]:
        job_resp = requests.get(
            f"https://hacker-news.firebaseio.com/v0/item/{job_id}.json",
            timeout=20
        )

        if job_resp.status_code != 200:
            continue

        job = job_resp.json()
        if not job:
            continue

        title = job.get("title", "")
        link = job.get("url")

        if not title or not link:
            continue

        if role_matches(title, role):
            jobs.append({
                "title": title,
                "company": None,
                "link": link,
                "source": "HackerNews"
            })

        if len(jobs) >= limit:
            break

    logger.info(f"[HN Jobs] {len(jobs)} jobs matched")
    return jobs
