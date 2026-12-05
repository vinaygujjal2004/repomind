# Verification Report: requests

Repository: https://github.com/psf/requests (66 indexed files)

## Q1: What happens when a server sends back a redirect, and how does it stop if the redirects never end?
Keywords: `resolve_redirects`, `TooManyRedirects`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/sessions.py` | OK | 7 | `resolve_redirects`: 4, `TooManyRedirects`: 3 |
| Possible addition | `src/requests/__init__.py` | UNLISTED | 2 | `TooManyRedirects`: 2 |
| Possible addition | `HISTORY.md` | UNLISTED | 1 | `resolve_redirects`: 1 |
| Possible addition | `src/requests/exceptions.py` | UNLISTED | 1 | `TooManyRedirects`: 1 |
| Possible addition | `src/requests/models.py` | UNLISTED | 1 | `resolve_redirects`: 1 |

## Q2: When I call session.send(), how does the request actually get handed to the code that talks to the network?
Keywords: `def send`, `get_adapter`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/sessions.py` | OK | 4 | `def send`: 2, `get_adapter`: 2 |
| Listed | `src/requests/adapters.py` | OK | 2 | `def send`: 2 |

## Q3: How do cookies from a server's response get stored so they're sent back on my next request?
Keywords: `extract_cookies_to_jar`, `RequestsCookieJar`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/cookies.py` | OK | 10 | `extract_cookies_to_jar`: 1, `RequestsCookieJar`: 9 |
| Listed | `src/requests/sessions.py` | OK | 12 | `extract_cookies_to_jar`: 5, `RequestsCookieJar`: 7 |
| Possible addition | `src/requests/models.py` | UNLISTED | 7 | `RequestsCookieJar`: 7 |
| Possible addition | `HISTORY.md` | UNLISTED | 4 | `RequestsCookieJar`: 4 |
| Possible addition | `src/requests/_types.py` | UNLISTED | 3 | `RequestsCookieJar`: 3 |
| Possible addition | `src/requests/adapters.py` | UNLISTED | 2 | `extract_cookies_to_jar`: 2 |
| Possible addition | `src/requests/auth.py` | UNLISTED | 2 | `extract_cookies_to_jar`: 2 |

## Q4: How does the library build the Authorization header when I pass a username and password?
Keywords: `_basic_auth_str`, `HTTPBasicAuth`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/auth.py` | OK | 5 | `_basic_auth_str`: 3, `HTTPBasicAuth`: 2 |
| Possible addition | `src/requests/adapters.py` | UNLISTED | 2 | `_basic_auth_str`: 2 |
| Possible addition | `src/requests/models.py` | UNLISTED | 2 | `HTTPBasicAuth`: 2 |
| Possible addition | `src/requests/sessions.py` | UNLISTED | 2 | `_basic_auth_str`: 2 |

## Q5: How does digest authentication respond after the server rejects the first request with a 401?
Keywords: `handle_401`, `build_digest_header`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/auth.py` | OK | 5 | `handle_401`: 2, `build_digest_header`: 3 |

## Q6: Where do the connect and read timeouts I give get applied to the actual connection?
Keywords: `ConnectTimeout`, `ReadTimeout`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/adapters.py` | OK | 8 | `ConnectTimeout`: 4, `ReadTimeout`: 4 |
| Possible addition | `src/requests/__init__.py` | UNLISTED | 4 | `ConnectTimeout`: 2, `ReadTimeout`: 2 |
| Possible addition | `src/requests/exceptions.py` | UNLISTED | 4 | `ConnectTimeout`: 2, `ReadTimeout`: 2 |
| Possible addition | `src/requests/models.py` | UNLISTED | 2 | `ReadTimeout`: 2 |
| Possible addition | `HISTORY.md` | UNLISTED | 1 | `ConnectTimeout`: 1 |

## Q7: How is the number of retries for failed connections set up?
Keywords: `max_retries`, `Retry`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/adapters.py` | OK | 20 | `max_retries`: 10, `Retry`: 10 |
| Possible addition | `HISTORY.md` | UNLISTED | 1 | `Retry`: 1 |
| Possible addition | `src/requests/exceptions.py` | UNLISTED | 1 | `Retry`: 1 |

## Q8: How does it decide which proxy to use for a URL, and when does it skip the proxy completely?
Keywords: `select_proxy`, `should_bypass_proxies`, `get_environ_proxies`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/utils.py` | OK | 6 | `select_proxy`: 1, `should_bypass_proxies`: 3, `get_environ_proxies`: 2 |
| Listed | `src/requests/sessions.py` | OK | 3 | `should_bypass_proxies`: 1, `get_environ_proxies`: 2 |
| Possible addition | `src/requests/adapters.py` | UNLISTED | 4 | `select_proxy`: 4 |
| Possible addition | `HISTORY.md` | UNLISTED | 2 | `should_bypass_proxies`: 1, `get_environ_proxies`: 1 |

## Q9: Where are the library's own error types defined, and which one do the others inherit from?
Keywords: `class RequestException`, `class HTTPError`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/exceptions.py` | OK | 2 | `class RequestException`: 1, `class HTTPError`: 1 |

## Q10: How does a response turn its body into a Python object when the server sent JSON?
Keywords: `def json`, `guess_json_utf`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/models.py` | OK | 3 | `def json`: 1, `guess_json_utf`: 2 |
| Listed | `src/requests/utils.py` | OK | 2 | `guess_json_utf`: 2 |

## Q11: What makes a 404 or 500 response raise an error instead of being returned quietly?
Keywords: `raise_for_status`, `HTTPError`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/models.py` | OK | 6 | `raise_for_status`: 2, `HTTPError`: 4 |
| Possible addition | `HISTORY.md` | UNLISTED | 7 | `raise_for_status`: 2, `HTTPError`: 5 |
| Possible addition | `src/requests/exceptions.py` | UNLISTED | 4 | `HTTPError`: 4 |
| Possible addition | `src/requests/adapters.py` | UNLISTED | 3 | `HTTPError`: 3 |
| Possible addition | `src/requests/__init__.py` | UNLISTED | 2 | `HTTPError`: 2 |

## Q12: If the server doesn't say what text encoding it uses, how does the library guess it?
Keywords: `apparent_encoding`, `get_encoding_from_headers`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/models.py` | OK | 2 | `apparent_encoding`: 2 |
| Listed | `src/requests/utils.py` | OK | 2 | `get_encoding_from_headers`: 2 |
| Possible addition | `src/requests/adapters.py` | UNLISTED | 2 | `get_encoding_from_headers`: 2 |
| Possible addition | `HISTORY.md` | UNLISTED | 1 | `apparent_encoding`: 1 |

## Q13: How do files I want to upload get packed into the body of the request?
Keywords: `_encode_files`, `multipart`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/models.py` | OK | 7 | `_encode_files`: 2, `multipart`: 5 |
| Possible addition | `HISTORY.md` | UNLISTED | 3 | `multipart`: 3 |
| Possible addition | `src/requests/api.py` | UNLISTED | 1 | `multipart`: 1 |
| Possible addition | `src/requests/auth.py` | UNLISTED | 1 | `multipart`: 1 |
| Possible addition | `src/requests/sessions.py` | UNLISTED | 1 | `multipart`: 1 |

## Q14: How is a URL tidied up and my query parameters added to it before the request goes out?
Keywords: `prepare_url`, `_encode_params`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/models.py` | OK | 9 | `prepare_url`: 2, `_encode_params`: 7 |

## Q15: How can I read a header without worrying whether it was written as Content-Type or content-type?
Keywords: `CaseInsensitiveDict`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/requests/structures.py` | OK | 6 | `CaseInsensitiveDict`: 6 |
| Possible addition | `src/requests/models.py` | UNLISTED | 5 | `CaseInsensitiveDict`: 5 |
| Possible addition | `src/requests/utils.py` | UNLISTED | 5 | `CaseInsensitiveDict`: 5 |
| Possible addition | `HISTORY.md` | UNLISTED | 3 | `CaseInsensitiveDict`: 3 |
| Possible addition | `src/requests/sessions.py` | UNLISTED | 3 | `CaseInsensitiveDict`: 3 |
| Possible addition | `src/requests/_types.py` | UNLISTED | 2 | `CaseInsensitiveDict`: 2 |
