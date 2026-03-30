import asyncio
import random
import string
from playwright.async_api import async_playwright

# --- CONFIGURATION ---
BOOK_URL = "https://wafid.com/en/book-appointment/"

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
        # --- CHANGED TO HEADLESS=TRUE ---
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        # Set a standard viewport so the headless browser acts like a desktop
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()

        # --- STEP 1: INITIAL DATA GATHERING ---
        print("[*] Opening Wafid (Headless Mode)...")
        await page.goto(BOOK_URL)

        try:
            await page.wait_for_function("""
                () => document.querySelector("input[name='captcha']")?.value.length > 20
            """, timeout=45000)
        except Exception:
            print("❌ Error: Captcha token timeout.")
            await browser.close()
            return

        captcha_token = await page.locator("input[name='captcha']").input_value()
        csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

        # --- STEP 2: SUBMIT APPOINTMENT FORM ---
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

        print(f"[*] Submitting appointment for Passport: {passport}")
        response = await context.request.post(BOOK_URL, form=payload, headers={"Referer": BOOK_URL})
        
        # --- STEP 3: NAVIGATE TO THE PAYMENT PAGE ---
        print(f"[*] Navigating to Payment Page: {response.url}")
        await page.goto(response.url)
        await page.wait_for_load_state("networkidle")

        # --- STEP 4: FILL CREDIT CARD & SUBMIT TO PAYFORT ---
        if await page.locator("#pay-form").is_visible():
            print("✅ Payment Form Visible. Filling data...")
            
            await page.fill("#id_card_holder_name", CARD_DATA["card_holder_name"])
            await page.fill("#id_card_number", CARD_DATA["card_number"])
            await page.fill("#id_expiry_date", CARD_DATA["expiry_date"])
            await page.fill("#id_card_security_code", CARD_DATA["cvv"])

            print("[*] Submitting to PayFort (Tokenization)...")
            
            # Using wait_until="load" for better stability in headless mode
            async with page.expect_navigation(wait_until="load"):
                await page.click("button[type='submit']")

            # --- STEP 5: FINAL REDIRECT VERIFICATION ---
            print(f"[*] Final URL: {page.url}")
            
            if "appointment" in page.url and "pay" not in page.url:
                print("✅ SUCCESS: Processed Headless.")
                await page.screenshot(path=f"headless_success_{passport}.png")
            else:
                print("[!] Check screenshot for result.")
                await page.screenshot(path=f"headless_check_{passport}.png")
        else:
            print("❌ FAILED: Wrong page reach.")
            await page.screenshot(path="headless_error.png")

        await browser.close()
        print("[*] Task Complete.")

if __name__ == "__main__":
    asyncio.run(main())