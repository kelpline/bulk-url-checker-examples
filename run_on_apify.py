"""Check URLs with the hosted Bulk URL Status Checker and print the problems.

Usage:  export APIFY_TOKEN=apify_api_...
        python run_on_apify.py urls.example.txt
"""
import sys

from apify_run import run_actor

ACTOR = "kelpline~bulk-url-checker"


def main(path):
    with open(path, encoding="utf-8") as fh:
        urls = [line.strip() for line in fh if line.strip()]
    # onlyProblems leaves healthy 200 OK URLs out of the results.
    # max_charge_usd stops the run cleanly once that much has been charged.
    items = run_actor(ACTOR, {"urls": urls, "onlyProblems": True}, max_charge_usd=1.00)
    for item in items:
        chain = " > ".join(f"{hop['status']} {hop['url']}" for hop in item["redirectChain"])
        print(item["result"], item["status"] or item["error"], item["url"], "->", item["finalUrl"], chain)
    print(f"{len(items)} of {len(urls)} URLs need attention")


if __name__ == "__main__":
    main(sys.argv[1])
