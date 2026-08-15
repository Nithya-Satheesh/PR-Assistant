import json
import os
from pathlib import Path

from github_client import get_pr_diff, get_pull_request, post_line_comment
from llm_client import review_code

REPO = os.getenv("REPO_NAME", "Nithya-Satheesh/financehub")
PR_NUMBER = int(os.getenv("PR_NUMBER", "1"))

# 1. Get PR diff
files = get_pr_diff(REPO, PR_NUMBER)
diff = ""

for file in files:
    diff += f"\n\nFILE: {file['filename']}\n"
    diff += file["patch"] or ""


# 2. Send diff to Gemini
print("Sending PR diff to AI...\n")

result = review_code(diff)


# 3. Save AI response locally
Path("review.json").write_text(
    json.dumps(result, indent=2),
    encoding="utf-8"
)

print("Review saved to review.json")


# 4. Get PR
pr = get_pull_request(REPO, PR_NUMBER)


# 5. Get existing review comments
existing_comments = list(pr.get_review_comments())

existing_ai_comments = {
    comment.body
    for comment in existing_comments
    if comment.body and "🤖 AI Code Review" in comment.body
}


# 6. Print issues
print("\nIssues found:")

for issue in result["issues"]:
    print(
        f"{issue['severity']} | "
        f"{issue['file']}:{issue['line']} | "
        f"{issue['title']}"
    )


# 7. Count issues
critical = 0
warning = 0
suggestion = 0


# 8. Post line-level comments
for issue in result["issues"]:

    if issue["severity"] == "critical":
        emoji = "🔴"
        critical += 1

    elif issue["severity"] == "warning":
        emoji = "🟠"
        warning += 1

    else:
        emoji = "🔵"
        suggestion += 1


    comment = f"""🤖 AI Code Review

{emoji} **{issue['title']}**

**Problem:** {issue['problem']}

**Why:** {issue['why']}

**Suggested fix:** {issue['fix']}
"""


    # Don't post the same comment again
    if comment in existing_ai_comments:
        print(
            f"Skipping duplicate: "
            f"{issue['file']}:{issue['line']}"
        )
        continue


    print(
        f"Posting comment: "
        f"{issue['file']}:{issue['line']}"
    )


    post_line_comment(
        REPO,
        PR_NUMBER,
        issue["file"],
        issue["line"],
        comment
    )


# 9. Print summary
print("\n" + "=" * 50)
print("🤖 AI REVIEW SUMMARY")
print("=" * 50)

print(f"🔴 Critical:   {critical}")
print(f"🟠 Warning:    {warning}")
print(f"🔵 Suggestion: {suggestion}")
print(f"📊 Total:      {len(result['issues'])}")