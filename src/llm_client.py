import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_KEY")
)


def review_code(diff):
    prompt = f"""
You are a senior software engineer reviewing a GitHub pull request.

Analyze the code diff and identify real problems.

Check:
- Bugs
- Security vulnerabilities
- Performance
- Error handling
- Coding standards
- Maintainability

Return ONLY valid JSON in this exact format:

{{
  "issues": [
    {{
      "severity": "critical",
      "file": "app.py",
      "line": 6,
      "title": "SQL Injection",
      "problem": "...",
      "why": "...",
      "fix": "..."
    }}
  ]
}}

The line must be the actual NEW file line number where the
problem occurs.

Only return a line number that exists in the provided diff.

Severity must be one of:
critical
warning
suggestion

If there are no issues:

{{
  "issues": []
}}

Keep the response concise.

CODE DIFF:
{diff}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return json.loads(response.text)