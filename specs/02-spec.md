# Spec — `02-your-first-api-call.ipynb`

## Job

The learner's first HTTP request. By the end they can make an authenticated
call, read the status code, read the rate-limit headers, and keep their token
out of the notebook.

## Learning objectives

1. Make a GET request and read status code, headers and JSON body separately.
2. Explain what a token is and why it never appears in a notebook cell.
3. Read `/rate_limit` and the `x-ratelimit-*` headers, and say what to do when
   the budget runs out.
4. Fall back to cached responses when there is no token, deliberately.

## New concepts, maximum five

1. Request and response, with headers as metadata on both.
2. Status codes, and specifically 403 against 429 for rate limiting.
3. JSON, and what `.json()` hands back in Python.
4. A token as a credential, and `.env` as where credentials live.
5. Rate limit as a budget with a reset time.

## Numbers, all from `research/02-research.md`, verified live

- Unauthenticated: 60 requests per hour, per IP.
- Authenticated: 5,000 requests per hour, per user. Confirmed against this
  repo's own token this session.
- `/rate_limit` does not itself consume quota.
- `x-ratelimit-reset` is Unix epoch seconds, UTC.
- Fine-grained personal access tokens went generally available on
  2025-03-18. The research pack flags this as recently changed.
- The current recommended API version string, and that `2022-11-28` remains
  the default until March 2028.
- A request with no `User-Agent` header returns 403 with a plain-text body.
  The research agent verified this empirically rather than quoting it.

Every one of these traces to `research/02-research.md`, which carries 30
numbered licensed facts and 72 verified URLs.

## Token handling, the part that matters

The notebook never contains a token. It calls `get_token()` from
`tutorial/github_api.py`, which tries `.env`, then the environment, then an
optional prompt, then returns `None`. `None` is a normal outcome: the notebook
prints one calm line and reads from `data/cache/` instead.

The learner is walked through creating a fine-grained read-only token with the
exact current click-path from the research pack. The pack flags that the token
expiry presets could not be verified from the docs, so the notebook does not
name them.

Error-recovery box, first in the notebook: what happens when a token is pasted
into a cell and committed. GitHub's secret scanning auto-revokes some tokens.
The lesson is stated once, plainly, and not moralised.

## Exercises, minimum three

1. Call `/rate_limit` and assert the limit is either 60 or 5,000, and print
   which mode the learner is in. Failure message explains both numbers.
2. Parse `x-ratelimit-reset` into a local time and assert it is in the future.
   Failure message says the value is epoch seconds, not a duration.
3. Make a request for a repository that does not exist and assert the status
   is 404, not an exception. Failure message explains that `requests` does not
   raise on 4xx unless you call `raise_for_status()`.

## Predict-before-run, minimum two

1. "Predict how many requests per hour you get without a token. Then check."
2. "Predict what `requests.get()` does when the repository does not exist:
   raise, or return something."

## Definition of done

Runs clean from a fresh kernel with NO token, entirely from cache, under 20
seconds. With a token it makes live calls and caches them. Both paths tested.
References cite MDN, the GitHub REST documentation, and the requests docs.
