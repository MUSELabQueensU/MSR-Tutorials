#%% md
# 02. Your first API call

The two CSV files behind notebook 00 did not fall out of the sky. Somebody wrote a program
that asked github.com about a few hundred repositories, one HTTP request at a time, and
wrote the answers to disk. This notebook is that first request, made by hand, slowly.

Twenty minutes from now you will have asked GitHub for a repository and pulled three
separate things out of its answer: the status code, the headers, and the body. You will
know how many requests per hour you are allowed, how many you have left, and the exact
second the counter refills.

Five ideas carry the notebook: a request and its response, a status code, JSON, a token,
and a rate limit as a budget with a reset time. The disk cache, the secondary limits and
the pagination preview at the end all hang off one of those five, and each is named where
it arrives rather than announced here.

There is no token in this file and there never will be. If you have not made one yet,
every cell below still runs, reading from `../data/cache/` instead of the network. Making
a token is the last thing this notebook asks of you, not the first.

#%% md
## Where you are, and whether you have a token

Two setup lines first, the same two as notebook 00. The kernel's working directory has to
be `notebooks/` for `../data/cache/` to resolve, and the repository root has to be on
`sys.path` for `import tutorial` to work.

Then `get_token()`. It looks in three places in order: a file called `.env` at the
repository root, then the `GITHUB_TOKEN` environment variable, then an interactive prompt
that appears only if you ask for it with `get_token(prompt=True)`. The notebooks take the
default, `prompt=False`, so an unattended run never stops to wait for typing. If none of
the three yields anything it returns `None`, which is a normal outcome and not a failure.
`offline_banner()` prints which of the two modes you are in.

Expect exactly one of these two lines from the second cell, and nothing else:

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
Whichever line printed, keep going. Every cell that needs the network says so in its own
output when it cannot get there, and then the notebook carries on.

## The rule about tokens, stated once

A token is a password that a program types instead of a person. It rides along in a
request header, GitHub reads it, and every request carrying it is charged to your account
rather than to the anonymous pool your internet connection shares with strangers.

It never appears in a notebook cell. Not in the source, not in a printed output, not
commented out at the bottom of a cell you meant to clean up later.

The reason is mechanical rather than moral. A `.ipynb` file is plain text holding both the
code you wrote and the output that code produced, and `git commit` takes a byte-for-byte
photograph of that text. Deleting the line tomorrow does not remove it from the history.
The old commit still has it, and `git log -p` hands it to anyone who asks.

### If you do it anyway

You get an email from GitHub about a leaked secret, and the token stops working. GitHub
scans public repositories for credentials, personal access tokens among them, and
automatically revokes the ones it finds [1][2].

Read that as a safety net rather than a defence. It fires after the token is already
public, not before. It does nothing about a private repository, a screenshot, a screen
recording, or a message pasted into a chat window. A `.env` file plus one line in
`.gitignore` costs nothing and fires first. Open `.gitignore` at the root of this
repository: the first line in it is `.env`.

#%% md
## What a request actually is

Four parts, and you have met all of them already without knowing their names [3][4].

A **method**, which is a verb. `GET` means hand me a copy of this thing. `POST`, `PATCH`
and `PUT` mean here is some data, do something with it. Everything in this series is `GET`.

A **URL**, which names the thing. GitHub's REST API lives under `https://api.github.com`,
so one repository sits at `https://api.github.com/repos/philc/vimium` [5].

**Headers**, which are metadata about the request: a name, a colon, a value, and the name
is case insensitive [4]. This is where the token goes, and where you say what format you
want back.

A **body**, which carries data in the other direction. MDN is precise about this: only
`PATCH`, `POST` and `PUT` requests have one [4]. Every request in this notebook is a `GET`,
so none of them has a body at all.

The response comes back with the same shape minus the method: a status code, its own
headers, and a body. Reading those three as three separate things, rather than as one blob
called "the answer", is most of what this notebook is teaching.

### The four headers GitHub wants

`headers()` in `tutorial/github_api.py` builds them, and the function is eleven lines long.

`Accept: application/vnd.github+json` asks for the JSON representation. GitHub supports
more than one format and changes its defaults over time, so pinning this keeps the
notebooks reproducible [5].

`User-Agent` names you. GitHub's documentation is blunt: "Requests with no `User-Agent`
header will be rejected. If you provide an invalid `User-Agent` header, you will receive a
`403 Forbidden` response" [5]. The helper sets it to `msr-tutorials/1.0 (teaching
material)`.

`X-GitHub-Api-Version` pins the API's behaviour to a dated version. The helper sends
`2022-11-28`. That is not the newest one. `2026-03-10` was released on 10 March 2026 and is
current, while `2022-11-28` stays supported until March 2028 and is what GitHub falls back
to when the header is missing [6]. If you read GitHub's version page and find a later date
than the one in the helper, nothing is broken.

`Authorization: Bearer <token>` appears only when there is a token. The first cell below
prints header *names* for both cases and no values, for the reason two sections up.

#%% code
print("without a token:", sorted(headers(None)))
print("with a token:   ", sorted(headers("not-a-real-token")))

#%% code
for name, value in sorted(headers(None).items()):
    print(f"{name:<22} {value}")

#%% md
### Exercise 1

The two dictionaries printed above differ by exactly one name. Count the names in each and
put the name that only the second one has into `extra_header`.

`headers()` is ordinary Python and touches no network, so this exercise runs identically
whether or not you have a token and whether or not you are online.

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

`Authorization` is the whole of the difference between an anonymous request and one charged
to you. Three headers go out either way, and the fourth is what buys you the 5,000.

Sets subtract in one direction only. `anonymous - authenticated` is empty, which is a
different true statement about the same two dictionaries and not the one the exercise asked
for.

</details>

#%% md
## Predict, then run

Now the first real request. `requests.get(url, headers=...)` sends it and hands back a
`Response` object [7]. `timeout=30` is a ceiling in seconds, not milliseconds and not a
count of retries: give up if GitHub has sent nothing for thirty seconds.

GitHub's own quickstart uses `GET /octocat` as its worked first example [5], so this
notebook does the same. Predict two things before running the cell and write them down:
what status code comes back, and what the body looks like.

The `try` block is not decoration. When the network is unreachable, `requests` raises
`requests.exceptions.ConnectionError` rather than returning anything, and every cell after
this one reads from `../data/cache/` and does not need the network.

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
`200` is the status code for "the request succeeded". The body is a bit under a thousand
characters. GitHub also echoed back the API version it applied, which is the one the helper
asked for, and that echo is how you confirm a version header was honoured rather than
ignored.

The content type is `application/octocat-stream`, which is not JSON. That is the first
surprise in this notebook and it is worth sitting with, because GitHub's recommended first
call returns an ASCII drawing of a cat holding a speech bubble. The quotation in the bubble
changes between calls, which is why the character count moves if you run the cell twice.
Print it.

#%% code
if octocat is not None:
    print(octocat.text)
else:
    print("the cat lives on the network only and was never written to ../data/cache/")
    print("nothing downstream depends on it, and every cell below reads from the cache")

#%% md
## Where beginners lose an afternoon

`.text` gives you the body as a string. `.json()` parses that string as JSON and hands back
a Python object, usually a `dict` or a `list` [7]. When the body is not JSON, it raises.

Predict what `octocat.json()` does before running the next cell. Two outcomes are plausible
and only one of them happens.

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
It raised, on any run that reached the network. The exception class is
`requests.exceptions.JSONDecodeError`, added in requests 2.27.0 in January 2022. On an older pinned version the same mistake raises
`json.decoder.JSONDecodeError` or a bare `ValueError`, so the name in a search result may
not match the name on your screen [9].

### If you see this

```
requests.exceptions.JSONDecodeError: Expecting value: line 2 column 16 (char 16)
```

the response body is not JSON. Three usual causes, commonest first: you asked `github.com`
instead of `api.github.com` and got an HTML page back; the endpoint does not serve JSON at
all, which is what happened here; or the response was a `204 No Content` with an empty body
[8].

The fix is to look at `.text` and `.headers["content-type"]` before anything else. The
variant `Expecting value: line 1 column 1 (char 0)` is the same error against a completely
empty body.

## An endpoint that does return JSON

JSON is a text format for structured data, built out of objects and arrays, and readable
by every language anyone uses [10]. `.json()` turns GitHub's text into Python: an object
becomes a `dict`, an array becomes a `list`, and a JSON `null` becomes `None`.

From here the notebook uses `get()` from `tutorial/github_api.py` instead of raw
`requests`. It does three things the raw call does not: it builds the headers, it writes
every response into `../data/cache/`, and it reads from that cache when the file is already
there. It returns a pair, `(data, source)`, where `source` is the string `cache` or
`network`.

`philc/vimium` is one of the 90 conventional OSS projects in the file notebook 00 loaded.
Expect `source` to read `cache` and the type to be `dict`. The key count is 84 or 85
depending on whether you sent a token, and the extra one is `permissions`, which GitHub
attaches only to a request it can pin to an account. The copy in `../data/cache/` was saved
from an authenticated call, so reading it prints 85 in either mode.

#%% code
repo, source = get("/repos/philc/vimium", token=token)

print("source:", source)
print("type:  ", type(repo).__name__)
print("keys:  ", len(repo))

#%% md
Eighty-five keys in the cached copy, eighty-four had you asked GitHub yourself without a
token. Either way, GitHub returns everything it knows and leaves you to ignore the parts
you did not want, which is the opposite of how a database query behaves and takes some
getting used to.

Six of those keys carry most of what this series needs. Nested values work the same way,
one bracket at a time: `repo["owner"]` is itself a `dict`, and `repo["license"]` is either
a `dict` or `None`, because a repository can carry no licence at all. Reaching into a
nested value without checking is how notebooks acquire
`TypeError: 'NoneType' object is not subscriptable`, and notebook 04 spends real time on it.

#%% code
for key in ["full_name", "language", "created_at", "stargazers_count", "forks_count", "subscribers_count"]:
    print(f"{key:<20} {repo[key]!r}")

#%% code
print("owner login:", repo["owner"]["login"])
print("licence:    ", repo["license"]["name"] if repo["license"] else "none")

#%% md
### Exercise 2

`repo` came out of `../data/cache/repos_philc_vimium.json`, a file committed to this
repository, so it is on your disk whether or not you have a token and whether or not you
are online. Put the number of keys in it into `repo_keys`.

The assertion checks the owner login at the same time, because a key count on its own would
pass for the wrong repository as readily as for the right one.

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

`len()` on a `dict` is its key count, the same number `len(repo.keys())` returns. Neither
one recurses. `repo["owner"]` is a `dict` in its own right with its own keys, and none of
those are counted here.

</details>

#%% md
## Beside the file from notebook 00

`Filtered-OSS-Project-Info.csv` has a row for `philc/vimium` with a star count in it. The
API answer you loaded a moment ago has a star count too. Put them side by side.

Expect two different numbers and a gap in the thousands.

#%% code
import pandas as pd

oss = pd.read_csv("../data/sample/Filtered-OSS-Project-Info.csv")
scraped = int(oss.loc[oss["name"] == "philc/vimium", "numStars"].iloc[0])

print("the CSV says:", scraped)
print("the API says:", repo["stargazers_count"])
print("gap:         ", repo["stargazers_count"] - scraped)

#%% md
Neither number is wrong. The CSV is a photograph taken when the paper's authors ran their
scraper. The API answers about the repository as it stands today. The gap is what
accumulated in between, and every other field in that file has the same property.

An analysis that mixes a scraped file with a live API call is comparing two different days.
Write the date of your data collection down. That is a methods-section sentence, and papers
get dinged for leaving it out.

## Status codes

The number GitHub sends back before anything else. Nine of them turn up in this series [11].

| Code | What it means | Where you meet it |
|---|---|---|
| 200 | the request succeeded | every working call |
| 301 | moved permanently, new address in the `Location` header | a renamed repository |
| 304 | not modified, your cached copy is current | conditional requests |
| 401 | no valid credentials | a token expired, revoked, or mistyped |
| 403 | understood, refused, and re-authenticating will not help | rate limits, missing `User-Agent` |
| 404 | no such thing here | a typo in the owner or repository name |
| 422 | syntax understood, instructions could not be processed | a malformed search query |
| 429 | too many requests in a time window | rate limits |
| 500 | the server broke | GitHub having a bad day |

Two pairs are worth pulling apart. 401 against 403: a 401 says the request carried no valid
credentials, so supplying them is the fix. A 403 says the server understood the request and
refused it, and MDN is exact about what separates the two: for a 403, "authenticating or
re-authenticating makes no difference" [11][15]. That is why a request with no
`User-Agent` comes back 403 rather than 401. The server has no idea who sent it, and no
credential would have helped. And 403 against 429, which is the whole of the rate-limit
section below.

## Predict: what does a 404 do to your program

`requests` gives you two ways to react to a bad status, and the default catches people out.

Predict this one before running the cell. `requests.get()` is pointed at a repository that
does not exist. Does it raise an exception, or does it hand back a `Response` you have to
inspect yourself?

The second cell then calls `.raise_for_status()` on the same response, which is the other
way.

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
The first cell raised nothing. `requests.get()` handed back a `Response` whose
`.status_code` is 404 and whose `.ok` is `False`, and a program that never looks at either
one carries on as though nothing happened [7].

Worse, `.json()` succeeded. The 404 body is well-formed JSON, so a script that goes
straight from `requests.get()` to `.json()` receives
`{"message": "Not Found", "documentation_url": ..., "status": "404"}` and then fails four
functions later with a `KeyError` naming the wrong culprit. The requests documentation puts
it plainly: the success of the call to `.json()` does not indicate the success of the
response [8].

`.raise_for_status()` is the opt-in. It converts any 4xx or 5xx into a
`requests.exceptions.HTTPError` at the point where the mistake was made.

### If you see this

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.github.com/repos/philc/vimium-does-not-exist
```

read the URL at the end character by character. A capital letter in the wrong place, a
missing `/repos/` segment, or an owner who has since renamed their account all produce it.

Confirm the 404 rather than trusting the paragraph. `absent` holds the response from the
missing repository, and the cell below reads its status code and asserts on it. That
assertion needs a live response, so it prints a line and stops when there is none, which is
why it is not one of the three numbered exercises.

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
`requests` never raises on a 4xx or a 5xx of its own accord. It raises for problems
underneath HTTP: DNS failures, refused connections, timeouts, TLS errors. Anything the
server answered, however unhappily, arrives as a `Response`.

## The budget

Here is the part that decides whether your data collection finishes tonight or on Thursday.

GitHub caps how many REST requests you may make in an hour. Predict the two numbers before
running the next cells: how many does an anonymous request get, and how many does an
authenticated one get. The gap between your two guesses matters more than either guess.

The `/rate_limit` endpoint reports the current state of every budget GitHub keeps for you.
`rate_limit()` in `tutorial/github_api.py` calls it and returns the `core` block, which is
the one governing ordinary REST calls. The response also carries a top-level `rate` object
that GitHub has marked as closing down, so read `resources.core` and ignore `rate` [12].

The useful property of this endpoint, in GitHub's own words: calling it "does not count
against your primary rate limit, but it can count against your secondary rate limit" [13].
You can ask how much money is in the account without paying a fee to ask, so long as you do
not ask hundreds of times a minute.

Two cells. The first asks, and prints nothing at all when it works. The second prints four
field names and the four numbers behind them.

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

**60 requests per hour without a token, counted per IP address** [13]. Per address, not per
person, so a shared campus network, a lab machine, a VPN exit node or a CI runner spends one
bucket between everybody sitting behind it. Sixty an hour is one repository a minute. A loop
over the 90 conventional OSS projects from notebook 00 stops working on the sixty-first one.

**5,000 requests per hour with a personal access token, counted per user** [13]. The same
number for classic and fine-grained tokens. That is more than eighty times the anonymous
allowance, and it is the entire reason the token section exists.

The 60 is shared with everyone behind your IP address, which is why `remaining` can start
lower than you expect on a first run. Somebody else on the same network may have spent it.

The cell below asserts that the limit you are running under is one of those two documented
numbers, then prints which mode you are in. It needs a live reading, so it stops politely
without one.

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
## Reading the budget without asking for it

Every response GitHub sends carries the same numbers in its own headers, so a separate call
is rarely needed. GitHub's advice is to read the headers rather than poll `/rate_limit`
[13].

Five headers. GitHub's documentation writes them in lowercase, and the cell below prints
them back as `X-RateLimit-Limit` and its four siblings, because that is the casing GitHub's
server puts on the wire. Both spellings name one header. HTTP header names are case
insensitive [4], and `requests` stores a response's headers in a dictionary that honours
that, so `response.headers["x-ratelimit-limit"]` and `response.headers["X-RateLimit-Limit"]`
return the same value. Write the lowercase form, match on the lowercase form, and stop
thinking about it. The descriptions below are GitHub's own [13]:

| Header | GitHub's description |
|---|---|
| `x-ratelimit-limit` | the maximum number of requests that you can make per hour |
| `x-ratelimit-remaining` | the number of requests remaining in the current rate limit window |
| `x-ratelimit-used` | the number of requests you have made in the current rate limit window |
| `x-ratelimit-reset` | the time at which the current rate limit window resets, in UTC epoch seconds |
| `x-ratelimit-resource` | the rate limit resource that the request counted against |

The `octocat` response from earlier carries all five. It cost one request, and here is the
receipt. The second cell looks one of those headers up twice, once in each casing, and gets
the same number back both times. The third checks the only arithmetic in this section.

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
Those five numbers may disagree with the ones `/rate_limit` printed a few cells ago. They
are two snapshots taken at two different moments, and if an hour boundary fell between them
the window reset in between. A header describes the request that carried it, not the
present.

`reset` is the field that trips people. It is not a number of seconds to wait. It is a Unix
timestamp, meaning seconds elapsed since 1 January 1970, UTC [13]. Feed a value like
`1785153180` to `timedelta(seconds=...)` and Python reports 20,661 days, which is a little
over fifty six years, and that absurdity is a memorable way to find the mistake.

`datetime.fromtimestamp(value, tz=timezone.utc)` turns it into a real moment. Leave the
`tz` argument off and Python reads it in your local zone instead, which is a quieter bug
that only shows up when you are not in London.

### Exercise 3, the optional one

This is the only exercise here that needs the network. Without a live reading it prints one
line and stops, and the two exercises above have already run their assertions by this point.

Turn `core["reset"]` into a `datetime`, put it in `reset_at`, and confirm it lies in the
future. The window is an hour long, so the answer sits somewhere between now and an hour
from now.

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

To show it in your own zone, call `.astimezone()` on the result. Convert, do not
reinterpret: `datetime.fromtimestamp(core["reset"])` with no `tz` gives the right wall
clock by accident and the wrong `tzinfo` deliberately, which then poisons every calculation
downstream of it.

</details>

#%% md
## When the budget runs out

Two things happen at once, and they are separate facts.

The status code is `403 Forbidden` or `429 Too Many Requests` [14]. Not one or the other
reliably. GitHub's documentation lists both codes for both kinds of limit, so a program
testing `if response.status_code == 429` misses half the cases.

The header `x-ratelimit-remaining` reads `0`. That is the signal that actually separates a
rate limit from every other 403, and 403 has plenty of other causes: a missing
`User-Agent`, a repository you are not allowed to see, an organisation policy [11][15].

The rule to write down: a 403 or a 429 carrying `x-ratelimit-remaining: 0` is your primary
budget, spent. Wait until `x-ratelimit-reset` and carry on. A 5xx status, or a
`requests.exceptions.ConnectionError`, is GitHub's problem rather than yours, and
https://www.githubstatus.com/ says which.

### If you see this

```
status_code               403
x-ratelimit-remaining     0
```

or the same pair with `429` in the first line, you are out of budget. Do not retry in a
loop. Print `response.headers["x-ratelimit-reset"]`, convert it the way you did above, and
either wait or get a token. A token turns 60 into 5,000, which is usually the whole of the
fix.

GitHub does not publish a fixed wording for the message in the body of a rate-limited
response, so match on the status code and the header rather than on a string. Print
`response.text` and read whatever actually arrived.

## The other limit, the one you cannot see coming

Secondary rate limits sit on top of the hourly budget and catch bursts rather than volume
[13]. Too many concurrent requests, where the ceiling is 100. Too many requests to a single
endpoint in one minute. Too much server CPU time in one minute. The thresholds move without
notice, and GitHub says outright that you may hit one for undisclosed reasons.

Older tutorials and older Stack Overflow answers call this the "abuse rate limit". That
name is retired. Current documentation says "secondary rate limit" everywhere, so search
for that phrase instead when you go looking [13].

No endpoint reports your secondary-limit status. `/rate_limit` does not cover it. You find
out by hitting one, and when you do the response may carry a `retry-after` header. GitHub's
instructions, in priority order [13]: if `retry-after` is present, wait that many seconds.
Otherwise, if `x-ratelimit-remaining` is `0`, wait until `x-ratelimit-reset`. Otherwise wait
at least a minute, and back off exponentially if it happens again. Continuing to hammer the
API while limited can get your integration banned.

For this series that reduces to one habit: make requests one at a time, never in parallel
[16]. The `paginate()` helper in `tutorial/github_api.py` sleeps half a second between pages
for exactly this reason.

## Spending the budget on purpose

Four repositories, one request each, in a plain loop. All four are already in
`../data/cache/`, so the loop costs nothing whether or not you have a token, and the middle
column proves it.

Two of the four are OSS4SG projects from the paper's dataset [17], one is conventional OSS,
and `chaynHQ/little-window` is in neither file. Notebook 08 explains why.

Expect four rows, every one of them reading `cache`, and star counts running from 39 up to
26,712.

#%% code
slugs = ["philc/vimium", "oppia/oppia", "OpenRefine/OpenRefine", "chaynHQ/little-window"]

for slug in slugs:
    data, where = get(f"/repos/{slug}", token=token)
    print(f"{slug:<26} {where:<8} {data['stargazers_count']:>6} stars  {data['language']}")

#%% md
Four `cache` rows and no network traffic at all. That is the design of this series. The
expensive part happened once, the result sits on disk, and every rerun after that is free.
The cost of that bargain is staleness, which is the same gap you measured against the CSV a
few cells ago, and `get(..., refresh=True)` is how you pay to close it.

Now check what the loop actually cost, by reading the budget again and comparing.

#%% code
if core is None:
    print("no live reading to compare against")
else:
    after = rate_limit(token=token)
    print("remaining before the loop:", core["remaining"])
    print("remaining after the loop: ", after["remaining"])

#%% md
The two numbers come out equal, or within one or two of each other if something else on
your machine is also talking to GitHub. Four repositories read, nothing spent.

## Making a token

Sixty requests an hour is enough for this notebook and nowhere near enough for notebook 05.
The click path, current as of GitHub's documentation today [18]:

verify your email address first if you have not already, because that is step one of
GitHub's own list and nothing further works without it. Then your profile picture in the
top right corner of any GitHub page, then **Settings**, then **Developer settings** in the
left sidebar, then **Personal access tokens**, then **Fine-grained tokens**, then
**Generate new token**. Give it a name, pick an expiry from the list GitHub offers you, and
choose yourself under **Resource owner**.

The next field is required, and it is where people stall. Under **Repository access**,
choose **Public Repositories (read-only)**. **All repositories** with nothing granted
underneath it does the same job. GitHub's instruction is to take the smallest access that
meets your need [18], and for this series the smallest is the public one.

Then stop. Do not touch the **Permissions** section at all. GitHub's own wording: "Tokens
always include read-only access to all public repositories on GitHub" [18]. Every
repository this series reads is public, so a token with zero permissions granted does
everything you need, and a token with zero permissions granted can read nothing that was
not already public.

Fine-grained tokens have been generally available since 18 March 2025 [19]. If you land on
a page calling them a beta, that page predates the announcement.

Copy the token once, because GitHub will not show it to you again. Then, in a terminal at
the root of this repository, `cp .env.example .env`, open `.env` in an editor, and replace
the placeholder after `GITHUB_TOKEN=` with what you copied. Restart the kernel, run this
notebook again, and the second cell prints the other line.

The cell below reports whether a token was found without printing any part of it.

#%% code
print("token found:", get_token() is not None)

#%% md
### If you see this

```
{"message": "Bad credentials", "documentation_url": "https://docs.github.com/rest", "status": "401"}
```

the token reached GitHub and GitHub rejected it. Three causes, commonest first. The token
was copied with a trailing space or a line break attached. The token has expired, which is
what an expiry date is for. Or `.env` was edited after the kernel started, in which case
the kernel still holds the old value and Kernel > Restart Kernel is the fix.

A related failure looks different and confuses people more: an `Authorization` header
holding the literal string `Bearer None`, which happens when the file was never read at
all. `get_token()` returns `None` rather than a broken string, and `headers()` omits the
`Authorization` header entirely when the token is `None`, so this repository turns that
particular bug into an anonymous request instead of a 401. You lose the 5,000 and keep the
60.

### If you see this

```
403 Forbidden
Request forbidden by administrative rules. Please make sure your request has a User-Agent
header (https://docs.github.com/en/rest/overview/resources-in-the-rest-api#user-agent-required).
```

GitHub requires a `User-Agent` header on every request and rejects the ones arriving
without a valid one [5]. Look at the body: plain text, not JSON, so `.json()` on this
response raises `JSONDecodeError` and hides the real message from you, while `.text` shows
it. The link in that message is an old docs URL that still redirects rather than 404s, so a
stale-looking link in an error message is not necessarily a broken one.

`headers()` in this repository always sets a `User-Agent`, so the notebooks never hit this.
Neither does a bare `requests.get(url)` with no `headers=` argument, because `requests`
supplies `python-requests/2.32.3` of its own accord and GitHub accepts it. The calls at risk
are the ones that strip the header deliberately, which `curl -H "User-Agent:"` does.

## What you can do now

You can send a `GET` request and read its status code, its headers and its body as three
separate things. You can tell a 404 that returned quietly from a 404 that raised, and you
know which of the two `requests` does by default. You can read your remaining budget out of
any response without spending a request to find it, and turn the reset field into a moment
rather than a duration.

Notebook 03 takes the commit object apart field by field, and with it the awkward part of
this API: pagination. GitHub hands back 30 items per page by default, `len()` on that list
says 30, and nothing anywhere on the response says the word "truncated". Every commit count
in the paper depends on getting that right.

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
