import json
import sys


with open("review.json", "r", encoding="utf-8") as file:
    result = json.load(file)


critical_count = sum(
    1
    for issue in result["issues"]
    if issue["severity"] == "critical"
)


print(f"Critical issues: {critical_count}")


if critical_count > 0:
    print("❌ Merge blocked: critical issues found.")
    sys.exit(1)

print("✅ Merge allowed: no critical issues found.")