from playwright.async_api import async_playwright

BOOK_URL = "https://wafid.com/en/book-appointment/"


async def run_payment(slip):
    card = slip.user.cards.get(is_default=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080}
        )
        page = await context.new_page()

        await page.goto(BOOK_URL)

        # TODO: map Slip → form fields
        await page.fill("#id_card_holder_name", card.card_holder_name)
        await page.fill("#id_card_number", card.card_number)
        await page.fill("#id_expiry_date", card.expiry_date)
        await page.fill("#id_card_security_code", card.cvv)

        await page.click("button[type='submit']")
        await browser.close()