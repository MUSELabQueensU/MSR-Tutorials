# Research pack: `02-your-first-api-call.ipynb`

**Audience:** undergrad who has never made an HTTP request. This is their first API notebook — first exposure to `requests`, JSON, headers, status codes, auth tokens, and rate limits.

**Verification date:** 2026-07-27. Every URL below was fetched live (via WebFetch, raw `curl`, or both) on this date. Live behavior (rate-limit numbers, the User-Agent 403) was additionally confirmed by making real requests against `api.github.com` from this machine, shown inline where used.

**Method:** research was split across parallel agents by topic (HTTP fundamentals + `requests`; GitHub API basics + auth; rate limits; beginner failure modes; tutorial critique), each instructed to fetch pages directly and quote verbatim rather than paraphrase from memory. I then spot-checked the highest-stakes numbers myself directly: live `GET /rate_limit`, the API-versions page, and a live request with the `User-Agent` header stripped. Anywhere a claim is marked **[derived]** or **[synthesis, not a direct quote]**, that's flagged explicitly rather than presented as sourced.

---

## 1. HTTP fundamentals (MDN)

### 1.1 What an HTTP request is

MDN reorganized its HTTP docs; the old `/Web/HTTP/Overview` and `/Web/HTTP/Status/<code>` paths now live under `/Guides/` and `/Reference/Status/` respectively. Both old and new paths resolve (redirect), but cite the new canonical URLs going forward.

**Source: Overview of HTTP** — https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview (fetched, confirmed live)

> "An HTTP [method](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods), usually a verb like `GET`, `POST`, or a noun like `OPTIONS` or `HEAD` that defines the operation the client wants to perform."

> "The path of the resource to fetch; the URL of the resource stripped from elements that are obvious from the context, for example without the protocol (`http://`), the domain (here, `developer.mozilla.org`), or the TCP port (here, `80`)."

> "Optional [headers](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers) that convey additional information for the servers."

> "A body, for some methods like `POST`, similar to those in responses, which contain the resource sent."

**Source: HTTP messages** — https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages (fetched, confirmed live)

> "The HTTP method (also known as an *HTTP verb*) is one of a set of defined words that describes the meaning of the request and the desired outcome. For example, `GET` indicates that the client would like to receive a resource in return, and `POST` means that the client is sending data to a server."

> "Headers are metadata sent with a request after the start line and before the body." ... "In HTTP/1.x, each header is a **case-insensitive** string followed by a colon (`:`) and a value whose format depends on the header."

> "The request body is the part of a request that carries information to the server. Only `PATCH`, `POST`, and `PUT` requests have a body."

**Source: MDN Glossary — HTTP header** — https://developer.mozilla.org/en-US/docs/Glossary/HTTP_header (fetched, confirmed live)

> "An HTTP header is a field of an HTTP request or response that passes additional context and metadata about the request or response. ... Headers are case-insensitive, begin at the start of a line and are immediately followed by a `':'` and a header-dependent value."

**Source: MDN Glossary — Request header** — https://developer.mozilla.org/en-US/docs/Glossary/Request_header (fetched, confirmed live)

> "A request header is an HTTP header that can be used in an HTTP request to provide information about the request context, so that the server can tailor the response. For example, the `Accept-*` headers indicate the allowed and preferred formats of the response. Other headers can be used to supply authentication credentials (e.g., `Authorization`), to control caching, or to get information about the user agent or referrer, etc."

### 1.2 Status codes this series will hit

All nine pages fetched directly and confirmed to load with the exact content (URL pattern: `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/<code>`). Confirmed a second time today via plain `curl` — all return HTTP 200.

| Code | URL | MDN's official one-line meaning |
|---|---|---|
| 200 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/200 | "The HTTP `200 OK` successful response status code indicates that a request has succeeded." |
| 301 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/301 | "The HTTP `301 Moved Permanently` redirection response status code indicates that the requested resource has been permanently moved to the URL in the `Location` header." |
| 304 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/304 | "The HTTP `304 Not Modified` redirection response status code indicates that there is no need to retransmit the requested resources." |
| 401 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/401 | "The HTTP `401 Unauthorized` client error response status code indicates that a request was not successful because it lacks valid authentication credentials for the requested resource." |
| 403 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/403 | "The HTTP `403 Forbidden` client error response status code indicates that the server understood the request but refused to process it." |
| 404 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/404 | "The HTTP `404 Not Found` client error response status code indicates that the server cannot find the requested resource." |
| 422 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/422 | "The HTTP `422 Unprocessable Content` client error response status code indicates that the server understood the content type of the request content, and the syntax of the request content was correct, but it was unable to process the contained instructions." (Note: MDN's current name is "Unprocessable **Content**", not the older "Unprocessable Entity" — this reflects RFC 9110's renaming.) |
| 429 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429 | "The HTTP `429 Too Many Requests` client error response status code indicates the client has sent too many requests in a given amount of time." |
| 500 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/500 | "The HTTP `500 Internal Server Error` server error response status code indicates that the server encountered an unexpected condition that prevented it from fulfilling the request." |

**403 vs 429, precisely (MDN's own wording):**

> 403: "the server understood the request but refused to process it." Additional MDN text: "This status is similar to `401`, except that for `403 Forbidden` responses, authenticating or re-authenticating makes no difference." "The request failure is tied to application logic, such as insufficient permissions to a resource or action." "Clients that receive a `403` response should expect that repeating the request without modification will fail with the same error."

> 429: "the client has sent too many requests in a given amount of time." Additional MDN text: "This mechanism of asking the client to slow down the rate of requests is commonly called 'rate limiting'." "A `Retry-After` header may be included [in] this response to indicate how long a client should wait before making the request again." "Implementations of rate limiting vary; restrictions may be server-wide or per resource. Typically, rate-limiting restrictions are based on a client's IP but can be specific to users or authorized applications if requests are authenticated or contain a cookie."

**Why this matters for GitHub specifically:** MDN's 403 is generic ("permission/logic problem, retrying won't help") and its 429 is specifically the rate-limiting code. GitHub's own docs (§4 below) confirm GitHub does NOT map cleanly onto that distinction — GitHub returns **either** 403 or 429 for **both** primary rate-limit exhaustion and secondary/abuse-limit violations. The disambiguating signal is not the status code but the response headers/body (`x-ratelimit-remaining == 0` for primary; an error message naming a secondary limit, sometimes with `retry-after`, for secondary). This is the single most important nuance for the notebook to get right — see §4.7.

### 1.3 What JSON is

**MDN Glossary: JSON** — https://developer.mozilla.org/en-US/docs/Glossary/JSON (fetched, confirmed live)

> "*JavaScript Object Notation* (**JSON**) is a data-interchange format. Although not a strict subset, JSON closely resembles a subset of JavaScript syntax. Though many programming languages support JSON, it is especially useful for JavaScript-based apps, including websites and browser extensions."

> "JSON can represent numbers, booleans, strings, `null`, arrays (ordered sequences of values), and objects (string-value mappings) made up of these values (or of other arrays and objects). JSON does not natively represent more complex data types like functions, regular expressions, dates, and so on."

**MDN "Working with JSON" guide** — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/JSON (fetched, confirmed live)

> "JavaScript Object Notation (JSON) is a standard text-based format for representing structured data based on JavaScript object syntax. It is commonly used for transmitting data in web applications (e.g., sending some data from the server to the client, so it can be displayed on a web page, or vice versa)."

**json.org** — https://www.json.org/json-en.html (fetched, confirmed live)

> "**JSON** (JavaScript Object Notation) is a lightweight data-interchange format. It is easy for humans to read and write. It is easy for machines to parse and generate."

Also states JSON "is based on a subset of the JavaScript Programming Language Standard ECMA-262 3rd Edition - December 1999," is "completely language independent," and is built from two structures: objects (name/value pairs) and arrays (ordered value collections).

**What `.json()` returns (requests' own docs, full sourcing in §5):**

> "Decodes the JSON response body (if any) as a Python object. This may return a dictionary, list, etc. depending on what is in the response."

If the body isn't valid JSON, it raises `requests.exceptions.JSONDecodeError` — see §5 and §6.2.

---

## 2. GitHub REST API basics

Primary source: **"Getting started with the REST API"** — https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api (fetched, confirmed live, confirmed again today via plain `curl` → HTTP 200).

### 2.1 Base URL

> "The full path is a URL that includes the base URL for the GitHub REST API (`https://api.github.com`) and the path of the endpoint, like this: `https://api.github.com/PATH`."

Base URL: **`https://api.github.com`**

### 2.2 Headers

**`Accept`**

> "Most GitHub REST API endpoints specify that you should pass an `Accept` header with a value of `application/vnd.github+json`."
> "The media types supported by the GitHub REST API are `application/vnd.github+json` and `application/json`."

**`X-GitHub-Api-Version`**

> "Pass the API version in a `X-GitHub-Api-Version` header."

**`User-Agent`** — GitHub's exact wording:

> "All API requests must include a valid `User-Agent` header... However, GitHub recommends using your GitHub username, or the name of your application, for the `User-Agent` header value. This allows GitHub to contact you if there [are problems]."
>
> Example: `User-Agent: Awesome-Octocat-App`
>
> **"Requests with no `User-Agent` header will be rejected. If you provide an invalid `User-Agent` header, you will receive a `403 Forbidden` response."**

Tools like `curl`, GitHub CLI, and Octokit.js already send a valid default `User-Agent` — the rejection risk applies specifically to hand-rolled HTTP calls (like raw `requests.get()`), which is exactly what this notebook teaches.

**Live verification, done directly on this machine today (not from docs — an actual request):**

```
$ curl -s -o /dev/null -w "HTTP status: %{http_code}\n" -H "User-Agent:" https://api.github.com/octocat
HTTP status: 403

$ curl -s -H "User-Agent:" https://api.github.com/octocat
Request forbidden by administrative rules. Please make sure your request has a
User-Agent header (https://docs.github.com/en/rest/overview/resources-in-the-rest-api#user-agent-required).
Check https://developer.github.com for other possible causes.
```

This confirms empirically: **omitting `User-Agent` entirely also produces `403 Forbidden`** (the docs' "no header" and "invalid header" cases both land on 403 in practice), with a plain-text (not JSON) response body. Note the error body itself points to `docs.github.com/en/rest/overview/resources-in-the-rest-api#user-agent-required` — this old pre-reorg URL still **redirects successfully** (confirmed 200 via `curl -L` today) to the current consolidated page rather than hard-404ing, even though the raw markdown source for that old path no longer exists in GitHub's docs source repo. Good teaching moment: a stale-looking link in an error message isn't necessarily broken.

### 2.3 Current API version

**Current latest version: `2026-03-10`.** Confirmed via direct fetch of https://docs.github.com/en/rest/about-the-rest-api/api-versions (200 OK, confirmed again today via `curl`).

| API version | End of support date |
|---|---|
| `2026-03-10` | Not yet scheduled |
| `2022-11-28` | March 10, 2028 |

> "the API version `2026-03-10` was released on Tue, 10 Mar 2026."

> "Requests without the `X-GitHub-Api-Version` header will default to use the `2022-11-28` version."

> "If you specify an API version that is no longer supported, you will receive a `410 Gone` response."

**Note for notebook authors — this changed recently:** most existing tutorials and training data say `2022-11-28` is "the" current version. That's now one version behind. `2022-11-28` is still fully supported until March 2028 and remains the *default*, so it's fine to keep using it in the notebook (GitHub's own "Getting started" and "Quickstart" pages still show `2022-11-28` in their curl examples), but the notebook should tell students that `2026-03-10` is the current latest, since a student checking the docs themselves will see that and could be confused otherwise.

### 2.4 "Getting started with the REST API" page

**Current URL:** https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api (200 OK, did not redirect or 404).

Companion page, **"Quickstart for GitHub REST API"**: https://docs.github.com/en/rest/quickstart (200 OK).

**What it recommends for a first call:** both pages use the **`GET /octocat`** endpoint ("Get Octocat") as the worked first example — not `/zen`, not `/rate_limit` — shown across GitHub CLI, curl, and JavaScript/Octokit.

> "This example makes a request to the "Get Octocat" endpoint, which uses the method GET and the path `/octocat`."

curl example from the docs:
```
curl --request GET \
--url "https://api.github.com/octocat" \
--header "Accept: application/vnd.github+json" \
--header "X-GitHub-Api-Version: 2022-11-28"
```

GitHub CLI (`gh`) is shown first, curl second, JavaScript/Octokit third. **Important gap for this notebook:** neither page shows a Python example anywhere — a student following GitHub's own docs has to translate curl's `--header` flags into `requests`' `headers=` dict with no bridge provided. The notebook needs to build that bridge itself.

---

## 3. Authentication and tokens

Primary source: **"Managing your personal access tokens"** — https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens (fetched, confirmed live, re-confirmed today via `curl` → 200). The classic-vs-fine-grained creation walkthroughs are **anchors on this one page**, not separate URLs.

### 3.1 Classic vs. fine-grained PATs

> "GitHub currently supports two types of personal access tokens: fine-grained personal access tokens and personal access tokens (classic). GitHub recommends that you use fine-grained personal access tokens instead of personal access tokens (classic) whenever possible."

**Fine-grained, GitHub's stated advantages:**

> "Fine-grained personal access tokens have several security advantages over personal access tokens (classic)... If you can use a fine-grained personal access token for your scenario, you'll benefit from these improvements:
> - Each token is limited to access resources owned by a single user or organization.
> - Each token can be further limited to only access specific repositories for that user or organization.
> - Each token is granted specific, fine-grained permissions, which offer more control than the scopes granted to personal access tokens (classic).
> - Organization owners can require approval for any fine-grained personal access tokens that can access resources in the organization."

**Classic, GitHub's own warning callout:**

> "Your personal access token (classic) can access every repository that you can access. GitHub recommends that you use fine-grained personal access tokens instead, which you can restrict to specific repositories."

### 3.2 Fine-grained PAT status — introduced in beta, now GA (changed recently)

- **Introduced:** October 18, 2022, as **Public Beta**. Source: https://github.blog/changelog/2022-10-18-introducing-fine-grained-personal-access-tokens/ (200 OK)
  > "Today we're enabling fine-grained personal access tokens (PATs) in Public Beta for all user accounts on GitHub.com."

- **Current status: Generally Available (GA), since March 18, 2025.** Source: https://github.blog/changelog/2025-03-18-fine-grained-pats-are-now-generally-available/ (200 OK, re-confirmed today)
  > "Fine-grained Personal Access Tokens (PATs) have been used by millions of users to make tens of billions of API calls over the last two years in public preview... Our goal at GitHub is to ensure that everyone can secure their workflows as best they can, which is why we're graduating fine-grained PATs to a generally available (GA) state."
  >
  > "This update brings two major changes to PATs at GitHub. Most notably, **fine-grained PATs are now enabled by default for all organizations on GitHub**, unless that organization or enterprise explicitly disabled them during the preview. The PAT approval flow is also enabled by default..."
  >
  > "We're also updating the release state for both fine-grained PATs and PAT expiration policies. These features are now fully supported by GitHub and adhere to the same breaking change policies as the rest of the product."

The current "Managing your personal access tokens" page contains **zero** occurrences of "beta" or "public preview" — confirms the beta framing has been fully retired. **Flag for notebook authors:** if you've seen older material calling fine-grained tokens "beta," that's stale — they are GA as of today.

### 3.3 Exact click-path — create a fine-grained token, read-only, public repos

Source: same page, § "Creating a fine-grained personal access token" — https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token (200 OK)

Verbatim numbered steps as currently written:

1. Verify your email address, if it hasn't been verified yet.
2. In the upper-right corner of any page on GitHub, click your profile picture, then click **Settings**.
3. In the left sidebar, click **Developer settings**.
4. In the left sidebar, under **Personal access tokens**, click **Fine-grained tokens**.
5. Click **Generate new token**.
6. Under Token name, enter a name for the token.
7. Under Expiration, select an expiration for the token. Infinite lifetimes are allowed but may be blocked by a maximum lifetime policy set by your organization or enterprise owner.
8. Optionally, under Description, add a note to describe the purpose of the token.
9. Under Resource owner, select a resource owner. The token will only be able to access resources owned by the selected resource owner.
10. Optionally, if the resource owner is an organization that requires approval for fine-grained personal access tokens, [...] enter a justification for the request.
11. Under Repository access, select which repositories you want the token to access. You should choose the minimal repository access that meets your needs. **Tokens always include read-only access to all public repositories on GitHub.**
12. If you selected **Only select repositories** in the previous step, under the **Selected repositories** dropdown, select the repositories that you want the token to access.
13. Under Permissions, select which permissions to grant the token.

Docs callout: > "There is a limit of 50 fine-grained personal access tokens you can create."

**There is no separate "read-only public" preset button.** Per step 11, read access to public repos is automatic — see §3.4.

### 3.4 What scopes a read-only public-repo token needs: **none**

Stated explicitly, in three independent places:

- Fine-grained creation steps (same page): > "**Tokens always include read-only access to all public repositories on GitHub.**"
- Classic creation steps (same page): > "**A token with no assigned scopes can only access public information.**"
- Secret scanning partner program page — https://docs.github.com/en/code-security/tutorials/secret-scanning-partner-program (200 OK): > "To avoid hitting rate limits, you can use a personal access token (classic) (no scopes required) or a fine-grained personal access token (only the automatic public repositories read access required)... **The personal access token does not need any scopes/permissions.**"

**Bottom line for the notebook:** creating a fine-grained token for this course means walking the 13 steps above, picking a name, an expiration, "Public Repositories (read-only)" (or "All repositories" with default no permissions selected) under Repository access — and then **not** touching the Permissions section at all, since public read access doesn't require any permission to be explicitly granted.

### 3.5 Token expiration options

Confirmed exact docs wording:

- Fine-grained: > "Under Expiration, select an expiration for the token. Infinite lifetimes are allowed but may be blocked by a maximum lifetime policy set by your organization or enterprise owner."
- Classic: > "To give your token an expiration, select Expiration, then choose a default option or click **Custom** to enter a date."

**Gap, honestly flagged:** the docs prose does not spell out the literal preset button labels (the "7 days / 30 days / 60 days / 90 days"-style list beginners see). Those live only in the authenticated, logged-in GitHub Settings UI (`github.com/settings/personal-access-tokens/new`), which cannot be fetched without a session. **Do not state a specific preset list in the notebook without checking the live UI directly at token-creation time** — screenshot it instead of asserting exact values here.

What *is* documented, from § "Pre-filling fine-grained personal access token details using URL parameters" (same page):

> `expires_in` — Example Value: `30` or `none` — Valid Values: "Integer between 1 and 366, or `none`" — **"Days until expiration or `none` for non-expiring. If not provided, the default is 30 days, or less if the target has a token lifetime policy set."**

So: fine-grained PATs support up to 366 days or no expiration (subject to any org/enterprise policy blocking infinite lifetimes); default is 30 days.

### 3.6 Keeping tokens out of source control

**Gap, honestly flagged:** no `docs.github.com` page was found phrased as an explicit "never commit your token" imperative sentence. The closest current, authoritative statement is in the secret-scanning docs, which frame it as a detection-and-remediation problem rather than a prescriptive warning:

Source: "About secret scanning" — https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning (200 OK)

> "When credentials like API keys and passwords are committed to repositories as hardcoded secrets, they become targets for unauthorized access. Secret scanning automatically detects credential leaks so you can secure them before they're exploited."

For the notebook, the practical GitHub-sourced framing to use is: (a) a classic token with no scopes "can only access public information" but a broader classic token "can access every repository you can access" (§3.1) — so a leaked token's blast radius depends on scope — combined with (b) the secret-scanning behavior in §3.7.

### 3.7 Secret scanning — what happens if a token is committed to a public repo

Source: "Remediating a leaked secret in your repository" — https://docs.github.com/en/code-security/tutorials/remediate-leaked-secrets/remediating-a-leaked-secret (200 OK — current URL; the older path under `/code-security/secret-scanning/secret-scanning-partner-program/` 404s, the correct current path is `/en/code-security/tutorials/secret-scanning-partner-program`).

> "**GitHub automatically revokes GitHub personal access tokens (PATs) leaked in public repositories.**"
>
> "For leaked GitHub PATs in private repositories, you can report the leak to GitHub directly from within the secret scanning alert by clicking **Report leak**."

Third-party secrets, via "About secret scanning" § "Partner integration":

> "GitHub partners with a large variety of service providers to validate detected secrets. When a partner secret is detected, we notify the provider so they can take action, such as revoking the credential."

Availability: > "**Public repositories:** Secret scanning runs automatically for free."

Which token types are covered: the "Supported secret scanning patterns" page (https://docs.github.com/en/code-security/secret-scanning/introduction/supported-secret-scanning-patterns, 200 OK) explicitly lists **"GitHub Personal Access Token"** and **"GitHub Refresh Token"** under provider "GitHub," both flagged as public-detectable with push protection and validity checking — confirming PATs specifically (not just generic-looking strings) are a named, supported pattern.

**Bottom line for the notebook:** if a student's PAT ends up in a public GitHub repo (e.g., committed in a notebook cell output), GitHub's secret scanning will very likely detect it and auto-revoke it automatically — which is a good safety net to mention, but the notebook should still teach `.env` + `.gitignore` as the primary defense, since (a) revocation happens after exposure, not before, and (b) it doesn't apply to private repos or to tokens visible only in local files, chat logs, screen recordings, etc.

---

## 4. Rate limits

Primary source: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api (fetched via rendered page and raw source markdown; re-confirmed today via `curl` → 200). The old `/rest/overview/rate-limits-for-the-rest-api` path is a `redirect_from` in the page's own frontmatter — it forwards here; don't cite it as a separate page.

### 4.1 Unauthenticated limit

**60 requests per hour, per IP address.**

> "The primary rate limit for unauthenticated requests is 60 requests per hour."

**Live-confirmed today** by calling the real endpoint from this machine with no token:

```
$ curl -s https://api.github.com/rate_limit
{
  "resources": {
    "core": { "limit": 60, "remaining": 22, "reset": 1785153180, "used": 38 },
    "search": { "limit": 10, "remaining": 10, "reset": 1785150200, "used": 0 },
    "graphql": { "limit": 0, "remaining": 0, "reset": 1785153740, "used": 0 },
    ...
  },
  "rate": { "limit": 60, "remaining": 22, "reset": 1785153180, "used": 38 }
}
```

`core.limit: 60` matches the docs exactly. (This machine's shared/sandboxed IP had already used 38 of its 60 — a live, honest illustration of why unauthenticated limits are shared per-IP and get exhausted fast, which is itself a good teaching example: multiple people or processes behind the same IP draw from the same 60/hour bucket.)

### 4.2 Authenticated limit

> "All of these requests count towards your personal rate limit of 5,000 requests per hour."

This covers personal access tokens (both classic and fine-grained — the docs make no distinction in the rate-limit number between the two PAT types), GitHub-App-on-behalf-of-user, and OAuth-App-on-behalf-of-user requests, combined into one shared 5,000/hr budget per authenticated user.

Higher/other tiers (for completeness, not central to this notebook, but useful for instructor context):

- GitHub Enterprise Cloud org-owned App/OAuth App: 15,000/hr.
- GitHub App installation token: minimum 5,000/hr, scales up with repos/users, "**The rate limit cannot increase beyond 12,500 requests per hour**" (non-Enterprise); 15,000/hr on Enterprise Cloud.
- `GITHUB_TOKEN` in GitHub Actions: 1,000 requests/hour/repository (15,000/hr/repo on Enterprise Cloud).
- Git LFS (separate bucket): 300 requests/minute unauthenticated, 3,000/minute authenticated.

All quotes: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

### 4.3 The `/rate_limit` endpoint

**Response shape:** a `resources` object with sub-objects (each carrying `limit` / `used` / `remaining` / `reset`) for `core`, `search`, `graphql`, `code_search`, `source_import`, `integration_manifest`, `actions_runner_registration`, `scim`, `dependency_snapshots`, and others, per the API reference: https://docs.github.com/en/rest/rate-limit/rate-limit (200 OK).

There is also a **deprecated top-level `rate` object** (still present in live responses, per the live check above): > "The rate object is closing down. If you're writing new API client code or updating existing code, you should use the core object instead." So: teach students to read `resources.core`, not the top-level `rate` (even though `rate` still appears today).

**Does calling `/rate_limit` cost quota? No — this is the critical detail:**

> "Calling this endpoint does not count against your primary rate limit, but it can count against your secondary rate limit."
— https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api (raw source, most precise statement — explicitly carves out secondary limits)

A second, less precise phrasing on the API reference page itself: > "Accessing this endpoint does not count against your REST API rate limit." — https://docs.github.com/en/rest/rate-limit/rate-limit

The guide also adds a best-practice tip: > "When possible, you should use the rate limit response headers instead of calling the API to check your rate limit."

**Note:** the example JSON shown on the reference page uses a stale placeholder (`"reset": 1372700873` decodes to July 1, 2013; `"limit": 60` looks unauthenticated) — treat it as illustrating the *shape* only, not realistic current numbers. Use the notebook's own live call (like the one above) for real numbers instead.

### 4.4 Rate limit response headers

Exact table, quoted verbatim from raw source (https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api):

| Header | GitHub's description |
|---|---|
| `x-ratelimit-limit` | "The maximum number of requests that you can make per hour" |
| `x-ratelimit-remaining` | "The number of requests remaining in the current rate limit window" |
| `x-ratelimit-used` | "The number of requests you have made in the current rate limit window" |
| `x-ratelimit-reset` | "The time at which the current rate limit window resets, in UTC epoch seconds" |
| `x-ratelimit-resource` | "The rate limit resource that the request counted against." |

**Format of `x-ratelimit-reset`:** confirmed Unix/UTC epoch seconds, stated twice, including on the troubleshooting page: > "The `x-ratelimit-reset` header is in UTC epoch seconds." Worth teaching `datetime.fromtimestamp(int(reset), tz=timezone.utc)` explicitly, since a beginner defaulting to local time will misread it.

### 4.5 Secondary rate limits

**Terminology note:** current docs use "**secondary rate limit**" exclusively — "abuse rate limit" does not appear anywhere in the current live docs (confirmed by direct text search of raw source). Older material/search results using "abuse rate limit" are describing the same mechanism under stale terminology.

Full verbatim rules, from https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api:

> "In addition to primary rate limits, GitHub enforces secondary rate limits in order to prevent abuse and keep the API available for all users."

> "You may encounter a secondary rate limit if you:
> - *Make too many concurrent requests.* No more than 100 concurrent requests are allowed. This limit is shared across the REST API and GraphQL API.
> - *Make too many requests to a single endpoint per minute.* No more than 900 points per minute are allowed for REST API endpoints, and no more than 2,000 points per minute are allowed for the GraphQL API endpoint.
> - *Make too many requests per minute.* No more than 90 seconds of CPU time per 60 seconds of real time is allowed...
> - *Make too many requests that consume excessive compute resources in a short period of time.*
> - *Create too much content on GitHub in a short amount of time.* In general, no more than 80 content-generating requests per minute and no more than 500 content-generating requests per hour are allowed...
> - *Make too many OAuth access token requests in a short period of time.* No more than 2,000 OAuth access token requests per hour are allowed for GitHub Apps and OAuth Apps."

> "These secondary rate limits are subject to change without notice. You may also encounter a secondary rate limit for undisclosed reasons."

Point-cost table: GraphQL without mutations = 1 point; GraphQL with mutations = 5; most REST `GET`/`HEAD`/`OPTIONS` = 1; most REST `POST`/`PATCH`/`PUT`/`DELETE` = 5. > "Some REST API endpoints have a different point cost that is not shared publicly."

**Primary vs. secondary, conceptually:** primary = hourly quota tied to identity/token (§4.1–4.2, checkable via headers or `/rate_limit`). Secondary = abuse/burst protection (concurrency, per-minute rate, CPU time, content-creation rate) — and critically: > "**There is not a way to check the status of your secondary rate limit.**" You can only find out by hitting it.

**`retry-after` header:**

> "If you receive a rate limit error, you should stop making requests temporarily according to these guidelines:
> - If the `retry-after` response header is present, you should not retry your request until after that many seconds has elapsed.
> - If the `x-ratelimit-remaining` header is `0`, you should not make another request until after the time specified by the `x-ratelimit-reset` header.
> - Otherwise, wait for at least one minute before retrying. If your request continues to fail due to a secondary rate limit, wait for an exponentially increasing amount of time between retries...
> Continuing to make requests while you are rate limited may result in the banning of your integration."

### 4.6 Best practices for using the REST API

Source: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api (raw source fetched, verbatim, re-confirmed live)

- **Avoid polling:** > "You should subscribe to webhook events instead of polling the API for data. This will help your integration stay within the API rate limit."
- **Make authenticated requests:** > "Authenticated requests have a higher primary rate limit than unauthenticated requests."
- **Avoid concurrent requests:** > "To avoid exceeding secondary rate limits, you should make requests serially instead of concurrently. To achieve this, you can implement a queue system for requests."
- **Pause between mutative requests:** > "If you are making a large number of `POST`, `PATCH`, `PUT`, or `DELETE` requests, wait at least one second between each request." (Less relevant here — this notebook is read-only/GET.)
- **Handle rate limit errors appropriately:** the `retry-after`/`x-ratelimit-remaining`/backoff guidance in §4.5.
- **Follow redirects:** > "You should assume that any request may result in a redirection... A `301` status code indicates permanent redirection... A `302` or `307` status code indicates temporary redirection."
- **Do not manually parse URLs:** > "you should not try to manually construct pagination queries. Instead, you should use the link headers to determine what pages of results you can request."
- **Use conditional requests if appropriate:** > "Most endpoints return an `etag` header... If the response has not changed, you will receive a `304 Not Modified` response. **Making a conditional request does not count against your primary rate limit if a `304` response is returned and the request was made while correctly authorized with an `Authorization` header.**" This directly connects the 304 status code to a real rate-limit-saving technique — good material for this notebook's status-code section.
- **Do not ignore errors:** > "You should not ignore repeated `4xx` and `5xx` error codes... Intentionally ignoring repeated validation errors may result in the suspension of your app for abuse."

### 4.7 What 403/429 look like when rate limited

**No canonical example JSON body currently exists on the live docs.** Checked three candidate pages by raw source (rate-limits page, troubleshooting page, `/rate_limit` reference page) — none contain an example `{"message": "API rate limit exceeded...", ...}` code block. The old page that historically held this (`/rest/overview/resources-in-the-rest-api`) is gone from the docs source. If you recall that exact message from an earlier version of the docs, it is **not currently published** — don't cite a docs URL for it; instead have students `print(response.json())` themselves and observe the real body live.

What the docs **do** state precisely, from the troubleshooting page:

> "If you exceed your primary rate limit, you will receive a `403 Forbidden` or `429 Too Many Requests` response, and the `x-ratelimit-remaining` header will be `0`. If you exceed a secondary rate limit, you will receive a `403 Forbidden` or `429 Too Many Requests` response and an error message that indicates that you exceeded a secondary rate limit."
— https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api

**Key teaching point:** GitHub's docs do **not** map primary→403 and secondary→429 deterministically — either status can appear for either case. The disambiguator is `x-ratelimit-remaining == 0` (primary) vs. an error message naming a secondary limit, possibly with `retry-after` present (secondary). Teach students to inspect headers/body, never infer from status code alone.

**Missing/invalid `User-Agent` is a related but distinct 403 case** — confirmed live in §2.2 above: an empty `User-Agent` produces `403 Forbidden` with a **plain-text** (not JSON) body: `"Request forbidden by administrative rules. Please make sure your request has a User-Agent header..."`. This is a good "gotcha" for the notebook: not every 403 from GitHub is rate-limit-related, and this particular 403 body isn't even JSON, so `.json()` on it would raise `JSONDecodeError` — a nice bridge into §6.2.

---

## 5. The `requests` library (requests.readthedocs.io)

Current documented version: **v2.34.2**, "Requests officially supports Python 3.10+." — https://requests.readthedocs.io/en/latest/ (fetched, confirmed live, re-confirmed today via `curl` → 200).

### `requests.get()`
https://requests.readthedocs.io/en/latest/api/ (fetched, confirmed live)

> "Sends a GET request." Parameters: "**url** – URL for the new Request object." / "**params** – (optional) Dictionary, list of tuples or bytes to send in the query string for the Request." Returns a `requests.Response`.

Quickstart usage:
```python
import requests
r = requests.get('https://api.github.com/events')
```

### `headers=`
https://requests.readthedocs.io/en/latest/user/quickstart/#custom-headers

> "If you'd like to add HTTP headers to a request, simply pass in a `dict` to the `headers` parameter." Example: `headers = {'user-agent': 'my-app/0.0.1'}` then `r = requests.get(url, headers=headers)`. "Note: All header values must be a `string`, bytestring, or unicode."

### `params=`
https://requests.readthedocs.io/en/latest/user/quickstart/#passing-parameters-in-urls

> "You often want to send some sort of data in the URL's query string. If you were constructing the URL by hand, this data would be given as key/value pairs in the URL after a question mark, e.g. `httpbin.org/get?key=val`. Requests allows you to provide these arguments as a dictionary of strings, using the `params` keyword argument."

Example: `payload = {'key1': 'value1', 'key2': 'value2'}`, `r = requests.get('https://httpbin.org/get', params=payload)`. The page notes you can inspect the correctly-encoded result via `r.url`.

### `.status_code`
https://requests.readthedocs.io/en/latest/user/quickstart/#response-status-codes ; https://requests.readthedocs.io/en/latest/api/

> "**status_code**: int" — "Integer Code of responded HTTP Status, e.g. 404 or 200."

### `.json()`
https://requests.readthedocs.io/en/latest/api/ ; https://requests.readthedocs.io/en/latest/user/quickstart/#json-response-content

> "Decodes the JSON response body (if any) as a Python object. This may return a dictionary, list, etc. depending on what is in the response." Raises: "**requests.exceptions.JSONDecodeError** – If the response body does not contain valid json."

> "In case the JSON decoding fails, `r.json()` raises an exception. For example, if the response gets a 204 (No Content), or if the response contains invalid JSON, attempting `r.json()` raises `requests.exceptions.JSONDecodeError`."

> "It should be noted that the success of the call to `r.json()` does **not** indicate the success of the response. Some servers may return a JSON object in a failed response (e.g. error details with HTTP 500). Such JSON will be decoded and returned. To check that a request is successful, use `r.raise_for_status()` or check `r.status_code` is what you expect." — This is the single clearest official statement of the "200 doesn't mean what you think" misconception (§6.3) and the "always check status" misconception (§6.8).

**`JSONDecodeError` was introduced in requests 2.27.0** (released 2022-01-03) — changelog, https://requests.readthedocs.io/en/latest/community/updates/#release-history:

> "Added a requests.exceptions.JSONDecodeError to unify JSON exceptions between Python 2 and 3. This gets raised in the response.json() method, and is backwards compatible as it inherits from previously thrown exceptions."

Before 2.27.0 (per the referenced PR, https://github.com/psf/requests/pull/5856): `simplejson.JSONDecodeError` if `simplejson` was installed; `json.JSONDecodeError` on Python 3 without `simplejson`; `ValueError` on Python 2. A student on an old pinned `requests` version could see a different exception name than `requests.exceptions.JSONDecodeError`.

### `.headers`
https://requests.readthedocs.io/en/latest/user/quickstart/#response-headers ; https://requests.readthedocs.io/en/latest/api/

> "The dictionary is special, though: it's made just for HTTP headers. According to RFC 7230, HTTP Header names are case-insensitive." "**headers**: CaseInsensitiveDict[str]"

### `.raise_for_status()`
https://requests.readthedocs.io/en/latest/api/

> "raise_for_status() → None" — "Raises HTTPError, if one occurred."

Example traceback from the docs:
```
>>> bad_r = requests.get('https://httpbin.org/status/404')
>>> bad_r.raise_for_status()
Traceback (most recent call last):
  ...
requests.exceptions.HTTPError: 404 Client Error
```

### Why `params=` beats manual string concatenation

The clearest direct quote is on the requests landing page (https://requests.readthedocs.io/en/latest/):

> "Requests allows you to send HTTP/1.1 requests extremely easily. There's no need to manually add query strings to your URLs, or to form-encode your POST data."

**[Synthesis, not a direct quote]** requests' docs don't spell out the URL-encoding mechanics explicitly beyond noting the result is "correctly encoded." The underlying technical reason: manually concatenating query parameters onto a URL string requires the developer to correctly percent-encode reserved/special characters (spaces, `&`, `=`, `?`, `#`, non-ASCII text) per URL syntax, or the resulting URL is malformed or silently misparsed by the server; `params=` handles this encoding automatically and correctly.

---

## 6. Beginner misconceptions and failure modes

Nine items, each checked against a primary or real-world source; two sub-points are flagged as reasoned synthesis rather than direct citation.

### 6.1 Pasting the token directly into a notebook cell

`token = "ghp_abc123..."` instead of `token = os.getenv("GITHUB_TOKEN")`. **Why it's the single most common way tokens leak:** `.ipynb` files are plaintext JSON containing both source *and* saved cell outputs — the token sits in the file in the clear even if it's only ever printed once by accident. `git commit` snapshots that JSON byte-for-byte, and deleting the line in a later commit does not remove it from git history (the blob stays reachable via `git log -p` on older commits unless history is rewritten).

- GitHub: > "These hardcoded secrets become part of your Git history and remain accessible even after being removed from the latest commit." — https://docs.github.com/en/code-security/concepts/secret-security/secret-leakage-risks
- GitHub secret scanning: > "scans your entire Git history on all branches of your repository for hardcoded credentials" and generates an alert; for recognized partner tokens, also notifies the issuer for auto-revocation. — https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning
- Real-world evidence this is a *notebook-specific* pattern: a writeup describing a scan of 5,000 random public Jupyter notebooks on GitHub that found real leaked API keys/tokens inside them. — https://hackernoon.com/i-scanned-5000-random-jupyter-notebooks-from-github-heres-the-graveyard-of-secrets-i-found

### 6.2 `requests.exceptions.JSONDecodeError` on a non-JSON response

E.g. hitting `github.com` instead of `api.github.com`, hitting a rate-limit/WAF HTML page, or a `204 No Content` response.

> "In case the JSON decoding fails, `r.json()` raises an exception... attempting `r.json()` raises `requests.exceptions.JSONDecodeError`." — https://requests.readthedocs.io/en/latest/user/quickstart/

The concrete symptom text `Expecting value: line 1 column 1 (char 0)` (classic signature of parsing an empty/HTML body as JSON) is documented in a real `psf/requests` issue: https://github.com/psf/requests/issues/4908. `JSONDecodeError` itself dates to requests 2.27.0 (§5) — a student on an older `requests` may instead see `json.decoder.JSONDecodeError` or a bare `ValueError`.

### 6.3 Assuming 200 means "I got the data I wanted"

Two traps: (a) 200 with an empty list `[]` mistaken for "broken," when it's a valid response to a query that matched nothing; (b) 200 with only page 1 of results mistaken for "the complete list."

From GitHub's own pagination docs (https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api):

> "`GET /repos/octocat/Spoon-Knife/issues` will only return 30 issues from the octocat/Spoon-Knife repository" — 30 is the default page size for most list endpoints; up to 100 via `per_page`; further pages via the `Link` header, where "the URL for the next page is followed by `rel="next"`."

A student who does `commits = requests.get(url).json()` then `len(commits)` will silently cap at 30 on any repo with more activity than that — no error at all.

### 6.4 Confusing "rate limited" with "GitHub is down"

Consumer-web intuition ("the page didn't load, the site must be down") instead of checking status code/headers.

> "If you exceed your primary rate limit, you will receive a `403` or `429` response, and the `x-ratelimit-remaining` header will be `0`." — https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

Contrast: a genuine outage shows 5xx or connection-level failures (`requests.exceptions.ConnectionError`, timeouts), independently checkable at https://www.githubstatus.com/. Teaching rule: **403/429 + `x-ratelimit-remaining: 0` = you, not them; 5xx or connection error = check githubstatus.com.**

### 6.5 `KeyError` from an unexpected JSON shape

E.g. `commit['author']['login']` assuming every commit has a matched GitHub account.

Per GitHub's own schema for commits (https://docs.github.com/en/rest/commits/commits): top-level `author` (GitHub user object) is "required, one of: **Simple User**, **Empty Object**" — when GitHub can't match the git commit's email to an account, `author` comes back as `{}`. The nested `commit.author` (git-level name/email/date) is "any of: **null**, Git User" — can be `None` outright.

Real reported instances: GitHub Community Discussion #57497 ("API /commits author and commiter objects is empty in case of user.email is empty," https://github.com/orgs/community/discussions/57497) and octokit.net issue #1433 (https://github.com/octokit/octokit.net/issues/1433).

Literal failure: `commit['author']['login']` on an empty-object author → `KeyError: 'login'`. The nested case is a *different* exception: `commit['commit']['author']['name']` when that's `None` → `TypeError: 'NoneType' object is not subscriptable` — worth teaching both.

### 6.6 Confusing HTTP Basic Auth with Bearer/token auth

`requests.get(url, auth=(username, token))` instead of the `Authorization` header.

**[Partly reasoned synthesis]** requests' own docs teach `auth=(...)` as the first, simplest auth pattern: > "HTTP Basic Auth is so common that Requests provides a handy shorthand for using it: `requests.get(url, auth=('user', 'pass'))`." — https://requests.readthedocs.io/en/latest/user/authentication/ (example uses `httpbin.org`, not GitHub). A beginner who just learned this reaches for it against GitHub too.

Why it's wrong for GitHub specifically: GitHub stopped accepting account passwords for API Basic Auth on November 13, 2020 (https://github.blog/news-insights/company-news/token-authentication-requirements-for-api-and-git-operations/). Current GitHub docs put the token in a header instead: > "In most cases, you can use `Authorization: Bearer` or `Authorization: token` to pass a token" — https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api. Net effect: `auth=(username, token)` may silently "work" at the *unauthenticated* rate limit (because public GET requests succeed either way) or fail with 401, and the beginner can't easily tell which is happening.

### 6.7 `.env` silently not loaded — `Authorization: Bearer None` → 401

`load_dotenv()` never called (or called too late, or looking in the wrong directory), so `os.getenv("GITHUB_TOKEN")` returns `None`, producing the literal header value `"Bearer None"`.

**[Partly reasoned synthesis]** `python-dotenv` mechanics: `load_dotenv()` looks in the current working directory by default, must be called before `os.getenv()` reads the value, and by default won't override an already-set environment variable (general/practical sources: https://pypi.org/project/python-dotenv/, https://env.dev/guides/dotenv-not-loading — not one canonical spec). The "Jupyter kernel started before a shell env var was exported" variant of this is my own reasoning from how kernels run as long-lived subprocesses, not something I found stated verbatim in a doc.

Literal downstream failure: GitHub responds 401 with body `{"message":"Bad credentials","documentation_url":"https://docs.github.com/rest"}` — this exact string is a real, commonly reported error, e.g. https://github.com/zed-industries/zed/issues/47138.

### 6.8 Never calling `.raise_for_status()` / never checking `.status_code`

Code goes straight to `response.json()` with no status check, so a failed request doesn't fail loudly at the point of the bug — it fails later with a confusing, unrelated-looking exception, or "succeeds" with garbage/error data parsed as if valid.

> "It should be noted that the success of the call to `r.json()` does **not** indicate the success of the response. Some servers may return a JSON object in a failed response (e.g. error details with HTTP 500)... To check that a request is successful, use `r.raise_for_status()` or check `r.status_code` is what you expect." — https://requests.readthedocs.io/en/latest/user/quickstart/

### 6.9 A typo'd URL returns a valid, parseable 404 JSON body — mistaken for real data

A typo in owner/repo, or a malformed path (missing `/repos/` segment, wrong case, extra slash) doesn't crash — GitHub returns HTTP 404 with a well-formed JSON body that `.json()` decodes without error. Without checking `.status_code`, the resulting dict can be mistaken for legitimate data.

Literal 404 body (current shape confirmed in §6.7's 401 example above, same `{"message": ..., "documentation_url": ...}` pattern): `{"message":"Not Found","documentation_url":"..."}`. Pairs directly with the `full_name` (`owner/repo`) URL-formatting mistake: building a URL as `.../repos/{repo}` instead of `.../repos/{owner}/{repo}` produces exactly this kind of silent, well-formed 404.

---

## 7. Existing tutorials — critical review

Ground truth used to fact-check each tutorial: unauthenticated = 60/hr, authenticated = 5,000/hr, over-limit = 403 or 429 with `x-ratelimit-remaining: 0` (per §4, live-confirmed).

### 7.1 GitHub Docs — "Getting started with the REST API"
https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api

**Publisher:** GitHub itself — maximum authority, actively maintained (cites both `2022-11-28` and `2026-03-10`).

**Does well:** Decomposes an HTTP request into method / path / headers / media type / auth / parameters *before* any code, then shows a real response header block. Installs "a request is a verb + a path + headers" in the right order for a true beginner.

**Does badly:** (a) **No Python anywhere on the page** — only GitHub CLI, curl, and Octokit.js (same on the sibling Quickstart page). A student has to translate curl's `--header` flags into a `requests` `headers=` dict unaided. (b) **The only rate-limit number shown is wrong for a typical student**: the example header block shows `X-Ratelimit-Limit: 15000`, which is an Enterprise Cloud figure — a personal token gets 5,000/hr, unauthenticated gets 60/hr. If assigned, the notebook must supply the real 60/5,000 numbers itself.

**Currency:** Current — correct `Authorization: Bearer`, `X-GitHub-Api-Version`, `Accept: application/vnd.github+json`.

### 7.2 Real Python — "Python's Requests Library (Guide)"
https://realpython.com/python-requests/

**Publisher:** Real Python — the most widely cited `requests` tutorial; `datePublished`/`dateModified` metadata both show 2025-07-23 (a genuine rewrite, not just a re-stamped date).

**Does well:** Shows the response body three ways in sequence — `response.content` (bytes) → `response.text` (string) → `response.json()` (dict) — against `api.github.com`, which concretely kills the "`.json()` is magic" misconception. Also shows the *wrong* `auth=("", token)` approach, prints the resulting Basic-Auth header, and explicitly says this "isn't the right way to authenticate with a Bearer token" before showing the correct one — a genuinely good pedagogical move (show wrong, then dismantle it).

**Does badly:** (a) **Zero mentions of rate limiting** — "rate limit" and "x-ratelimit" appear 0 times in the full text; `429` appears once, buried in a `Retry(status_forcelist=[...])` code block with no explanation. A student who loops over repos after this tutorial hits a 403 with no framework to understand it — the single biggest gap relative to this notebook's goals. (b) **Token as a bare string literal**, and the very next cell teaches printing `response.request.headers["Authorization"]`, whose shown output is `'Bearer ghp_b...Tx'` — in a *notebook*, that leaks the token into both source and saved output, which is exactly the failure mode in §6.1. Do not copy that print statement. (c) Teaches Bearer auth via subclassing `AuthBase` with `__call__` in a separate importable module — needlessly heavy for someone who's never made an HTTP request; the one-line `headers={"Authorization": f"Bearer {token}"}` never appears in the article.

**Currency:** Current, freshest of the three reviewed; minor gap — never mentions `X-GitHub-Api-Version` or the `Accept: application/vnd.github+json` media type.

**URL note:** `realpython.com` returns `403` to automated `curl`/scraper requests regardless of user-agent string (reverified directly today) — this is the site's own bot-blocking, not a dead page. It loads normally in an actual browser; content above was obtained via a text-extraction proxy, not by treating the 403 as evidence the tutorial is gone.

### 7.3 Requests official docs — "Quickstart"
https://requests.readthedocs.io/en/latest/user/quickstart/

**Publisher:** the `requests` maintainers (PSF) — canonical for correct library usage.

**Does well:** The only one of the three that explicitly warns against the "200 means success" misconception: > "the success of the call to `r.json()` does not indicate the success of the response... To check that a request is successful, use `r.raise_for_status()` or check `r.status_code`." Demonstrates `raise_for_status()` on a real 404 with a real traceback.

**Does badly:** (a) **No authentication section in the Quickstart at all** — auth lives on a separate page, so this page alone can't carry the token half of the lesson, and its very first example (`requests.get('https://api.github.com/events')`) is an unauthenticated GitHub call with no mention that this shares a 60/hr budget. (b) Visibly stale surrounding details: still references "the GitHub API v3" (GitHub retired v3 naming for date-based versioning years ago); a shown response header `'server': 'nginx/1.0.4'` (2011-era); a query-string example whose printed key order doesn't match modern (3.7+) dict ordering. Most concretely: **the majority of its worked examples hit `httpbin.org`, which returned 503 four times in a row when checked today** — assigning this page as runnable homework will fail for reasons unrelated to the student's code.

**Currency:** the documented API surface (`raise_for_status`, `.json()`, status codes, `.headers`) is correct and current; the surrounding prose/examples are not well maintained. Good to cite for those specific mechanics; bad to assign as hands-on exercises or for auth.

**URL note:** reverified today — `https://httpbin.org/get` no longer even returns the 503 the tutorial-review agent saw earlier; it now times out completely from this machine. This makes the "don't assign Quickstart's httpbin examples as runnable homework" point stronger, not weaker.

### 7.4 Checked and rejected (not recommended)

- **DigitalOcean, "How To Get Started With the Requests Library in Python"** (https://www.digitalocean.com/community/tutorials/how-to-get-started-with-the-requests-library-in-python) — last updated August 2021; its own text admits the Yandex.Translate keys it depends on are no longer issued, so half the tutorial can't run. Hardcodes `API_KEY = 'your yandex api key'` with no security warning; never mentions rate limits.
- **freeCodeCamp, "Python Requests"** (https://www.freecodecamp.org/news/how-to-interact-with-web-services-using-python/) — Dec 2021, technically sound but out of scope: uses a credential-free demo API, so covers no authentication, no rate limits, no GitHub, and never mentions `raise_for_status()`.

**Gap none of the reviewed tutorials fill:** none of them state 60 vs 5,000, show reading `x-ratelimit-remaining` from a live response, or explain that GitHub answers rate-limit violations with *either* 403 or 429. That section has to be written from scratch for this notebook — it's also the section that most justifies the notebook's existence over reusing an existing tutorial.

---

## Facts this notebook may assert

Numbered, each traceable to a source above.

1. An HTTP request has a method, a URL, headers, and (for some methods) a body. — MDN, §1.1
2. HTTP headers are case-insensitive name:value pairs conveying metadata. — MDN, §1.1
3. Only `PATCH`, `POST`, and `PUT` requests carry a body per MDN's HTTP messages guide (GitHub's read-only `GET` calls in this notebook will not). — MDN, §1.1
4. 200 = request succeeded; 301 = resource permanently moved (see `Location` header); 304 = no need to retransmit (used for conditional requests); 401 = missing/invalid auth credentials; 403 = server understood but refused, and re-authenticating won't help; 404 = resource not found; 422 = request understood syntactically but couldn't be processed; 429 = too many requests in a time window ("rate limiting"); 500 = unexpected server-side failure. — MDN, §1.2
5. GitHub returns *either* 403 or 429 for both primary rate-limit exhaustion and secondary/abuse-limit violations — the status code alone does not tell you which; check `x-ratelimit-remaining` and the error message. — GitHub docs, §4.7
6. JSON is a lightweight, language-independent, text-based data format built from objects and arrays; it does not natively represent dates, functions, or regexes. — MDN + json.org, §1.3
7. `requests.get(url, headers=..., params=...)` sends a GET request; `params=` is the correct way to add query parameters (it handles URL encoding automatically), not string concatenation. — requests docs, §5
8. `.status_code` gives the integer HTTP status; `.headers` gives a case-insensitive dict of response headers; `.json()` parses the body as a Python object (dict/list/etc.) and raises `requests.exceptions.JSONDecodeError` if the body isn't valid JSON. — requests docs, §5
9. A successful `.json()` call does *not* mean the request succeeded — some error responses are themselves valid JSON. Always check `.status_code` or call `.raise_for_status()`. — requests docs, §5, §6.8
10. `requests.exceptions.JSONDecodeError` was introduced in requests 2.27.0 (Jan 2022); older versions raised `json.JSONDecodeError`, `simplejson.JSONDecodeError`, or `ValueError` instead. — requests changelog, §5, §6.2
11. GitHub's REST API base URL is `https://api.github.com`. — GitHub docs, §2.1
12. Recommended headers: `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: <version>`, and a descriptive `User-Agent`. — GitHub docs, §2.2
13. Requests with no `User-Agent` header, or an invalid one, get a `403 Forbidden` — confirmed both in GitHub's docs and by a live test from this machine, which returned a plain-text (non-JSON) 403 body. — GitHub docs + live test, §2.2, §4.7
14. `2022-11-28` remains supported (until March 2028) and is the default API version if `X-GitHub-Api-Version` is omitted; `2026-03-10` is the current latest version GitHub recommends pinning if you want the newest behavior. — GitHub docs, §2.3
15. GitHub's own "Getting started" material uses `GET /octocat` as its worked first-call example. — GitHub docs, §2.4
16. GitHub currently offers two personal access token types — classic and fine-grained — and recommends fine-grained whenever possible. — GitHub docs, §3.1
17. Fine-grained personal access tokens are Generally Available (GA) as of March 18, 2025, having launched as Public Beta on October 18, 2022. They are not currently in beta. — GitHub blog, §3.2
18. A fine-grained token automatically gets read-only access to all public repositories with zero permissions/scopes selected; a classic token with no scopes selected can likewise only access public information. Neither requires an explicit "read public repos" scope. — GitHub docs, §3.4
19. The fine-grained token creation path (as of today) is: profile picture → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token → fill in name/expiration/description/resource owner → Repository access → (optionally) Permissions. — GitHub docs, §3.3
20. Fine-grained tokens support expirations up to 366 days or no expiration (subject to any org/enterprise policy); the documented default is 30 days if unspecified. Exact preset button labels in the live UI were not verified from docs text and should be confirmed by screenshot at authoring time, not asserted from this document. — GitHub docs, §3.5
21. GitHub's secret scanning automatically detects PATs committed to public repositories and automatically revokes them. — GitHub docs, §3.7
22. Unauthenticated REST API requests are limited to 60 per hour per IP address; authenticated requests (via a personal access token) are limited to 5,000 per hour per user — confirmed both from docs and a live unauthenticated call from this machine, which returned `limit: 60`. — GitHub docs + live test, §4.1, §4.2
23. `GET /rate_limit` does not count against your primary rate limit (though it can count against secondary limits); it's still better practice to read the rate-limit response headers than to call it repeatedly. — GitHub docs, §4.3
24. The rate-limit response headers are `x-ratelimit-limit`, `x-ratelimit-remaining`, `x-ratelimit-used`, `x-ratelimit-reset` (Unix/UTC epoch seconds), and `x-ratelimit-resource`. — GitHub docs, §4.4
25. GitHub enforces secondary rate limits (concurrency, per-minute request/points caps, content-creation caps) separately from the primary hourly limit, and there is no way to check secondary-limit status in advance — you only find out by hitting it. — GitHub docs, §4.5
26. If a `retry-after` header is present on a rate-limited response, wait that many seconds before retrying; otherwise, if `x-ratelimit-remaining` is 0, wait until the `x-ratelimit-reset` time; otherwise wait at least a minute with exponential backoff. — GitHub docs, §4.5
27. GitHub's official best practices include: authenticate requests, avoid polling in favor of webhooks, avoid concurrent requests, use `Link` headers for pagination rather than constructing page URLs manually, and use conditional requests (ETags) — a `304 Not Modified` from a conditional, authenticated request doesn't count against the primary limit. — GitHub docs, §4.6
28. Most GitHub list endpoints default to 30 items per page (up to 100 via `per_page`); a beginner iterating a `.json()` list without checking pagination will silently only see page 1. — GitHub docs, §6.3
29. GitHub commit API responses may have a `null` `commit.author`/`commit.committer` or an empty-object top-level `author`/`committer` when no GitHub account is matched to the git email — indexing these without a check raises `KeyError` or `TypeError`. — GitHub docs + real issue reports, §6.5
30. GitHub retired password-based Basic Auth for the API on November 13, 2020; tokens go in an `Authorization: Bearer <token>` (or `token <token>`) header, not `requests`' `auth=(user, pass)` tuple shorthand. — GitHub blog + docs, §6.6

---

## Summary of things that changed recently (flag explicitly in the notebook if referencing older material)

- Fine-grained personal access tokens: **beta → GA**, March 18, 2025. §3.2
- Current API version: **2022-11-28 → 2026-03-10** (2022-11-28 still supported/default until March 2028). §2.3
- Terminology: **"abuse rate limit" → "secondary rate limit"** (old term does not appear anywhere in current docs). §4.5
- GitHub docs URL structure: the old single `/rest/overview/resources-in-the-rest-api` and `/rest/overview/rate-limits-for-the-rest-api` pages are gone from the docs source; content is now split across `/rest/using-the-rest-api/getting-started-with-the-rest-api`, `/rest/using-the-rest-api/rate-limits-for-the-rest-api`, `/rest/using-the-rest-api/troubleshooting-the-rest-api`, and `/rest/using-the-rest-api/best-practices-for-using-the-rest-api`. Old links still redirect (200), so they're not hard-broken, just not canonical. §2.4, §4
- MDN HTTP docs URL structure: `/Web/HTTP/Overview` → `/Web/HTTP/Guides/Overview`; `/Web/HTTP/Status/<code>` → `/Web/HTTP/Reference/Status/<code>`. Old links redirect. §1.1, §1.2
- `requests.exceptions.JSONDecodeError` is a relatively recent addition (2.27.0, Jan 2022) — code targeting older `requests` pins may see a different exception class. §5, §6.2
