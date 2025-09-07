# github_api.py
# Ye file GitHub API ke sath interact karegi

import os
import requests
from datetime import datetime, timedelta

# Optional: GitHub token environment variable se le sakte ho
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

def get_repo_info(owner, repo):
    """Repo ki basic info (stars, forks, issues) nikalta hai"""
    url = f"https://api.github.com/repos/{owner}/{repo}"
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.json()

def get_commit_activity(owner, repo):
    """Last 52 weeks ki commit activity laata hai"""
    url = f"https://api.github.com/repos/{owner}/{repo}/stats/commit_activity"
    r = requests.get(url, headers=HEADERS)
    if r.status_code == 202:  # GitHub bolta hai 'data prepare ho raha hai'
        return None
    r.raise_for_status()
    return r.json()

def get_recent_commits(owner, repo, since_days=90):
    """Pichhle N dinon ki commits laata hai"""
    since = (datetime.utcnow() - timedelta(days=since_days)).isoformat() + "Z"
    url = f"https://api.github.com/repos/{owner}/{repo}/commits"
    params = {"since": since, "per_page": 100}
    commits = []
    page = 1
    while True:
        params["page"] = page
        r = requests.get(url, headers=HEADERS, params=params)
        r.raise_for_status()
        batch = r.json()
        if not batch:
            break
        commits.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return commits

def get_contributors(owner, repo):
    """Contributors ki list deta hai"""
    url = f"https://api.github.com/repos/{owner}/{repo}/contributors"
    params = {"per_page": 100, "anon": "true"}
    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    return r.json()
