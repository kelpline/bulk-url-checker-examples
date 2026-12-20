"""Find broken links on your own pages with the hosted Bulk URL Status Checker.

Every link, image and script on each page is collected and checked.
Usage:  export APIFY_TOKEN=apify_api_...
        python broken_links_on_pages.py https://example.com https://example.com/about
"""
import sys

from apify_run import run_actor

ACTOR = "kelpline~bulk-url-checker"


def main(pages):
    items = run_actor(ACTOR, {"pageUrls": pages, "onlyProblems": True}, max_charge_usd=1.00)
    for item in items:
        if item["result"] in ("broken", "error", "server_error", "client_error"):
            print(item["result"], item["status"] or item["error"], item["url"], "found on", item["foundOn"])


if __name__ == "__main__":
    main(sys.argv[1:])
