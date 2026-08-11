import os

from dotenv import load_dotenv
from github import Github

load_dotenv()


def get_github_client():
    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise ValueError("GITHUB_TOKEN is not set")

    return Github(token)


def get_pull_request(repo_name, pr_number):
    github = get_github_client()
    repo = github.get_repo(repo_name)

    return repo.get_pull(pr_number)


def get_pr_diff(repo_name, pr_number):
    pr = get_pull_request(repo_name, pr_number)

    diff = []

    for file in pr.get_files():
        diff.append({
            "filename": file.filename,
            "patch": file.patch,
        })

    return diff

def post_line_comment(repo_name, pr_number, file_path, line, body):
    github = get_github_client()
    repo = github.get_repo(repo_name)
    pr = repo.get_pull(pr_number)

    commit = repo.get_commit(pr.head.sha)

    comment = pr.create_review_comment(
        body=body,
        commit=commit,
        path=file_path,
        line=line,
        side="RIGHT"
    )

    return comment
