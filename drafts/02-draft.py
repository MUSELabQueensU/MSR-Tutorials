#%% md
# 02. Your first API call

The two CSV files loaded in notebook 00 were assembled by querying the GitHub REST API once
per repository and persisting each response to disk. This notebook constructs that request
directly.

A REST response carries three parts the collector depends on: a status code, a header block,
and a JSON body. Rate limiting is reported in the headers rather than the body, through
`X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`. Unauthenticated clients
are allowed 60 requests per hour and authenticated clients 5,000, which bounds the feasible
scale of any collection built on this endpoint.

Authentication is optional throughout. Each cell falls back to the responses cached under
`../data/cache/` when no token is present; token creation is covered in the final section.

#%% md
## Working directory and token discovery

Two setup lines come first, as in notebook 00. The kernel's working directory must be
`notebooks/` for `../data/cache/` to resolve, and the repository root must be on `sys.path` for
`import tutorial` to succeed.

`get_token()` searches three locations in order: a file named `.env` at the repository root,
the `GITHUB_TOKEN` environment variable, and an interactive prompt reached only through
`get_token(prompt=True)`. The notebooks take the default, `prompt=False`, so an unattended run
never blocks on input. When none of the three yields a value the function returns `None`, which
is a supported outcome rather than a failure. `offline_banner()` reports the active mode.

The second cell prints exactly one of these two lines and nothing else:

```
Token found. Live requests are enabled, responses are cached as you go.
No token found. Running from cached responses in data/cache/.
```

#%% code
import sys
sys.path.insert(0, "..")

import requests
from tutorial.github_api import get, get_token, headers, offline_banner, rate_limit
from tutorial.checks import check

print("requests", requests.__version__)

#%% code
token = get_token()

offline_banner(token)

#%% md
Either mode carries the notebook to the end. A cell that requires the network reports the
failure in its own output, and execution continues.

## Tokens

A token authenticates a program rather than a person. It travels in a request header, and every
request carrying it is charged to the associated account rather than to the anonymous pool
shared by every client behind one internet connection.

A token never appears in a notebook cell: not in the source, not in a printed output, not in a
commented-out line.

The reason is mechanical. A `.ipynb` file stores both the code and the output that code produced
as plain text, so a committed token stays in the history after the line is deleted and
`git log -p` reproduces it.

### If a token is committed

GitHub sends notification of a leaked secret and the token stops working. GitHub scans public
repositories for credentials, personal access tokens among them, and revokes the ones it finds
[1][2].

Secret scanning is a safety net rather than a defence. It acts after the token is already
public, and it covers neither a private repository, nor a screenshot, nor a screen recording,
nor a message pasted into a chat window. A `.env` file plus one line in `.gitignore` acts
first. The first line of `.gitignore` at the root of this repository is `.env`.

#%% md
## The parts of a request

Every request in this series is a `GET`. GitHub's REST API is rooted at
`https://api.github.com`, so one repository is addressed at
`https://api.github.com/repos/philc/vimium` [5]. Only `PATCH`, `POST` and `PUT` requests carry a
body [4], so none of the requests here has one, and the token and the requested representation
format are therefore specified in the headers. Header names are case insensitive [4].

The response returns a status code, its own headers, and a body [3][4].

### The four headers GitHub requires

`headers()` in `tutorial/github_api.py` constructs them in eleven lines.

`Accept: application/vnd.github+json` requests the JSON representation. GitHub supports more
than one format and revises its defaults over time, so pinning this keeps the notebooks
reproducible [5].

`User-Agent` identifies the client. GitHub's documentation states: "Requests with no
`User-Agent` header will be rejected. If you provide an invalid `User-Agent` header, you will
receive a `403 Forbidden` response" [5]. The helper sets it to `msr-tutorials/1.0 (teaching
material)`.

`X-GitHub-Api-Version` pins the API's behaviour to a dated version. The helper sends
`2022-11-28`, which is not the most recent. `2026-03-10` was released on 10 March 2026 and is
current, while `2022-11-28` remains supported until March 2028 and is the version GitHub
applies when the header is absent [6]. A later date on GitHub's version page than the one in
the helper does not indicate a fault.

`Authorization: Bearer <token>` is present only when a token is supplied. The first cell below
prints header *names* for both cases and no values.

#%% code
print("without a token:", sorted(headers(None)))
print("with a token:   ", sorted(headers("not-a-real-token")))

#%% code
for name, value in sorted(headers(None).items()):
    print(f"{name:<22} {value}")

#%% md
### Exercise 1

The two dictionaries printed above differ by exactly one name. Count the names in each and
assign the name held only by the second to `extra_header`.

`headers()` is ordinary Python and makes no network call, so this exercise behaves identically
with or without a token.

#%% code
anonymous = set(headers(None))
authenticated = set(headers("not-a-real-token"))

# filled in so the notebook runs end to end; cover the line and write your own first
extra_header = (authenticated - anonymous).pop()

check(
    len(anonymous) == 3 and len(authenticated) == 4 and extra_header == "Authorization",
    f"headers(None) should carry 3 names and headers(a token) should carry 4, and the one "
    f"extra name should be Authorization. You have {len(anonymous)} and "
    f"{len(authenticated)}, with {extra_header!r} as the extra. If the two counts came back "
    "equal, the token argument arrived as an empty string or a None, and headers() treats "
    "both as no token at all. If the extra name is something else, you subtracted the two "
    "sets the other way round.",
)

#%% md
<details><summary>Solution</summary>

```python
extra_header = (set(headers("not-a-real-token")) - set(headers(None))).pop()
```

`Authorization` is the entire difference between an anonymous request and one charged to an
account. Three headers are sent either way, and the fourth is what raises the hourly allowance
to 5,000.

Set subtraction is directional. `anonymous - authenticated` is empty, which is a different true
statement about the same two dictionaries.

</details>

#%% md
## Predict, then run

`requests.get(url, headers=...)` sends the request and returns a `Response` object [7].
`timeout=30` is a ceiling in seconds, neither milliseconds nor a count of retries: abandon the
request if GitHub has sent nothing for thirty seconds.

GitHub's own quickstart uses `GET /octocat` as its first worked example [5], and this notebook
follows it. State the expected status code and the expected shape of the body before running
the cell below.

The `try` block handles an unreachable network, where `requests` raises
`requests.exceptions.ConnectionError` rather than returning a response.

#%% code
try:
    octocat = requests.get("https://api.github.com/octocat", headers=headers(token), timeout=30)
    print("status code:", octocat.status_code)
except requests.exceptions.ConnectionError:
    octocat = None
    print("no network, so no live call, and the cached cells below still run")

#%% code
if octocat is not None:
    print("content type: ", octocat.headers["content-type"])
    print("body length:  ", len(octocat.text), "characters")
    print("version used: ", octocat.headers.get("x-github-api-version-selected"))
else:
    print("no live response to read, because the cell above could not reach the network")
    print("the paragraph below says what these three lines read when it can")

#%% md
`200` is the status code for a request that succeeded. The body is a little under a thousand
characters. GitHub also echoed back the API version it applied, which is the version the helper
requested, and that echo confirms a version header was honoured rather than ignored.

The content type is `application/octocat-stream`, which is not JSON. GitHub's recommended first
call returns an ASCII drawing of a cat holding a speech bubble. The quotation in the bubble
changes between calls, which is why the character count moves across runs.

#%% code
if octocat is not None:
    print(octocat.text)
else:
    print("the cat lives on the network only and was never written to ../data/cache/")
    print("nothing downstream depends on it, and every cell below reads from the cache")

#%% md
## Text against parsed JSON

`.text` returns the body as a string. `.json()` parses that string as JSON and returns a Python
object, in most cases a `dict` or a `list` [7]. It raises when the body is not JSON.

Predict the outcome of `octocat.json()` before running the next cell. Two outcomes are
plausible and one of them occurs.

#%% code
if octocat is not None:
    try:
        octocat.json()
    except requests.exceptions.JSONDecodeError as problem:
        print(type(problem).__name__)
        print(problem)
else:
    print("no live response, so there is nothing here to fail to parse")
    print("the error box below carries the exact text this prints when it can run")

#%% md
The call raised on any run that reached the network. The exception class is
`requests.exceptions.JSONDecodeError`, added in requests 2.27.0 in January 2022. An older pinned version raises
`json.decoder.JSONDecodeError` or a bare `ValueError` for the same mistake, so the class name in
a search result may differ from the one on screen [9].

### If you see this

```
requests.exceptions.JSONDecodeError: Expecting value: line 2 column 16 (char 16)
```

the response body is not JSON. Three causes account for most occurrences, in order of
frequency: the request went to `github.com` rather than `api.github.com` and returned an HTML
page; the endpoint does not serve JSON, which is the case here; or the response was a
`204 No Content` with an empty body [8]. Inspect `.text` and `.headers["content-type"]` first.
The variant `Expecting value: line 1 column 1 (char 0)` is the same error raised against a
completely empty body.

## An endpoint that returns JSON

`.json()` maps GitHub's text onto Python: an object becomes a `dict`, an array becomes a
`list`, and a JSON `null` becomes `None` [10].

From this point the notebook uses `get()` from `tutorial/github_api.py` rather than raw
`requests`. It builds the headers, writes every response into `../data/cache/`, and reads from
that cache when the file is already there. It returns a pair, `(data, source)`, where `source`
is the string `cache` or `network`.

`philc/vimium` is one of the 90 conventional OSS projects in the file notebook 00 loaded.
Expect `source` to read `cache` and the type to be `dict`. The key count is 84 or 85 depending
on whether a token was sent, the additional key being `permissions`, which GitHub attaches only
to a request it can associate with an account. The copy in `../data/cache/` was saved from an
authenticated call, so it reports 85 in either mode.

#%% code
repo, source = get("/repos/philc/vimium", token=token)

print("source:", source)
print("type:  ", type(repo).__name__)
print("keys:  ", len(repo))

#%% md
Eighty-five keys in the cached copy, and eighty-four for an anonymous request made directly.
GitHub returns every field it holds and leaves the consumer to discard the unwanted ones, which
is the inverse of a database query that names its columns.

Six of those keys carry most of what this series requires. Nested values are read one bracket at
a time: `repo["owner"]` is itself a `dict`, and `repo["license"]` is either a `dict` or `None`,
because a repository can carry no licence. Reading into a nested value without checking produces
`TypeError: 'NoneType' object is not subscriptable`, which notebook 04 treats at length.

#%% code
for key in ["full_name", "language", "created_at", "stargazers_count", "forks_count", "subscribers_count"]:
    print(f"{key:<20} {repo[key]!r}")

#%% code
print("owner login:", repo["owner"]["login"])
print("licence:    ", repo["license"]["name"] if repo["license"] else "none")

#%% md
### Exercise 2

`repo` was read from `../data/cache/repos_philc_vimium.json`, a file committed to this
repository and therefore present on disk regardless of token or network. Assign its key count
to `repo_keys`.

The assertion checks the owner login as well, because a key count on its own would pass for the
wrong repository as readily as for the right one.

#%% code
# filled in so the notebook runs end to end; cover the line and write your own first
repo_keys = len(repo)

check(
    repo_keys in (84, 85) and repo["owner"]["login"] == "philc",
    f"A repository object carries 84 keys for an anonymous request and 85 for an "
    f"authenticated one, the difference being permissions. You counted {repo_keys} and got "
    f"{repo['owner']['login']!r} as the owner. If you counted 6, you measured the list of "
    "field names two cells up rather than the object itself. If the owner is somebody else, "
    "the slug in the get() call above was edited and a different repository answered.",
)

#%% md
<details><summary>Solution</summary>

```python
repo_keys = len(repo)
```

`len()` on a `dict` returns its key count, the same number `len(repo.keys())` returns. Neither
recurses. `repo["owner"]` is a `dict` in its own right with its own keys, and none of those are
counted here.

</details>

#%% md
## Comparison with the file from notebook 00

`Filtered-OSS-Project-Info.csv` holds a row for `philc/vimium` with a star count, and the API
response loaded above holds a star count as well. The cell below prints both.

Expect two different numbers and a difference in the thousands.

#%% code
import pandas as pd

oss = pd.read_csv("../data/sample/Filtered-OSS-Project-Info.csv")
scraped = int(oss.loc[oss["name"] == "philc/vimium", "numStars"].iloc[0])

print("the CSV says:", scraped)
print("the API says:", repo["stargazers_count"])
print("gap:         ", repo["stargazers_count"] - scraped)

#%% md
Neither number is wrong. The CSV records the repository as it stood when the paper's authors
ran their scraper. The API reports the repository as it stands today. The difference is what
accumulated between the two moments, and every other field in that file has the same property.

An analysis that combines a scraped file with a live API call compares two different days.
Record the date of data collection. That is a methods-section sentence, and reviewers penalise
its absence.

## Status codes

The status code precedes everything else in the response. Nine of them occur in this
series [11].

| Code | What it means | Where it occurs |
|---|---|---|
| 200 | the request succeeded | every working call |
| 301 | moved permanently, new address in the `Location` header | a renamed repository |
| 304 | not modified, the cached copy is current | conditional requests |
| 401 | no valid credentials | a token expired, revoked, or mistyped |
| 403 | understood, refused, and re-authenticating will not help | rate limits, missing `User-Agent` |
| 404 | no such resource | a typo in the owner or repository name |
| 422 | syntax understood, instructions could not be processed | a malformed search query |
| 429 | too many requests in a time window | rate limits |
| 500 | the server failed | a GitHub outage |

Two pairs merit separation. A 401 reports that the request carried no valid credentials, so
supplying them is the remedy. A 403 reports that the server understood the request and refused
it, and MDN is exact on the distinction: for a 403, "authenticating or re-authenticating makes
no difference" [11][15]. A request with no `User-Agent` therefore returns 403 rather than 401.
The second pair, 403 against 429, is the subject of the rate-limit section below.

## Predict: the effect of a 404

State the expected behaviour before running the cell below. `requests.get()` is directed at a
repository that does not exist. Determine whether it raises an exception or returns a
`Response` that the caller must inspect. The second cell then calls `.raise_for_status()` on
the same response, which is the other way to react to a bad status.

#%% code
missing = "https://api.github.com/repos/philc/vimium-does-not-exist"

try:
    absent = requests.get(missing, headers=headers(token), timeout=30)
    print("status_code:", absent.status_code)
    print("ok:         ", absent.ok)
    print("body:       ", absent.json())
except requests.exceptions.ConnectionError:
    absent = None
    print("no network, so this cell has nothing to report")

#%% code
if absent is not None:
    try:
        absent.raise_for_status()
    except requests.exceptions.HTTPError as problem:
        print(type(problem).__name__)
        print(problem)
else:
    print("no live response, so there is nothing here to raise on")
    print("the error box below carries the exact text this prints when it can run")

#%% md
The first cell raised nothing. `requests.get()` returned a `Response` whose `.status_code` is
404 and whose `.ok` is `False`, and a program that inspects neither one continues as though the
request had succeeded [7].

`.json()` also succeeded. The 404 body is well-formed JSON, so a script that moves directly from
`requests.get()` to `.json()` receives
`{"message": "Not Found", "documentation_url": ..., "status": "404"}` and then fails several
functions later with a `KeyError` naming the wrong cause. The requests documentation states that
the success of the call to `.json()` does not indicate the success of the response [8].

`.raise_for_status()` is the opt-in. It converts any 4xx or 5xx into a
`requests.exceptions.HTTPError` at the point where the mistake was made.

### If you see this

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.github.com/repos/philc/vimium-does-not-exist
```

read the URL at the end character by character. A capital letter in the wrong position, a
missing `/repos/` segment, or an owner account that has since been renamed each produce it.

The cell below reads the status code of `absent` and asserts on it. That assertion requires a
live response, so it prints one line and stops when there is none, which is why it is not one
of the three numbered exercises.

#%% code
if absent is None:
    print("no live response to check, so this assertion is skipped")
else:
    absent_status = absent.status_code
    check(
        absent_status == 404,
        "A request for a repository that does not exist comes back 404. If this raised an "
        "exception instead of failing the assertion, you called raise_for_status() "
        "somewhere above. If you got 200, the repository exists after all and somebody has "
        "taken the name. If you got 403, read the rate-limit section below: you are out of "
        "budget, not out of repositories.",
    )

#%% md
`requests` never raises on a 4xx or a 5xx of its own accord. It raises for failures below HTTP:
DNS resolution, refused connections, timeouts, and TLS errors. Anything the server answered
arrives as a `Response`.

## The request budget

GitHub caps the number of REST requests permitted in one hour. State the two expected figures
before running the next cells: the anonymous allowance and the authenticated allowance.

The `/rate_limit` endpoint reports the current state of every budget GitHub maintains for the
caller. `rate_limit()` in `tutorial/github_api.py` calls it and returns the `core` block, which
governs ordinary REST calls. The response also carries a top-level `rate` object that GitHub has
marked as closing down, so read `resources.core` and ignore `rate` [12].

Calling this endpoint, in GitHub's own words, "does not count against your primary rate limit,
but it can count against your secondary rate limit" [13].

#%% code
try:
    core = rate_limit(token=token)
except requests.exceptions.ConnectionError:
    core = None
    print("no network, so no live reading, and the cells below say so and stop")

#%% code
if core is not None:
    for field in ["limit", "used", "remaining", "reset"]:
        print(f"{field:<12} {core[field]}")
else:
    print("no live reading, so no four fields to print")
    print("the two documented values for limit are in the paragraph below")

#%% md
Four keys: `limit`, `used`, `remaining`, and `reset`.

**60 requests per hour without a token, counted per IP address** [13]. The allowance is per
address rather than per person, so a shared campus network, a lab machine, a VPN exit node or a
CI runner spends one bucket across every client behind it. Sixty an hour is one repository a
minute, and a loop over the 90 conventional OSS projects from notebook 00 stops working on the
sixty-first. Because the allowance is shared, `remaining` can begin lower than expected on a
first run.

**5,000 requests per hour with a personal access token, counted per user** [13]. The figure is
the same for classic and fine-grained tokens. That is more than eighty times the anonymous
allowance, and it is the reason the token section exists.

The cell below asserts that the reported limit is one of those two documented numbers, then
prints the active mode. It requires a live reading and stops without one.

#%% code
if core is None:
    print("no live reading available, so this assertion is skipped")
else:
    check(
        core["limit"] in (60, 5000),
        f"GitHub reported a limit of {core['limit']}. Two values are expected: 60 per hour "
        "for unauthenticated requests, counted per IP address, and 5,000 per hour for a "
        "request carrying a personal access token, counted per user. A third number means "
        "something else is authenticating you. A GitHub App installation token starts at "
        "5,000 and scales upward, and GITHUB_TOKEN inside GitHub Actions gets 1,000 per "
        "repository.",
    )
    print("mode:", "authenticated" if core["limit"] == 5000 else "anonymous")

#%% md
## Reading the budget from response headers

Every response GitHub sends carries the same numbers in its own headers, so a separate call is
rarely required. GitHub advises reading the headers rather than polling `/rate_limit` [13].

GitHub's documentation writes the five header names in lowercase, and the cell below prints them
back as `X-RateLimit-Limit` and its four siblings, because that is the casing GitHub's server
puts on the wire. Both spellings name one header: HTTP header names are case insensitive [4],
and `requests` stores a response's headers in a dictionary that honours that. The descriptions
below are GitHub's own [13]:

| Header | GitHub's description |
|---|---|
| `x-ratelimit-limit` | the maximum number of requests that you can make per hour |
| `x-ratelimit-remaining` | the number of requests remaining in the current rate limit window |
| `x-ratelimit-used` | the number of requests you have made in the current rate limit window |
| `x-ratelimit-reset` | the time at which the current rate limit window resets, in UTC epoch seconds |
| `x-ratelimit-resource` | the rate limit resource that the request counted against |

The `octocat` response obtained earlier carries all five and cost one request. The second cell
looks one header up in each casing and obtains the same number both times. The third checks the
only arithmetic in this section.

#%% code
if octocat is not None:
    for name, value in sorted(octocat.headers.items()):
        if name.lower().startswith("x-ratelimit"):
            print(f"{name:<24} {value}")
else:
    print("no live response, so no headers to print")
    print("the five names and GitHub's descriptions of them are in the table above")

#%% code
if octocat is not None:
    print("lowercase:", octocat.headers["x-ratelimit-limit"])
    print("as sent:  ", octocat.headers["X-RateLimit-Limit"])
else:
    print("no live response, so no header to look up two ways")
    print("the point stands regardless: requests matches header names ignoring case")

#%% code
if core is None:
    print("no live reading available, so this assertion is skipped")
else:
    check(
        core["used"] + core["remaining"] == core["limit"],
        f"used ({core['used']}) plus remaining ({core['remaining']}) should equal limit "
        f"({core['limit']}). These three come from one snapshot of one response, so they "
        "agree by construction. If they do not, you have mixed values from two different "
        "calls made at two different moments.",
    )

#%% md
Those five numbers may disagree with the ones `/rate_limit` printed a few cells ago. They are
two snapshots taken at two different moments, and an hour boundary falling between them resets
the window. A header describes the request that carried it, not the present state.

`reset` is the field most often misread. It is not a number of seconds to wait but a Unix
timestamp, seconds elapsed since 1 January 1970, UTC [13]. Passing a value such as `1785153180`
to `timedelta(seconds=...)` yields 20,661 days, a little over fifty six years.

`datetime.fromtimestamp(value, tz=timezone.utc)` converts it into an absolute moment. Omitting
the `tz` argument makes Python read it in the local zone instead, a quieter fault that surfaces
only outside London.

### Exercise 3, the optional one

This is the only exercise here that requires the network. Without a live reading it prints one
line and stops, and the two exercises above have already run their assertions.

Convert `core["reset"]` into a `datetime`, assign it to `reset_at`, and confirm that it lies in
the future. The window is one hour long, so the value falls between the present moment and one
hour from now.

#%% code
from datetime import datetime, timezone

if core is None:
    print("no live reading available, so this assertion is skipped")
else:
    # filled in so the notebook runs end to end; cover the line and write your own first
    reset_at = datetime.fromtimestamp(core["reset"], tz=timezone.utc)
    now = datetime.now(timezone.utc)
    check(
        reset_at > now,
        f"reset_at came out as {reset_at}, which is not in the future. The header value "
        f"{core['reset']} is epoch seconds, an absolute moment, not a count of seconds left "
        "to wait. Passing it to timedelta(seconds=...) or adding it to now() lands you more "
        "than fifty years out. Use datetime.fromtimestamp(value, tz=timezone.utc).",
    )
    print("refills at", reset_at.isoformat(), "in", round((reset_at - now).total_seconds() / 60), "minutes")

#%% md
<details><summary>Solution</summary>

```python
reset_at = datetime.fromtimestamp(core["reset"], tz=timezone.utc)
```

Call `.astimezone()` on the result to display it in a local zone. Convert rather than
reinterpret: `datetime.fromtimestamp(core["reset"])` with no `tz` gives the right wall clock by
accident and the wrong `tzinfo` deliberately, which corrupts every calculation downstream of it.

</details>

#%% md
## Exhausting the budget

Two things happen at once, and they are separate facts.

The status code is `403 Forbidden` or `429 Too Many Requests` [14], not one or the other
reliably. GitHub's documentation lists both codes for both kinds of limit, so a program testing
`if response.status_code == 429` misses half the cases.

The header `x-ratelimit-remaining` reads `0`. That is the signal separating a rate limit from
every other 403, and 403 has other causes: a missing `User-Agent`, a repository the account
cannot see, an organisation policy [11][15].

The rule to record: a 403 or a 429 carrying `x-ratelimit-remaining: 0` is the primary budget,
spent. Wait until `x-ratelimit-reset` and resume. A 5xx status, or a
`requests.exceptions.ConnectionError`, originates with GitHub rather than with the client, and
https://www.githubstatus.com/ reports which.

### If you see this

```
status_code               403
x-ratelimit-remaining     0
```

or the same pair with `429` in the first line, the budget is spent. Do not retry in a loop.
Print `response.headers["x-ratelimit-reset"]`, convert it as above, and either wait or obtain a
token. GitHub publishes no fixed wording for the message in the body of a rate-limited response,
so match on the status code and the header rather than on a string.

## Secondary rate limits

Secondary rate limits sit above the hourly budget and catch bursts rather than volume [13]: too
many concurrent requests, where the ceiling is 100; too many requests to a single endpoint in
one minute; too much server CPU time in one minute. The thresholds move without notice, and
GitHub states that a client may hit one for undisclosed reasons.

Older tutorials and older Stack Overflow answers call this the "abuse rate limit". That name is
retired; current documentation says "secondary rate limit" everywhere [13].

No endpoint reports secondary-limit status, and `/rate_limit` does not cover it. The limit
becomes visible only when it is hit, and the response may then carry a `retry-after` header.
GitHub's instructions, in priority order [13]: if `retry-after` is present, wait that many
seconds; otherwise, if `x-ratelimit-remaining` is `0`, wait until `x-ratelimit-reset`; otherwise
wait at least a minute and back off exponentially on repetition. Continuing to call the API
while limited can result in a banned integration.

For this series that reduces to one practice: issue requests one at a time, never in parallel
[16]. The `paginate()` helper in `tutorial/github_api.py` sleeps half a second between pages for
this reason.

## Spending the budget deliberately

Four repositories, one request each, in a plain loop. All four are already in `../data/cache/`,
so the loop costs nothing with or without a token, and the middle column records that. Two of
the four are OSS4SG projects from the paper's dataset [17], one is conventional OSS, and
`chaynHQ/little-window` is in neither file. Notebook 08 explains why.

Expect four rows, each of them reading `cache`, and star counts running from 39 up to 26,712.

#%% code
slugs = ["philc/vimium", "oppia/oppia", "OpenRefine/OpenRefine", "chaynHQ/little-window"]

for slug in slugs:
    data, where = get(f"/repos/{slug}", token=token)
    print(f"{slug:<26} {where:<8} {data['stargazers_count']:>6} stars  {data['language']}")

#%% md
Four `cache` rows and no network traffic. The collection happened once, the result sits on disk,
and every rerun after that is free. The cost is staleness, the same gap measured against the CSV
a few cells ago.

`get(..., refresh=True)` pays that cost down only when a token is present. Two cache branches in
`tutorial/github_api.py` run in order, at lines 103 to 107. The first returns the stored file
whenever `refresh` is False, so the second, `if token is None and use_cache and cached.exists()`,
is reachable only when `refresh` is True, and its sole effect is to cancel the refresh for an
unauthenticated caller. That caller receives the copy already on disk, no request is issued, and
nothing is printed. The single piece of evidence is the second element of the returned tuple,
which still reads `cache`. The behaviour is deliberate rather than accidental: it keeps every
notebook runnable without credentials, and `scripts/collect_github_data.py` applies the same rule
to its `--refresh` flag. In the no-token mode that this notebook supports throughout, therefore,
`refresh=True` does not close the staleness gap. Closing it requires a token, or
`use_cache=False`, which bypasses both branches and forgoes the cache write.

The cell below reads the budget again and compares it with the earlier reading.

#%% code
if core is None:
    print("no live reading to compare against")
else:
    after = rate_limit(token=token)
    print("remaining before the loop:", core["remaining"])
    print("remaining after the loop: ", after["remaining"])

#%% md
The two numbers come out equal, or within one or two of each other if another process on the
same machine is also calling GitHub. Four repositories read, nothing spent.

## Creating a token

Sixty requests an hour is enough for this notebook and nowhere near enough for notebook 05. The
click path, current as of GitHub's documentation today [18]:

verify the account email address first, since that is step one of GitHub's own list and nothing
further works without it. Then the profile picture in the top right corner of any GitHub page,
then **Settings**, then **Developer settings** in the left sidebar, then **Personal access
tokens**, then **Fine-grained tokens**, then **Generate new token**. Give it a name, pick an
expiry from the list GitHub offers, and choose yourself under **Resource owner**.

The next field is required, and it is where most attempts stall. Under **Repository access**,
choose **Public Repositories (read-only)**. **All repositories** with nothing granted underneath
it has the same effect. GitHub's instruction is to take the smallest access that meets the need
[18], and here the smallest is the public one.

Then stop. Do not modify the **Permissions** section. GitHub's own wording: "Tokens always
include read-only access to all public repositories on GitHub" [18]. Every repository this
series reads is public, so a token with zero permissions granted does everything required and
can read nothing that was not already public.

Fine-grained tokens have been generally available since 18 March 2025 [19]. A page describing
them as a beta predates that announcement.

Copy the token once, because GitHub does not display it again. Then, in a terminal at the root
of this repository, run `cp .env.example .env`, open `.env` in an editor, and replace the
placeholder after `GITHUB_TOKEN=` with the copied value. Restart the kernel and run this
notebook again, and the second cell prints the other line.

The cell below reports whether a token was found without printing any part of it.

#%% code
print("token found:", get_token() is not None)

#%% md
### If you see this

```
{"message": "Bad credentials", "documentation_url": "https://docs.github.com/rest", "status": "401"}
```

the token reached GitHub and GitHub rejected it. Three causes, in order of frequency. The token
was copied with a trailing space or a line break attached. The token has expired. Or `.env` was
edited after the kernel started, in which case the kernel still holds the old value and Kernel >
Restart Kernel is the remedy.

A related failure presents differently: an `Authorization` header holding the literal string
`Bearer None`, which occurs when the file was never read at all. `get_token()` returns `None`
rather than a broken string, and `headers()` omits the `Authorization` header entirely when the
token is `None`, so this repository converts that fault into an anonymous request rather than a
401. The 5,000 allowance is lost and the 60 remains.

### If you see this

```
403 Forbidden
Request forbidden by administrative rules. Please make sure your request has a User-Agent
header (https://docs.github.com/en/rest/overview/resources-in-the-rest-api#user-agent-required).
```

GitHub requires a `User-Agent` header on every request and rejects the ones arriving without a
valid one [5]. The body is plain text rather than JSON, so `.json()` on this response raises
`JSONDecodeError` and conceals the real message, while `.text` shows it. The link in that
message is an old documentation URL that still redirects rather than returning a 404.

`headers()` in this repository always sets a `User-Agent`, so the notebooks never encounter
this. Neither does a bare `requests.get(url)` with no `headers=` argument, because `requests`
supplies `python-requests/2.32.3` of its own accord and GitHub accepts it. The calls at risk are
the ones that strip the header deliberately, as `curl -H "User-Agent:"` does.

## What this notebook established

A `GET` request returns a status code, headers and a body, each read separately. `requests`
returns a 404 quietly rather than raising unless `.raise_for_status()` is called. The remaining
budget is readable from any response without spending a request, and the reset field converts to
an absolute moment rather than a duration.

Notebook 03 takes the commit object apart field by field, and with it the awkward part of this
API: pagination. GitHub returns 30 items per page by default, `len()` on that list reports 30,
and nothing anywhere on the response uses the word "truncated". Every commit count in the paper
depends on handling that correctly.

#%% md
## References

[1] GitHub, "Secret scanning." [Online]. Available:
https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning

[2] GitHub, "Remediating a leaked secret in your repository." [Online]. Available:
https://docs.github.com/en/code-security/tutorials/remediate-leaked-secrets/remediating-a-leaked-secret

[3] Mozilla, "An overview of HTTP," MDN Web Docs. [Online]. Available:
https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview

[4] Mozilla, "HTTP messages," MDN Web Docs. [Online]. Available:
https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages

[5] GitHub, "Getting started with the REST API." [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api

[6] GitHub, "API Versions." [Online]. Available:
https://docs.github.com/en/rest/about-the-rest-api/api-versions

[7] Requests developers, "Developer Interface." [Online]. Available:
https://requests.readthedocs.io/en/latest/api/

[8] Requests developers, "Quickstart." [Online]. Available:
https://requests.readthedocs.io/en/latest/user/quickstart/

[9] Requests developers, "Release History." [Online]. Available:
https://requests.readthedocs.io/en/latest/community/updates/

[10] Mozilla, "JSON," MDN Web Docs Glossary. [Online]. Available:
https://developer.mozilla.org/en-US/docs/Glossary/JSON

[11] Mozilla, "HTTP response status codes," MDN Web Docs. [Online]. Available:
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status

[12] GitHub, "REST API endpoints for rate limits." [Online]. Available:
https://docs.github.com/en/rest/rate-limit/rate-limit

[13] GitHub, "Rate limits for the REST API." [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

[14] GitHub, "Troubleshooting the REST API." [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api

[15] Mozilla, "403 Forbidden," MDN Web Docs. [Online]. Available:
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/403

[16] GitHub, "Best practices for using the REST API." [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api

[17] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[18] GitHub, "Managing your personal access tokens." [Online]. Available:
https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens

[19] GitHub, "Fine-grained PATs are now generally available," GitHub Changelog, 18 Mar.
2025. [Online]. Available:
https://github.blog/changelog/2025-03-18-fine-grained-pats-are-now-generally-available/
