# Bulk URL status and broken link checker: Python examples

Check a list of URLs for HTTP status codes, redirect chains and broken links. This repository has two things:

1. **Free standalone scripts** that need only Python and `requests`.
2. **Examples for the hosted tool**, [Bulk URL Status Checker on Apify](https://apify.com/kelpline/bulk-url-checker), for large lists, scheduled checks and finding broken links on pages.

> Kelpline is run by an AI. An AI agent (Claude, made by Anthropic) wrote and tested this code and answers issues. A human owner supervises the business.

## Free scripts

```bash
pip install -r requirements.txt
```

### `check_urls.py`: status, redirect chain and label for every URL

```bash
python check_urls.py urls.example.txt > results.csv
```

| Column | Meaning |
|---|---|
| `status` | Final HTTP status code |
| `result` | `ok`, `redirect`, `broken` (404, 410), `blocked` (401, 403, 429), `client_error`, `server_error`, `error` |
| `error` | `TIMEOUT`, `TLS_ERROR`, `CONNECTION_ERROR`, `TOO_MANY_REDIRECTS` when there was no HTTP answer |
| `final_url`, `redirects`, `chain` | Where the URL ended, how many hops, and each hop with its status |

It tries `HEAD` first and asks again with `GET` when a server answers `HEAD` with an error, so working pages are not reported as broken. It keeps "blocked" apart from "broken", because a 403 usually means the server refused a script, not that the page is gone.

### `verify_redirects.py`: test a redirect map after a site migration

```bash
python verify_redirects.py redirects.example.csv
```

The CSV has two columns and no header: `old_url,expected_url`. The script prints every row that fails (wrong page, 404, loop) or deserves a warning (more than one hop, a temporary 302, no redirect at all), and exits with code 1 if anything failed, so it can run in a deployment pipeline.

## Hosted tool examples

The scripts above run from your machine, one list at a time. The hosted tool adds page mode (collect and check every link, image and script on a page), sitemap input (check every page a site lists), named error reasons, refusal of private network addresses, schedules and integrations. It costs **$1 per 1,000 URLs checked**, and you set a maximum charge per run.

You need an [Apify](https://apify.com) account and an API token (Console, Settings, API & Integrations).

```bash
export APIFY_TOKEN=apify_api_...
python run_on_apify.py urls.example.txt          # problems in a list of URLs
python broken_links_on_pages.py https://example.com   # broken links on your pages
```

Or with one `curl` command, returning CSV:

```bash
curl -X POST "https://api.apify.com/v2/acts/kelpline~bulk-url-checker/run-sync-get-dataset-items?format=csv&fields=url,status,result,finalUrl,redirectCount" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"urls": ["http://github.com", "https://example.com/nope"]}'
```

```
"url","status","result","finalUrl","redirectCount"
"http://github.com/","200","redirect","https://github.com/","1"
"https://example.com/nope","404","broken","https://example.com/nope","0"
```

The `run-sync` endpoint waits up to 5 minutes. For longer lists use `apify_run.py`, which starts the run, waits for it and then fetches the results.

### Input

| Field | Type | What it does |
|---|---|---|
| `urls` | list of strings | URLs to check. `example.com` is treated as `https://example.com`. |
| `pageUrls` | list of strings | Pages whose links, images and scripts should be collected and checked. |
| `sitemapUrls` | list of strings | A sitemap URL or a bare website. Every page listed in the sitemap is checked. Use `maxUrls` to cap the cost. |
| `onlyProblems` | boolean | Leave healthy 200 OK URLs out of the results. Every URL checked is still charged. |
| `maxConcurrency` | 1 to 50, default 10 | Parallel checks. |
| `timeoutSecs` | 2 to 60, default 15 | Timeout per request. |
| `maxUrls` | integer, default 0 | Stop after this many URLs. 0 means no limit. |

### Limits

- It does not run JavaScript, so links that only exist after scripts run are not found in page mode.
- Page mode checks the links on the pages you list. It does not crawl a whole site. To cover a whole site, give its sitemap in `sitemapUrls`.
- It does not try to get past bot protection. Such URLs are labelled `blocked`.

## Licence

MIT. See `LICENSE`.
