"""Open the Streamlit app in a real (headless) browser so Community Cloud counts it as a visit.

Streamlit Community Cloud puts apps to sleep after 12 hours without traffic. A plain HTTP request
doesn't count: it only gets back the static page. A browser has to load the app, and if the app is
already asleep, click "Yes, get this app back up!". Run by .github/workflows/keep-streamlit-awake.yml.

Exits with an error if the app is still not running at the end, so a failed run shows up in GitHub.
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

URL = os.environ.get("STREAMLIT_APP_URL", "https://finance-chat-bot.streamlit.app/")
WAKE_TEXT = "get this app back up"
TIMEOUT_S = 240  # waking a sleeping app can take a few minutes


def app_running(page) -> bool:
    """True once the Streamlit app itself has rendered (it loads inside an iframe on *.streamlit.app)."""
    for frame in page.frames:
        try:
            if frame.locator('[data-testid="stApp"]').count() > 0:
                return True
        except Exception:
            pass
    return False


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        print(f"Opening {URL}")
        page.goto(URL, wait_until="domcontentloaded", timeout=120_000)

        deadline = time.time() + TIMEOUT_S
        clicked = False
        while time.time() < deadline:
            if app_running(page):
                print("App is running." + (" (woken up)" if clicked else " (was already awake)"))
                page.wait_for_timeout(15_000)  # stay a moment so the visit registers
                browser.close()
                return 0
            wake = page.get_by_role("button", name=WAKE_TEXT, exact=False)
            if not clicked and wake.count() > 0:
                print("App was asleep: clicking the wake-up button.")
                wake.first.click()
                clicked = True
            page.wait_for_timeout(5_000)

        print(f"App did not come up within {TIMEOUT_S} s.", file=sys.stderr)
        page.screenshot(path="streamlit-wake.png", full_page=True)
        browser.close()
        return 1


if __name__ == "__main__":
    sys.exit(main())
