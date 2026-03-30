import asyncio
import random
import string
from playwright.async_api import async_playwright

# --- CONFIGURATION ---
BOOK_URL = "https://wafid.com/en/book-appointment/"

# Your JSON-style card data
CARD_DATA = {
    "card_holder_name": "Ifte Samul Ohy",
    "card_number": "4937280018709798",
    "expiry_date": "03/28",
    "cvv": "347"
}

def random_string(n=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

def random_number(n=8):
    return ''.join(random.choices(string.digits, k=n))

async def main():
    async with async_playwright() as p:
        # Launch browser - set headless=False if you want to watch the typing
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        # STEP 1: INITIAL DATA GATHERING
        print("[*] Opening Wafid to collect tokens...")
        await page.goto(BOOK_URL)

        print("[*] Waiting for captcha token to auto-fill (checking background scripts)...")
        try:
            await page.wait_for_function("""
                () => document.querySelector("input[name='captcha']")?.value.length > 20
            """, timeout=45000)
        except Exception:
            print("❌ Error: Captcha token timeout. The site might be blocking the request.")
            await browser.close()
            return

        captcha_token = await page.locator("input[name='captcha']").input_value()
        csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

        # STEP 2: PREPARE APPOINTMENT PAYLOAD
        passport = "A" + random_string(7)
        email = f"user_{random_string(4).lower()}@mailinator.com"
        
        payload = {
            "csrfmiddlewaretoken": csrf_token,
            "country": "BD",
            "city": "2031",
            "traveled_country": "BH",
            "appointment_type": "standard",
            "first_name": "Xander",
            "last_name": "Rhodes",
            "dob": "15/12/2001",
            "nationality": "15",
            "gender": "male",
            "marital_status": "unmarried",
            "passport": passport,
            "confirm_passport": passport,
            "passport_issue_date": "01/08/2025",
            "passport_issue_place": "Dhaka",
            "passport_expiry_on": "01/08/2030",
            "visa_type": "fv",
            "email": email,
            "phone": "+88017" + random_number(8),
            "national_id": random_number(10),
            "applied_position": "88",
            "captcha": captcha_token,
            "confirm": "on",
        }

        # STEP 3: SUBMIT REGISTRATION
        print(f"[*] Submitting appointment for Passport: {passport}")
        response = await context.request.post(
            BOOK_URL,
            form=payload,
            headers={"Referer": BOOK_URL}
        )

        # STEP 4: NAVIGATE TO REDIRECTED PAYMENT PAGE
        print(f"[*] Server responded. Redirecting to: {response.url}")
        await page.goto(response.url)
        await page.wait_for_load_state("networkidle")

        # STEP 5: AUTOMATICALLY FILL PAYMENT FORM
        if await page.locator("text=Payment Information").is_visible():
            print("✅ SUCCESS: Reached Payment Page.")
            
            # Extract confirmation details
            name = await page.locator(".payment-value >> nth=0").inner_text()
            amount = await page.locator(".payment-value >> nth=3").inner_text()
            print(f"[*] Proceeding to pay {amount.strip()} for {name}")

            print("[*] Automatically completing Credit Card fields...")
            # Using the IDs found in the HTML you provided
            await page.fill("#id_card_holder_name", CARD_DATA["card_holder_name"])
            await page.fill("#id_card_number", CARD_DATA["card_number"])
            await page.fill("#id_expiry_date", CARD_DATA["expiry_date"])
            await page.fill("#id_card_security_code", CARD_DATA["cvv"])

            # Take a screenshot of the filled form before submitting
            await page.screenshot(path=f"payment_filled_{passport}.png")
            print(f"[*] Screenshot of filled form saved: payment_filled_{passport}.png")

            # UNCOMMENT the line below to actually click the Pay button
            # await page.click("button[type='submit']")
            # print("[*] Pay button clicked.")
            
        else:
            print("❌ FAILED: Final page did not contain payment information.")
            await page.screenshot(path="failure_report.png")

        await browser.close()
        print("[*] Process finished.")

if __name__ == "__main__":
    asyncio.run(main())