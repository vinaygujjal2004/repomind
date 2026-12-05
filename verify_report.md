# Verification Report

Repository: https://github.com/pallets/flask (131 indexed files)

## Item 1
Keywords: `def pop`, `ctx.pop(`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/ctx.py` | OK | 2 | `def pop`: 2 |
| Listed | `src/flask/app.py` | OK | 1 | `ctx.pop(`: 1 |
| Possible addition | `src/flask/sansio/app.py` | UNLISTED | 1 | `ctx.pop(`: 1 |
| Possible addition | `src/flask/sansio/scaffold.py` | UNLISTED | 1 | `ctx.pop(`: 1 |

## Item 2
Keywords: `handle_user_exception`, `_find_error_handler`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/app.py` | OK | 6 | `handle_user_exception`: 3, `_find_error_handler`: 3 |
| Listed | `src/flask/sansio/app.py` | OK | 1 | `_find_error_handler`: 1 |

## Item 3
Keywords: `def add_url_rule`, `def route`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/sansio/app.py` | OK | 1 | `def add_url_rule`: 1 |
| Listed | `src/flask/sansio/scaffold.py` | OK | 2 | `def add_url_rule`: 1, `def route`: 1 |
| Possible addition | `src/flask/sansio/blueprints.py` | UNLISTED | 2 | `def add_url_rule`: 2 |
| Possible addition | `src/flask/cli.py` | UNLISTED | 1 | `def route`: 1 |

## Item 4
Keywords: `def save_session`, `set_cookie`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/sessions.py` | OK | 5 | `def save_session`: 2, `set_cookie`: 3 |

## Item 5
Keywords: `from_pyfile`, `from_envvar`, `from_prefixed_env`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/config.py` | OK | 8 | `from_pyfile`: 5, `from_envvar`: 2, `from_prefixed_env`: 1 |
| Possible addition | `examples/celery/src/task_app/__init__.py` | UNLISTED | 1 | `from_prefixed_env`: 1 |
| Possible addition | `examples/tutorial/flaskr/__init__.py` | UNLISTED | 1 | `from_pyfile`: 1 |

## Item 6
Keywords: `def render_template`, `update_template_context`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/templating.py` | OK | 4 | `def render_template`: 2, `update_template_context`: 2 |
| Possible addition | `src/flask/app.py` | UNLISTED | 2 | `update_template_context`: 2 |

## Item 7
Keywords: `def register`, `register_blueprint`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/blueprints.py` | MISSING | 0 | - |
| Listed | `src/flask/sansio/blueprints.py` | OK | 9 | `def register`: 5, `register_blueprint`: 4 |
| Possible addition | `examples/tutorial/flaskr/__init__.py` | UNLISTED | 2 | `register_blueprint`: 2 |
| Possible addition | `src/flask/sansio/app.py` | UNLISTED | 2 | `def register`: 1, `register_blueprint`: 1 |
| Possible addition | `examples/celery/src/task_app/__init__.py` | UNLISTED | 1 | `register_blueprint`: 1 |
| Possible addition | `examples/tutorial/flaskr/auth.py` | UNLISTED | 1 | `def register`: 1 |
| Possible addition | `src/flask/json/tag.py` | UNLISTED | 1 | `def register`: 1 |

## Item 8
Keywords: `def make_response`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/app.py` | OK | 1 | `def make_response`: 1 |
| Possible addition | `src/flask/helpers.py` | UNLISTED | 1 | `def make_response`: 1 |

## Item 9
Keywords: `locate_app`, `find_best_app`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/cli.py` | OK | 7 | `locate_app`: 5, `find_best_app`: 2 |

## Item 10
Keywords: `class FlaskClient`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/testing.py` | OK | 1 | `class FlaskClient`: 1 |

## Item 11
Keywords: `def dumps`, `def response`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/json/__init__.py` | OK | 1 | `def dumps`: 1 |
| Listed | `src/flask/json/provider.py` | OK | 4 | `def dumps`: 2, `def response`: 2 |
| Possible addition | `src/flask/json/tag.py` | UNLISTED | 1 | `def dumps`: 1 |

## Item 12
Keywords: `def url_for`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/helpers.py` | OK | 1 | `def url_for`: 1 |
| Listed | `src/flask/app.py` | OK | 1 | `def url_for`: 1 |

## Item 13
Keywords: `def send_from_directory`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/helpers.py` | OK | 1 | `def send_from_directory`: 1 |

## Item 14
Keywords: `def flash`, `get_flashed_messages`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/helpers.py` | OK | 3 | `def flash`: 1, `get_flashed_messages`: 2 |
| Possible addition | `src/flask/app.py` | UNLISTED | 3 | `get_flashed_messages`: 3 |
| Possible addition | `src/flask/__init__.py` | UNLISTED | 2 | `get_flashed_messages`: 2 |
| Possible addition | `examples/tutorial/flaskr/templates/base.html` | UNLISTED | 1 | `get_flashed_messages`: 1 |

## Item 15
Keywords: `def as_view`

| Category | File | Status | Matches | Breakdown |
| --- | --- | --- | ---: | --- |
| Listed | `src/flask/views.py` | OK | 1 | `def as_view`: 1 |
