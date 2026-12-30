"""End-to-end check of index.html in headless Chromium. Pass a URL to check a deployed site."""
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else (Path(__file__).parent.parent / "index.html").as_uri()
API = "https://open.er-api.com/**"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    console_errors = []
    page.on("console", lambda m: m.type == "error" and console_errors.append(m.text))
    page.on("pageerror", lambda e: console_errors.append(str(e)))
    page.on("dialog", lambda d: d.accept())

    # Live request against the real API
    with page.expect_response(API) as info:
        page.goto(URL)
    assert info.value.status == 200
    ils = info.value.json()["rates"]["ILS"]
    expect(page.locator("#rate-value")).to_have_text(f"₪{ils:.2f}")
    expect(page.locator("#ils-prices li")).to_have_count(3)
    with page.expect_response(API) as info:
        page.locator("#rate-refresh").click()
    assert info.value.status == 200
    expect(page.locator("#rate-refresh")).to_be_enabled()

    # Empty and blank input is rejected
    items = page.locator("#leads li")
    page.locator("#name").fill("   ")
    page.locator("#lead-form button").click()
    expect(page.locator("#name")).to_be_focused()
    for field in ("name", "email", "details"):
        expect(page.locator(f"#{field}-error")).not_to_be_empty()
    expect(items).to_have_count(0)

    # Two requests are saved, shown newest first, not run as HTML, and survive a reload
    for name, details in (("דנה כהן", "בוט לאתר"), ("<img src=x onerror=alert(1)>", "line 1\nline 2")):
        page.locator("#name").fill(name)
        page.locator("#email").fill("dana@example.com")
        page.locator("#details").fill(details)
        page.locator("#lead-form button").click()
    expect(items).to_have_count(2)
    page.reload()
    expect(items).to_have_count(2)
    expect(items.first).to_contain_text("<img src=x")
    assert page.locator("#leads img").count() == 0

    # Clearing removes the list for good
    page.locator("#leads-clear").click()
    page.reload()
    expect(items).to_have_count(0)
    expect(page.locator("#leads-empty")).to_be_visible()

    # No horizontal scroll at common widths
    for width in (320, 375, 768, 1024, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"overflow at {width}"
    assert console_errors == [], console_errors

    # Loading state while the request is pending, then the error state, then recovery
    pending = []
    page.route(API, lambda route: pending.append(route))
    page.locator("#rate-refresh").click()
    expect(page.locator("#rate-status")).to_contain_text("טוענים")
    expect(page.locator("#rate-refresh")).to_be_disabled()
    pending[0].fulfill(status=500, body="{}")
    expect(page.locator("#rate-status")).to_contain_class("error")
    expect(page.locator("#rate-value")).to_have_text("—")
    page.unroute(API)
    page.locator("#rate-refresh").click()
    expect(page.locator("#rate-value")).to_contain_text("₪")
    browser.close()
print("browser check passed")
