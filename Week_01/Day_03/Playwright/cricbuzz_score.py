import argparse
import os
import re
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

CRICBUZZ_URL = "https://www.cricbuzz.com/"
SCREENSHOT_FILENAME = "score.png"

# Example selector from your inspected card; replace with your tested selector if needed
SELECTOR = 'a[href*="ban-vs-rsa-1st-t20i-bangladesh-tour-of-south-africa-2026"] div.bg-white'


def get_output_screenshot_path() -> str:
    """Save score.png inside an 'output' subfolder next to this script."""
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base_dir = os.getcwd()

    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    return os.path.join(output_dir, SCREENSHOT_FILENAME)


def register_cookie_handlers(page) -> None:
    """Auto-close cookie/consent popups whenever they appear during page actions."""
    accept_pattern = re.compile(
        r"^(accept( all| cookies)?|i agree|agree|allow all|got it|ok)$",
        re.IGNORECASE,
    )
    consent_button = page.get_by_role("button", name=accept_pattern).first
    page.add_locator_handler(consent_button, lambda loc: loc.click(timeout=3000))


def dismiss_cookies_if_present(page) -> None:
    """Close cookie overlays across frames or hide lingering consent banners."""
    if page.is_closed():
        return

    accept_pattern = re.compile(
        r"^(accept( all| cookies)?|i agree|agree|allow all|got it|ok)$",
        re.IGNORECASE,
    )

    for frame in page.frames:
        try:
            btn = frame.get_by_role("button", name=accept_pattern).first
            if btn.is_visible(timeout=500):
                btn.click(timeout=2000)
                return
        except PlaywrightError:
            continue

    try:
        page.add_style_tag(
            content="""
            [id*="cookie" i], [class*="cookie" i],
            [id*="consent" i], [class*="consent" i],
            [id*="gdpr" i], [class*="gdpr" i],
            [class*="qc-cmp" i], [id*="onetrust" i] {
                display: none !important;
                visibility: hidden !important;
            }
            """
        )
    except PlaywrightError:
        pass


def run(selector: str, match_url: str | None = None, headless: bool = False) -> None:
    if not selector.strip():
        print("Set SELECTOR (or pass --selector) after testing document.querySelector() in DevTools.")
        return

    screenshot_path = get_output_screenshot_path()
    target_url = match_url.strip() if match_url and match_url.strip() else CRICBUZZ_URL

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(viewport={"width": 1366, "height": 900})
        page = context.new_page()
        register_cookie_handlers(page)

        try:
            page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
            dismiss_cookies_if_present(page)

            page.wait_for_selector(selector, state="visible", timeout=15000)
            dismiss_cookies_if_present(page)

            score_text = page.evaluate(
                """(sel) => {
                    const el = document.querySelector(sel);
                    return el ? el.innerText : null;
                }""",
                selector,
            )

            if score_text:
                cleaned = "\n".join(line.strip() for line in score_text.splitlines() if line.strip())
                print(cleaned)
            else:
                print(f"document.querySelector({selector!r}) returned null or empty text.")

            dismiss_cookies_if_present(page)
            if not page.is_closed():
                page.screenshot(path=screenshot_path, full_page=False)
                print(f"saved {screenshot_path}")
        except PlaywrightTimeoutError:
            print(f"Timed out waiting for selector: {selector}")
        except PlaywrightError as exc:
            print(f"Browser error: {exc}")
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch Cricbuzz score using Playwright.")
    parser.add_argument(
        "--selector",
        type=str,
        default=SELECTOR,
        help="CSS selector verified with document.querySelector() in browser DevTools.",
    )
    parser.add_argument(
        "--match-url",
        type=str,
        default=None,
        help="Optional direct match URL (defaults to Cricbuzz home page).",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Chromium in headless mode.",
    )
    args = parser.parse_args()
    run(selector=args.selector, match_url=args.match_url, headless=args.headless)