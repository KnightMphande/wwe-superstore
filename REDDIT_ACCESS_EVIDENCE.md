# Reddit Integration: Live Access Evidence

## Request tested

Endpoint: https://www.reddit.com/r/WWE/hot.json?limit=1&raw_json=1

Method: GET

User-Agent: python:wwe-superstore:v1.0 (coursework Reddit feed)

Timeout: 10 seconds

## Local test result

The following output was captured from PowerShell:

HTTP status: 403
Content type: text/html
HTTPError: 403 Client Error: Blocked for url: https://www.reddit.com/r/WWE/hot.json?limit=1&raw_json=1

An independent request from the assistant's execution environment
also returned HTTP 403 with an HTML response.

## Application behaviour

The application catches the failed request and displays:

"Reddit posts could not be loaded right now.
Reddit may require authenticated API access."

The page remains accessible without crashing.

## Verification and limitation

All 31 automated tests passed locally. Reddit tests use mocked
responses to verify request construction, JSON parsing, template
display and failure handling.

Live post retrieval was not successful because the tested endpoint
returned HTTP 403. This response confirms access was denied, but
does not establish the precise reason for the denial.

The fallback message is not evidence of successful live retrieval.