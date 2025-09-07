# app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from github_api import get_repo_info, get_commit_activity, get_recent_commits, get_contributors

st.set_page_config(page_title="GitHub Repo Insights", layout="wide")
st.title("GitHub Repo Insights — Simple Streamlit Dashboard")

st.markdown("**Usage:** enter repo in `owner/repo` format (eg: `streamlit/streamlit`) and click Fetch.")

repo_input = st.text_input("Enter repo (owner/repo)", value="streamlit/streamlit")
use_token = st.checkbox("Use GITHUB_TOKEN from environment (recommended if you hit rate limits)", value=False)

if st.button("Fetch data"):
    if "/" not in repo_input:
        st.error("Format should be owner/repo")
    else:
        owner, repo = repo_input.strip().split("/", 1)
        with st.spinner("Fetching data from GitHub..."):
            try:
                info = get_repo_info(owner, repo)
                st.subheader(f"{info.get('full_name', owner + '/' + repo)}")
                # Basic metrics
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Stars", info.get("stargazers_count", 0))
                c2.metric("Forks", info.get("forks_count", 0))
                c3.metric("Open issues", info.get("open_issues_count", 0))
                c4.metric("Watchers", info.get("watchers_count", 0))
                
                # Commit activity (prefer commit_activity if available)
                weeks = get_commit_activity(owner, repo)
                if weeks:
                    # weeks is list of dicts with 'week' (unix), 'total'
                    df = pd.DataFrame(weeks)
                    df['week_start'] = pd.to_datetime(df['week'], unit='s')
                    fig = px.line(df, x='week_start', y='total', title="Commits per week (last 52 weeks)")
                    st.plotly_chart(fig, use_container_width=True)
                    recent_commits_count = df['total'].sum()
                    # Simple linear trend prediction using numpy polyfit
                    y = df['total'].values
                    x = np.arange(len(y))
                    coef = np.polyfit(x, y, 1)  # degree 1
                    slope, intercept = coef[0], coef[1]
                    predicted_next = max(0, int(intercept + slope * (len(x) + 1)))
                    st.write(f"Trend slope ≈ {slope:.2f} commits/week. Predicted next week ≈ {predicted_next}")
                else:
                    # fallback: recent commits in last 90 days
                    commits = get_recent_commits(owner, repo, since_days=90)
                    st.write(f"Total commits in last 90 days: {len(commits)}")
                    if commits:
                        dfc = pd.DataFrame([{"date": c['commit']['committer']['date']} for c in commits if c.get('commit') and c['commit'].get('committer')])
                        dfc['date'] = pd.to_datetime(dfc['date'])
                        dfc_count = dfc.groupby(dfc['date'].dt.date).size().reset_index(name='count')
                        fig = px.bar(dfc_count, x='date', y='count', title="Commits per day (last 90 days)")
                        st.plotly_chart(fig, use_container_width=True)
                        recent_commits_count = len(commits)
                    else:
                        recent_commits_count = 0
                
                # Contributors
                contributors = get_contributors(owner, repo)
                st.subheader("Top contributors (first page)")
                if contributors:
                    contr_df = pd.DataFrame(contributors)
                    if "login" in contr_df.columns and "contributions" in contr_df.columns:
                        st.table(contr_df[['login', 'contributions']].head(10))
                    else:
                        st.write(contr_df.head(10))
                else:
                    st.write("No contributors data found.")
                
                # Simple health score (heuristic)
                stars = info.get('stargazers_count', 0)
                forks = info.get('forks_count', 0)
                contributors_count = len(contributors) if contributors else 0
                rc = recent_commits_count if 'recent_commits_count' in locals() else 0
                
                # Heuristic score combining metrics (log scaled to avoid huge numbers)
                import math
                score_raw = (math.log1p(stars) * 0.45 +
                             math.log1p(forks) * 0.2 +
                             math.log1p(contributors_count) * 0.2 +
                             math.log1p(rc) * 0.15)
                score = min(100, int(score_raw * 15))  # scale to 0-100
                st.metric("Repo health score (0-100)", score)
                
                # Small textual insight
                st.subheader("Quick insights")
                if score > 70:
                    st.success("Healthy repo — active and well-starred.")
                elif score > 40:
                    st.info("Moderately active repo — some activity and contributors.")
                else:
                    st.warning("Low activity / low community signals.")
                    
            except Exception as e:
                st.error(f"Error: {e}")
