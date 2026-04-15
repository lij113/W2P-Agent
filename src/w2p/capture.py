"""Screen capture — renders HTML slides to PNG screenshots via Playwright."""

import os
from typing import List

from playwright.async_api import async_playwright


async def capture(html_slides: List[str], output_dir: str) -> List[str]:
    screenshots_dir = os.path.join(output_dir, "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    paths = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            viewport={"width": 1920, "height": 1080},
            bypass_csp=True,
        )
        for i, html in enumerate(html_slides):
            await page.set_content(html, wait_until="domcontentloaded")
            await page.wait_for_timeout(800)
            path = os.path.join(screenshots_dir, f"slide_{i:03d}.png")
            await page.screenshot(path=path, type="png")
            paths.append(path)
            print(f"  Slide {i + 1} rendered")
        await browser.close()

    return paths
