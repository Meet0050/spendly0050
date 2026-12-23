# Repository Guidelines

## Project Structure

Spendly is a small Flask expense-tracking application.

- `app.py` defines the Flask application and HTTP routes.
- `templates/` contains Jinja HTML templates, including shared `base.html`, the landing page, authentication pages, and legal pages.
- `static/css/` contains global styles in `style.css` and landing-page-specific styles in `landing.css`.
- `static/js/` contains browser-side JavaScript.
- `database/` contains database initialization and data-access code.
- `requirements.txt` lists runtime and test dependencies.

Keep page-specific markup and styles scoped to the relevant template and stylesheet. Avoid changing shared files for a page-only change unless necessary.

## Development Commands

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the development server:

```bash
python3 app.py
```

The application runs on `http://127.0.0.1:5001`. Run the test suite with:

```bash
pytest
```

## Coding Style

Use four spaces for Python indentation and follow standard Flask/Jinja conventions. Use `snake_case` for Python functions and variables, descriptive route names, and lowercase kebab-style CSS class names where practical. Preserve the existing design tokens and component styles in `static/css/style.css`. Use semantic HTML and accessible labels, buttons, and links.

## Testing Guidelines

Tests use `pytest` and `pytest-flask`. Add tests for new routes and user-visible behavior when practical. Name test files `test_*.py` and test functions `test_<behavior>`. At minimum, verify changed routes return successful responses and render the expected content.

## Commits and Pull Requests

Use concise, imperative commit messages with a lowercase scope when useful, such as `landing: redesign hero section`. Pull requests should explain the change, identify affected routes or files, include screenshots for visual updates, and state the validation commands run. Keep unrelated changes out of the same pull request.

## Configuration and Security

Do not commit secrets, local databases, virtual-environment files, or credentials. Validate user input on the server, protect account-related routes appropriately, and replace placeholder contact or legal-policy details before production deployment.
