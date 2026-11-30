"""Write JUnit results to the GitHub Actions job summary.

Usage: python3 scripts/ci-test-summary.py <report-url>
Reads build/test-results/test/*.xml and appends Markdown to $GITHUB_STEP_SUMMARY.
"""
import glob
import os
import sys
import xml.etree.ElementTree as ET

report_url = sys.argv[1] if len(sys.argv) > 1 else ""
total = failed = skipped = 0
seconds = 0.0
failures = []
classes = []

for path in sorted(glob.glob("build/test-results/test/*.xml")):
    suite = ET.parse(path).getroot()
    tests = int(suite.get("tests", 0))
    fails = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
    skips = int(suite.get("skipped", 0))
    total += tests
    failed += fails
    skipped += skips
    seconds += float(suite.get("time", 0))
    name = suite.get("name", "").rsplit(".", 1)[-1]
    classes.append((name, tests, fails, skips))
    for case in suite.iter("testcase"):
        problem = case.find("failure")
        if problem is None:
            problem = case.find("error")
        if problem is not None:
            message = (problem.get("message") or problem.text or "").strip().splitlines()
            failures.append((name, case.get("name", ""), message[0][:200] if message else ""))

passed = total - failed - skipped
result = "SUCCESS" if failed == 0 and total > 0 else "FAILURE"
lines = [
    "## 테스트 결과",
    "",
    f"**{result}** | 전체 {total} | 통과 {passed} | 실패 {failed} | 건너뜀 {skipped} | {seconds:.1f}초",
    "",
]
if report_url:
    lines += [f"[HTML 리포트 받기 (test-report.zip)]({report_url}) 압축을 풀고 index.html을 엽니다.", ""]
if failures:
    lines += ["### 실패한 테스트", "", "| 클래스 | 테스트 | 메시지 |", "| --- | --- | --- |"]
    for cls, test, message in failures:
        lines.append(f"| {cls} | {test} | {message.replace('|', '/')} |")
    lines.append("")
lines += ["<details><summary>클래스별 결과</summary>", "", "| 클래스 | 전체 | 실패 | 건너뜀 |", "| --- | --- | --- | --- |"]
for cls, tests, fails, skips in classes:
    lines.append(f"| {cls} | {tests} | {fails} | {skips} |")
lines += ["", "</details>", ""]

text = "\n".join(lines)
print(text)
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as out:
        out.write(text)
