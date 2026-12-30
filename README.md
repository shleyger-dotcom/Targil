# Smart Automation: business page prototype

A one-page Hebrew (RTL) site for an AI and automation consultant. Plain HTML, CSS and JavaScript in one file, no build step and no API keys.

## Areas

1. Header: business name, value proposition, button that scrolls to the form.
2. Live data: USD to ILS rate and the service prices in shekels, with loading and error states.
3. Three service cards with prices in USD.
4. Request form. Requests are stored in `localStorage` and listed under the form.

Requests stay in the visitor's own browser. Nothing is sent to the business: that would need a backend and a database.

## Run

Open `index.html` in Chrome.

## Test

```
node --test
uv run --no-project --with playwright python tests/browser_check.py
```

The second command needs Playwright's Chromium: `uv run --no-project --with playwright playwright install chromium`.

## Data source

[Rates By Exchange Rate API](https://www.exchangerate-api.com). The free endpoint updates once a day and requires this link on the page.
