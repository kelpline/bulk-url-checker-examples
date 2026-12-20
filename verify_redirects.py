"""Check a redirect map after a site migration.

redirects.csv has two columns, no header:  old_url,expected_url
Usage:  python verify_redirects.py redirects.csv
Needs:  pip install requests
"""
import csv
import sys

import requests

HEADERS = {"User-Agent": "redirect-check-script/1.0"}


def norm(url):
    return url.strip().rstrip("/").lower()


def verify(old, expected):
    try:
        resp = requests.get(old, headers=HEADERS, timeout=15, allow_redirects=True, stream=True)
        resp.close()
    except requests.exceptions.TooManyRedirects:
        return "FAIL", "redirect loop", ""
    except requests.RequestException as exc:
        return "FAIL", type(exc).__name__, ""
    hops = [r.status_code for r in resp.history]
    if resp.status_code != 200:
        return "FAIL", f"ends on HTTP {resp.status_code}", resp.url
    if norm(resp.url) != norm(expected):
        return "FAIL", "lands on the wrong page", resp.url
    if not hops:
        return "WARN", "no redirect; the old URL still answers 200", resp.url
    if len(hops) > 1:
        return "WARN", f"{len(hops)} hops {hops}; should be 1", resp.url
    if hops[0] not in (301, 308):
        return "WARN", f"temporary redirect ({hops[0]}); use 301 for a permanent move", resp.url
    return "PASS", "", resp.url


def main(path):
    counts = {"PASS": 0, "WARN": 0, "FAIL": 0}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if len(row) < 2 or not row[0].strip():
                continue
            verdict, why, landed = verify(row[0].strip(), row[1].strip())
            counts[verdict] += 1
            if verdict != "PASS":
                print(f"{verdict}  {row[0]}  ->  {landed or '-'}  ({why})")
    print(f"{counts['PASS']} pass, {counts['WARN']} warn, {counts['FAIL']} fail")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
