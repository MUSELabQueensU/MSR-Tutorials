#%% md
# 02. Your first API call

The two CSV files behind notebook 00 did not fall out of the sky. Somebody wrote a program
that asked github.com about a few hundred repositories, one HTTP request at a time, and
wrote the answers to disk. This notebook is that first request, made by hand, slowly.

Twenty minutes from now you will have asked GitHub for a repository and pulled three
separate things out of its answer: the status code, the headers, and the body. You will
know how many requests per hour you are allowed, how many you have left, and the exact
second the counter refills.

Five ideas and no more: a request and its response, a status code, JSON, a token, and a
rate limit as a budget with a reset time.

There is no token in this file and there never will be. If you have not made one yet,
every cell below still runs, reading from `../data/cache/` instead of the network. Making
a token is the last thing this notebook asks of you, not the first.

#%% md
## Where you are, and whether you have a token

Two setup lines, the same two as notebook 00. The kernel's working directory has to be
`notebooks/` for `../data/cache/` to resolve, and the repository root has to be on
`sys.path` for `import tutorial` to work.

Then `get_token()`. It looks in three places in order: a file called `.env` at the
repository root, then the `GITHUB_TOKEN` environment variable, then nowhere else. If it
finds nothing it returns `None`, which is a normal outcome and not a failure.
`offline_banner()` prints which of the two modes you are in.

Expect exactly one of these two lines, and nothing else:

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

token = get_token()
offline_banner(token)

#%% md
Whichever line printed, keep going. The notebook branches in two places and says so at
both of them.

## The rule about tokens, stated once

A token is a password that a program types instead of a person. It rides along in a
request header, GitHub reads it, and every request carrying it is charged to your account
rather than to the anonymous pool your internet connection shares with strangers.

It never appears in a notebook cell. Not in the source, not in a printed output, not
commented out at the bottom of a cell you meant to clean up later.

The reason is mechanical rather than moral. A `.ipynb` file is plain text holding both the
code you wrote and the output that code produced, and `git commit` takes a byte-for-byte
photograph of that text. Deleting the line tomorrow does not remove it from the history.
The old commit still has it, and `git log -p` will hand it to anyone who asks.

### If you do it anyway

You get an email from GitHub about a leaked secret and the token stops working. GitHub
scans public repositories for credentials, personal access tokens among them, and
automatically revokes the ones it finds [1][2].

Read that as a safety net rather than a defence. It fires after the token is already
public, not before. It does nothing about a private repository, a screenshot, a recording,
or a message you pasted into a chat. A `.env` file plus one line in `.gitignore` costs
nothing and fires first. Open `.gitignore` at the root of this repository: the first line
in it is `.env`.

#%% md
## What a request actually is

Four parts, and you have already met all of them without knowing their names [3][4].

A **method**, which is a verb. `GET` means hand me a copy of this thing. `POST`, `PATCH`
and `PUT` mean here is some data, do something with it. Everything in this series is `GET`.

A **URL**, which names the thing. GitHub's REST API lives under `https://api.github.com`,
so a repository is at `https://api.github.com/repos/philc/vimium` [5].

**Headers**, which are metadata about the request: name and value, colon in between, case
insensitive [4]. This is where the token goes, and where you say what format you want back.

A **body**, which carries data going the other way. MDN is precise about this: only
`PATCH`, `POST` and `PUT` requests have one [4]. Every request in this notebook is a `GET`,
so none of them has a body.

The response comes back with the same shape minus the method: a status code, its own
headers, and a body. Reading those three separately, rather than mashing them into one
blob called "the answer", is most of what this notebook is teaching.

#%% md
## The four headers GitHub wants

`headers()` in `tutorial/github_api.py` builds them. Read the function, it is eleven lines.

`Accept: application/vnd.github+json` asks for the JSON representation. GitHub supports
more than one and changes its defaults over time, so pinning it keeps these notebooks
reproducible [5].

`User-Agent` names you. GitHub's documentation is blunt about this one: "Requests with no
`User-Agent` header will be rejected. If you provide an invalid `User-Agent` header, you
will receive a `403 Forbidden` response" [5]. The helper sets it to `msr-tutorials/1.0`.

`X-GitHub-Api-Version` pins the API's behaviour to a dated version. The helper sends
`2022-11-28`. That is not the newest one: `2026-03-10` was released on 10 March 2026 and is
current. `2022-11-28` stays supported until March 2028 and is what GitHub uses when the
header is absent, so the notebooks pin it deliberately [6]. If you read GitHub's version
page and see a later date than the one in the helper, nothing is broken.

`Authorization: Bearer <token>` appears only when there is a token. The next cell prints
the header *names* for both cases. It prints no values, for the reason above.

#%% code
print("without a token:", sorted(headers(None)))
print("with a token:   ", sorted(headers("not-a-real-token")))
print()
print("Accept:", headers(None)["Accept"])
print("Version:", headers(None)["X-GitHub-Api-Version"])

#%% md
Three headers without a token, four with one. The fourth is `Authorization`, and it is the
only difference between an anonymous request and one charged to you.

## Predict, then run

The first real request. `requests.get(url, headers=...)` sends it and hands back a
`Response` object [7].

GitHub's own quickstart uses `GET /octocat` as its worked first example [5], so this
notebook does too. Predict two things before running the cell, and write them down: what
status code comes back, and what the body looks like.

The `try` block is not decoration. If your network is down, `requests` raises
`requests.exceptions.ConnectionError`, and the rest of this notebook reads from
`../data/cache/` and does not need it.

#%% code
try:
    octocat = requests.get("https://api.github.com/octocat", headers=headers(token), timeout=30)
    print("status code:", octocat.status_code)
    print("content type:", octocat.headers["content-type"])
    print("body length:", len(octocat.text), "characters")
except requests.exceptions.ConnectionError:
    octocat = None
    print("no network, so no live call, and the cached cells below still run")

#%% md
`200` is the status code for "the request succeeded". The content type is
`application/octocat-stream`, which is not JSON, and the body is around 800 characters.

That is the first surprise of the notebook and it is worth sitting with. GitHub's
recommended first call returns an ASCII drawing of a cat. Print it.

#%% code
if octocat is not None:
    print(octocat.text)

#%% md
## Where beginners lose an afternoon

`.text` gives you the body as a string. `.json()` parses that string as JSON and hands back
a Python object, usually a `dict` or a `list` [8]. If the body is not JSON, it raises.

Predict what `octocat.json()` does before you run the next cell.

### If you see this

```
requests.exceptions.JSONDecodeError: Expecting value: line 2 column 16 (char 16)
```

the response body is not JSON. Three usual causes, in order of how often they happen: you
asked `github.com` instead of `api.github.com` and got an HTML page back; the endpoint
genuinely does not serve JSON, which is exactly the case here; or the response was a
`204 No Content` with an empty body [8].

The fix is to look at `.text` and `.headers["content-type"]` first. `Expecting value: line
1 column 1 (char 0)` is the same error against a completely empty body.

#%% code
if octocat is not None:
    try:
        octocat.json()
    except requests.exceptions.JSONDecodeError as problem:
        print(type(problem).__name__)
        print(problem)

#%% md
The exception class is `requests.exceptions.JSONDecodeError`, added in requests 2.27.0 in
January 2022. On an older pinned version you would see `json.decoder.JSONDecodeError` or a
bare `ValueError` for the same mistake, so the name in a search result may not match the
name on your screen [9].

## An endpoint that does return JSON

JSON is a text format for structured data, built from objects and arrays, readable by
every language anyone uses [10]. `.json()` turns GitHub's text into Python: an object
becomes a `dict`, an array becomes a `list`, a JSON `null` becomes `None`.

From here on the notebook uses `get()` from `tutorial/github_api.py` rather than raw
`requests`. It does three things the raw call does not: builds the headers, writes every
response to `../data/cache/`, and reads from that cache when the file is already there.
It returns a pair, `(data, source)`, where `source` is the string `cache` or `network`.

`philc/vimium` is one of the 90 conventional OSS projects in the file notebook 00 loaded.
Expect `source` to read `cache`, a `dict`, and 85 keys.

#%% code
repo, source = get("/repos/philc/vimium", token=token)

print("source:", source)
print("type:", type(repo).__name__)
print("keys:", len(repo))

#%% md
Eighty-five keys for one repository. GitHub returns everything it knows and lets you
ignore what you did not want, which is the opposite of how a database query works and
takes some getting used to.

Six of those keys carry most of what this series needs.

#%% code
for key in ["full_name", "language", "created_at", "stargazers_count", "forks_count", "subscribers_count"]:
    print(f"{key:<20} {repo[key]!r}")

#%% md
Nested values work the same way, one bracket at a time. `repo["owner"]` is itself a `dict`
and `repo["license"]` is either a `dict` or `None`, because a repository can have no
licence at all. Reaching into a nested value without checking is how notebooks acquire
`TypeError: 'NoneType' object is not subscriptable`, and notebook 04 spends real time on
it.

#%% code
print("owner login: ", repo["owner"]["login"])
print("licence:     ", repo["license"]["name"] if repo["license"] else "none")

#%% md
## Beside the file from notebook 00

The `Filtered-OSS-Project-Info.csv` you loaded in notebook 00 records 23,382 stars for
`philc/vimium`. The cached API response says 26,712.

Neither number is wrong. The CSV is a photograph taken when the paper's authors ran their
scraper; the API answers about the repository as it stands now. A difference of 3,330 stars
is what accumulated in between. Every field in that CSV has the same property, and any
analysis that mixes a scraped file with a live API call is comparing two different days.

Write the date of your data collection down. It is a methods-section sentence, and papers
get dinged for omitting it.

#%% md
## Status codes

The number GitHub sends back before anything else. Nine of them show up in this series
[11].

| Code | What it means | Where you meet it |
|---|---|---|
| 200 | the request succeeded | every working call |
| 301 | moved permanently, new address in the `Location` header | a renamed repository |
| 304 | not modified, your cached copy is current | conditional requests |
| 401 | no valid credentials | a token that is expired, revoked, or misspelt |
| 403 | understood, refused, and re-authenticating will not help | rate limits, missing `User-Agent` |
| 404 | no such thing here | a typo in the owner or repository name |
| 422 | understood the syntax, could not process the instructions | a malformed search query |
| 429 | too many requests in a time window | rate limits |
| 500 | the server broke | GitHub having a bad day |

Two of those pairs are worth pulling apart now. 401 against 403: 401 means the server does
not know who you are, 403 means it knows and is refusing anyway, so retrying a 403 with
better credentials achieves nothing [11]. And 403 against 429, which is the whole of the
rate-limit section below.

#%% md
## Predict: what does a 404 do to your program

`requests` gives you two ways to react to a bad status, and the default catches people out.

Predict this before running the cell: `requests.get()` is pointed at a repository that does
not exist. Does it raise an exception, or does it return a `Response` you have to inspect?

#%% code
missing = "/repos/philc/vimium-does-not-exist"

try:
    absent = requests.get(f"https://api.github.com{missing}", headers=headers(token), timeout=30)
    print("status_code:", absent.status_code)
    print("ok:", absent.ok)
    print("body:", absent.json())
except requests.exceptions.ConnectionError:
    absent = None
    print("no network, so this cell has nothing to report")

#%% md
No exception. `requests.get()` returns a `Response` whose `.status_code` is 404 and whose
`.ok` is `False`, and your program carries on as though nothing happened [8].

Worse, `.json()` succeeds. The 404 body is perfectly valid JSON, so a script that goes
straight from `requests.get()` to `.json()` gets back
`{"message": "Not Found", "documentation_url": ..., "status": "404"}` and, if it is looking
for a key that is missing, fails four functions later with a `KeyError` that names the
wrong culprit.

The requests documentation says it plainly: the success of the call to `.json()` does not
indicate the success of the response [8]. Check `.status_code`, or call
`.raise_for_status()`, which turns any 4xx or 5xx into a `requests.exceptions.HTTPError`
at the point where the mistake was made [8].

### If you see this

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.github.com/repos/philc/vimium-does-not-exist
```

`raise_for_status()` did its job. Read the URL at the end of the message character by
character: a capital letter in the wrong place, a missing `/repos/` segment, or an owner
name that has since changed will all produce it.

#%% md
### Exercise 1

Confirm the behaviour rather than trusting the paragraph above. `absent` is the response
from the missing repository. Put its status code in `absent_status`.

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
<details><summary>Solution</summary>

```python
absent_status = absent.status_code
```

`requests` never raises on a 4xx or 5xx of its own accord. It raises for problems below
HTTP: DNS failures, refused connections, timeouts, TLS errors. Anything the server
answered, however unhappily, comes back as a `Response`.

</details>

## The budget

Here is the part that decides whether your data collection finishes tonight or on Thursday.

GitHub caps how many REST requests you may make in an hour. Predict the two numbers before
running the next cell: how many does an anonymous request get, and how many does an
authenticated one get. The gap between your two guesses matters more than either guess.

#%% md
The `/rate_limit` endpoint reports the current state of every budget GitHub keeps for you.
`rate_limit()` in `tutorial/github_api.py` calls it and returns the `core` block, which is
the one that governs ordinary REST calls.

The single most useful property of this endpoint: calling it does not spend any of your
budget [12]. You can ask how much money is in the account without paying a fee to ask.

Expect a dict with four keys. With no token, `limit` is 60. With a token, it is 5000.

#%% code
try:
    core = rate_limit(token=token)
    print(core)
except requests.exceptions.ConnectionError:
    core = None
    print("no network, so no live reading, and the cells below say so and stop")

#%% md
Four keys: `limit`, `used`, `remaining`, and `reset`.

**60 requests per hour without a token, and they are counted per IP address** [13]. That is
per address, not per person, so a shared campus network, a lab machine, a VPN exit node or
a CI runner spends one bucket between everybody on it. Sixty is roughly one repository
every minute. A loop over the 283 projects in notebook 00 stops working on the sixty-first
one.

**5,000 requests per hour with a personal access token**, counted per user rather than per
address [13]. Same number for classic and fine-grained tokens. That is eighty-three times
more, and it is the entire reason the token section exists.

Verify whichever one applies to you.

#%% md
### Exercise 2

Assert that the limit you are running under is one of the two documented numbers, and print
which mode you are in.

#%% code
if core is None:
    print("no live reading available, so nothing to assert here")
else:
    check(
        core["limit"] in (60, 5000),
        f"GitHub reported a limit of {core['limit']}. Two values are expected: 60 per hour "
        "for unauthenticated requests, counted per IP address, and 5,000 per hour for a "
        "request carrying a personal access token, counted per user. A third number means "
        "something else is authenticating you: a GitHub App installation token starts at "
        "5,000 and scales up, and GITHUB_TOKEN inside GitHub Actions gets 1,000 per "
        "repository.",
    )
    print("mode:", "authenticated" if core["limit"] == 5000 else "anonymous")

#%% md
<details><summary>Solution</summary>

```python
check(core["limit"] in (60, 5000), "...")
```

The 60 is shared with everyone behind your IP address, which is why `remaining` can be
lower than you expect on a first run. Somebody else on the same network may have spent it.

</details>

## Reading the budget without asking for it

Every response GitHub sends carries the same numbers in its headers, so you never need a
separate call to find out where you stand. GitHub's own advice is to read the headers
rather than poll `/rate_limit` [13].

Five headers, all lowercase by convention and all case-insensitive in practice [4], quoted
from GitHub's documentation [13]:

| Header | GitHub's description |
|---|---|
| `x-ratelimit-limit` | the maximum number of requests that you can make per hour |
| `x-ratelimit-remaining` | the number of requests remaining in the current rate limit window |
| `x-ratelimit-used` | the number of requests you have made in the current rate limit window |
| `x-ratelimit-reset` | the time at which the current rate limit window resets, in UTC epoch seconds |
| `x-ratelimit-resource` | the rate limit resource that the request counted against |

The `octocat` response from earlier carries all five. It cost one request, and here is the
receipt.

#%% code
if octocat is not None:
    for name, value in sorted(octocat.headers.items()):
        if name.lower().startswith("x-ratelimit"):
            print(f"{name:<24} {value}")

#%% md
`used` plus `remaining` equals `limit`, which is the only arithmetic in this section.

`reset` is the one that trips people. It is not a number of seconds to wait. It is a Unix
timestamp: seconds since 1 January 1970, UTC [13]. Read as a duration it looks like fifty
thousand years, which is a memorable way to discover the mistake.

`datetime.fromtimestamp(value, tz=timezone.utc)` turns it into a real moment. Leave the
`tz` argument off and Python interprets it in your local zone, which is a different bug
that only shows up when you are not in London.

#%% md
### Exercise 3

Turn `core["reset"]` into a `datetime`, put it in `reset_at`, and confirm it is in the
future. The window is an hour long, so the answer is somewhere between now and an hour
from now.

#%% code
from datetime import datetime, timezone

if core is None:
    print("no live reading available, so nothing to assert here")
else:
    reset_at = datetime.fromtimestamp(core["reset"], tz=timezone.utc)
    now = datetime.now(timezone.utc)

    check(
        reset_at > now,
        f"reset_at came out as {reset_at}, which is not in the future. The header value "
        f"{core['reset']} is epoch seconds, an absolute moment, not the number of seconds "
        "left to wait. Passing it to timedelta(seconds=...) or adding it to now() gives a "
        "date tens of thousands of years out. Use datetime.fromtimestamp(value, "
        "tz=timezone.utc).",
    )
    print("window refills at", reset_at.isoformat(), "in", round((reset_at - now).total_seconds() / 60), "minutes")

#%% md
<details><summary>Solution</summary>

```python
reset_at = datetime.fromtimestamp(core["reset"], tz=timezone.utc)
```

To show it in your own timezone, call `.astimezone()` on the result. Convert, do not
reinterpret: `datetime.fromtimestamp(core["reset"])` with no `tz` gives the right wall
clock time by accident and the wrong `tzinfo` deliberately, which then poisons any
arithmetic you do with it.

</details>

## When the budget runs out

Two things happen at once, and they are separate facts.

The status code is `403 Forbidden` or `429 Too Many Requests` [14]. Not one or the other
reliably. GitHub's documentation lists both for both kinds of limit, so a program that
tests `if response.status_code == 429` will miss half the cases.

The header `x-ratelimit-remaining` reads `0`. That is the signal that actually
distinguishes a rate limit from every other 403, and 403 has plenty of other causes:
a missing `User-Agent`, a repository you cannot see, an organisation policy [11][15].

The rule to write down: a 403 or a 429 with `x-ratelimit-remaining: 0` is your primary
budget, spent. Wait until `x-ratelimit-reset` and continue. A 5xx status, or a
`requests.exceptions.ConnectionError`, is GitHub's problem rather than yours, and
https://www.githubstatus.com/ will tell you which.

### If you see this

```
403 Client Error: rate limit exceeded for url: https://api.github.com/repos/philc/vimium
```

or the same sentence with `429`. Do not retry in a loop. Print
`response.headers["x-ratelimit-reset"]`, convert it as you did above, and either wait or
get a token. A token turns 60 into 5,000, which is usually the whole fix.

#%% md
## The other limit, the one you cannot see coming

Secondary rate limits sit on top of the hourly budget and catch bursts rather than
volume [13]. Too many concurrent requests, more than 100. Too many requests to one endpoint
in a minute. Too much server CPU time in a minute. The numbers move without notice, and
GitHub says outright that you may hit one for undisclosed reasons.

Older tutorials and older Stack Overflow answers call this the "abuse rate limit". That
name is retired. The current documentation says "secondary rate limit" everywhere, so
search for that phrase instead if you go looking [13].

There is no endpoint that reports your secondary-limit status. `/rate_limit` does not cover
it. You find out by hitting one.

When you do, the response may carry a `retry-after` header. GitHub's instructions, in
priority order [13]: if `retry-after` is present, wait that many seconds. Otherwise, if
`x-ratelimit-remaining` is `0`, wait until `x-ratelimit-reset`. Otherwise wait at least a
minute, and back off exponentially if it happens again. Continuing to hammer the API while
limited can get your integration banned.

Practically, for this series: make requests one at a time, not in parallel [16]. The
`paginate()` helper in `tutorial/github_api.py` sleeps half a second between pages for
exactly this reason.

#%% md
## Spending the budget on purpose

Four repositories, one request each, in a plain loop. Every one of the four is already in
`../data/cache/`, so this cell costs nothing whether or not you have a token, and the
`source` column proves it.

Two of the four are OSS4SG projects from the paper's dataset [17] and one is conventional
OSS. `chaynHQ/little-window` is in neither file, and notebook 08 explains why.

Expect four rows, all reading `cache`, and star counts spanning three orders of magnitude.

#%% code
slugs = ["philc/vimium", "oppia/oppia", "OpenRefine/OpenRefine", "chaynHQ/little-window"]

for slug in slugs:
    data, where = get(f"/repos/{slug}", token=token)
    print(f"{slug:<26} {where:<8} {data['stargazers_count']:>6} stars  {data['language']}")

#%% md
Four `cache` rows and no network traffic at all. That is the design of this series: the
expensive part happened once, the result is on disk, and every rerun is free. Notebook 03
takes the caching apart and shows you when it lies to you.

Check what the loop cost you.

#%% code
if core is None:
    print("no live reading to compare against")
else:
    after = rate_limit(token=token)
    print(f"remaining before the loop: {core['remaining']}")
    print(f"remaining after the loop:  {after['remaining']}")

#%% md
The two numbers should be equal, or within one or two if something else on your machine is
talking to GitHub. Four repositories read, nothing spent.

## Making a token

Sixty requests per hour is enough for this notebook and not enough for notebook 05. The
click path, current as of GitHub's documentation today [18]:

your profile picture, top right of any GitHub page, then **Settings**, then **Developer
settings** in the left sidebar, then **Personal access tokens**, then **Fine-grained
tokens**, then **Generate new token**. Give it a name, pick an expiry from the list GitHub
offers, and choose yourself under **Resource owner**.

Then stop. Do not touch the **Permissions** section at all. GitHub's own wording: "Tokens
always include read-only access to all public repositories on GitHub" [18]. Every
repository this series reads is public, so a token with zero permissions granted does
everything you need, and a token with zero permissions cannot do any damage if it leaks.

Fine-grained tokens have been generally available since 18 March 2025 [19]. If you find a
page calling them a beta, it predates that.

Copy the token once, because GitHub will not show it again. Then, in a terminal at the root
of this repository:

```
cp .env.example .env
```

and open `.env` in an editor, replacing the placeholder after `GITHUB_TOKEN=` with what you
copied. Restart the kernel, run this notebook again, and the first cell prints the other
line.

#%% md
### If you see this

```
{"message": "Bad credentials", "documentation_url": "https://docs.github.com/rest", "status": "401"}
```

The token reached GitHub and GitHub rejected it. Three causes, commonest first. The token
was copied with a trailing space or a line break. The token has expired, which is what an
expiry date does. Or `.env` was edited after the kernel started, in which case the kernel
is still holding the old value and Kernel > Restart Kernel is the fix.

A related failure looks different and confuses people more: the `Authorization` header
containing the literal string `Bearer None`, which happens when the file was never read at
all. `get_token()` returns `None` rather than a broken string, and `headers()` omits the
`Authorization` header entirely when the token is `None`, so this repository turns that
particular bug into an anonymous request instead of a 401. You lose the 5,000 and keep the
60.

#%% md
### If you see this

```
403 Forbidden
Request forbidden by administrative rules. Please make sure your request has a User-Agent
header (https://docs.github.com/en/rest/overview/resources-in-the-rest-api#user-agent-required).
```

GitHub requires a `User-Agent` header on every request and rejects the ones that arrive
without a valid one [5]. Note the body: plain text, not JSON, so `.json()` on this response
raises `JSONDecodeError` and hides the actual message from you. `.text` shows it.

`headers()` in this repository always sets a `User-Agent`, so the notebooks do not hit
this. Hand-rolled `requests.get(url)` calls with no `headers=` argument are the ones at
risk.

#%% md
## What you can do now

You can make a `GET` request and read its status code, its headers and its body as three
separate things. You can tell a 404 that returned quietly from a 404 that raised, and you
know which one `requests` does by default. You can read your remaining budget out of any
response without spending a request to find it, and convert the reset time into a moment
rather than a duration.

Notebook 03 takes the next step and the awkward one: pagination. GitHub hands back 30
items per page by default, `len()` on that list says 30, and nothing anywhere says the
word "truncated". Every commit count in the paper depends on getting that right.

#%% md
## References

[1] GitHub, "About secret scanning." [Online]. Available:
https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning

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

[12] GitHub, "Rate limit," REST API endpoints for rate limits. [Online]. Available:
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
