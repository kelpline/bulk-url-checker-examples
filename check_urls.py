"""Check a list of URLs: status, redirect chain, and a plain label.

Usage:  python check_urls.py urls.txt > results.csv
Needs:  pip install requests
"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import requests

HEADERS = {"User-Agent": "link-check-script/1.0"}
TIMEOUT = 15
MAX_REDIRECTS = 10


def label(status):
    if 200 <= status < 300:
        return "ok"
    if status in (404, 410):
        return "broken"
    if status in (401, 403, 429):
        return "blocked"  # the server refused a script; a browser may still get the page
    return "server_error" if status >= 500 else "client_error"


def fetch(session, method, url):
    # stream=True so a GET does not download the whole body
    resp = session.request(method, url, headers=HEADERS, timeout=TIMEOUT,
                           allow_redirects=False, stream=True)
    resp.close()
    return resp


def check(url):
    chain, current, method = [], url, "HEAD"
    with requests.Session() as session:
        try:
            while True:
                resp = fetch(session, method, current)
                # Some servers reject HEAD or answer it wrongly. Ask again with GET before believing an error.
                if method == "HEAD" and resp.status_code >= 400:
                    method = "GET"
                    resp = fetch(session, method, current)
                location = resp.headers.get("Location")
                if resp.status_code in (301, 302, 303, 307, 308) and location:
                    chain.append(f"{resp.status_code} {current}")
                    if len(chain) > MAX_REDIRECTS:
                        return [url, "", "error", "TOO_MANY_REDIRECTS", current, len(chain), " > ".join(chain)]
                    current = urljoin(current, location)
                    continue
                result = label(resp.status_code)
                if result == "ok" and chain:
                    result = "redirect"
                return [url, resp.status_code, result, "", current, len(chain), " > ".join(chain)]
        except requests.exceptions.Timeout:
            error = "TIMEOUT"
        except requests.exceptions.SSLError:
            error = "TLS_ERROR"
        except requests.exceptions.ConnectionError:
            error = "CONNECTION_ERROR"  # includes DNS failures and refused connections
        except requests.exceptions.RequestException as exc:
            error = type(exc).__name__
        return [url, "", "error", error, current, len(chain), " > ".join(chain)]


def main(path):
    with open(path, encoding="utf-8") as fh:
        urls = [line.strip() for line in fh if line.strip()]
    urls = [u if "://" in u else "https://" + u for u in urls]
    urls = list(dict.fromkeys(urls))  # drop duplicates, keep order
    out = csv.writer(sys.stdout)
    out.writerow(["url", "status", "result", "error", "final_url", "redirects", "chain"])
    with ThreadPoolExecutor(max_workers=10) as pool:
        for row in pool.map(check, urls):
            out.writerow(row)


if __name__ == "__main__":
    main(sys.argv[1])
