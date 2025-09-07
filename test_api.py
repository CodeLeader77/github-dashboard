# test_api.py
from github_api import get_repo_info

# Example repo: streamlit/streamlit
info = get_repo_info("streamlit", "streamlit")

print("Repo Name:", info["full_name"])
print("Stars:", info["stargazers_count"])
print("Forks:", info["forks_count"])
print("Open Issues:", info["open_issues_count"])
