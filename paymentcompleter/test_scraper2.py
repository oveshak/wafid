import asyncio
import random
import string
from playwright.async_api import async_playwright

BOOK_URL = "https://wafid.com/en/book-appointment/"
POST_URL = "https://wafid.com/en/book-appointment/"

def random_string(n=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

def random_number(n=8):
    return ''.join(random.choices(string.digits, k=n))

async def main():
    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = await browser.new_context(
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
        )

        page = await context.new_page()

        print("[*] Opening page...")
        await page.goto(BOOK_URL)
        await page.wait_for_load_state("networkidle")

        print("[*] Waiting for captcha token...")

        await page.wait_for_function("""
        () => {
            const el = document.querySelector("input[name='captcha']");
            return el && el.value && el.value.length > 20;
        }
        """)

        captcha_token = await page.locator("input[name='captcha']").input_value()
        csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

        # Generate unique applicant
        passport = "A" + random_string(7)
        email = random_string(6).lower() + "@mailinator.com"
        phone = "+88017" + random_number(8)
        national_id = random_number(10)

        payload = {
            "csrfmiddlewaretoken": csrf_token,
            "country": "BD",
            "city": "2031",
            "traveled_country": "BH",
            "appointment_type": "standard",
            "premium_medical_center": "",
            "medical_center": "",
            "first_name": "Xander",
            "last_name": "Rhodes",
            "dob": "15/12/2001",
            "nationality": "15",
            "gender": "male",
            "marital_status": "unmarried",
            "passport": passport,
            "confirm_passport": passport,
            "passport_issue_date": "1/8/2025",
            "passport_issue_place": "Dhaka",
            "passport_expiry_on": "1/8/2030",
            "visa_type": "fv",
            "email": email,
            "phone": phone,
            "national_id": national_id,
            "applied_position": "88",
            "applied_position_other": "",
            "otp_code": "",
            "captcha": captcha_token,
            "confirm": "on",
        }

        print("[*] Sending POST request...")

        response = await context.request.post(
            POST_URL,
            form=payload,
            headers={
                "Referer": BOOK_URL,
                "Origin": "https://wafid.com",
            },
        )

        print("Status:", response.status)
        print("Final URL:", response.url)

        if "/appointment/" in response.url:
            print("✅ SUCCESS — Appointment Created")
        else:
            print("❌ Failed — Server Returned Form Again")

        await browser.close()


asyncio.run(main())
