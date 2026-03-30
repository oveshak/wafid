import asyncio
from playwright.async_api import async_playwright

BOOK_URL = "https://wafid.com/en/book-appointment/"
POST_URL = "https://wafid.com/en/book-appointment/"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print("[*] Opening page...")
        await page.goto(BOOK_URL)
        await page.wait_for_load_state("networkidle")

        print("[*] Waiting for captcha token to generate...")

        await page.wait_for_function("""
        () => {
            const el = document.querySelector("input[name='captcha']");
            return el && el.value && el.value.length > 20;
        }
        """)

        captcha_token = await page.locator("input[name='captcha']").input_value()
        csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

        print("Captcha token acquired.")
        print("CSRF acquired.")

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
            "passport": "A00000",
            "confirm_passport": "A00000",
            "passport_issue_date": "1/8/2025",
            "passport_issue_place": "Dhaka",
            "passport_expiry_on": "1/8/2030",
            "visa_type": "fv",
            "email": "miwuhecuto@mailinator.com",
            "phone": "+8801787418759",
            "national_id": "10000000",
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
        print("Redirected URL:", response.url)

        if response.status == 302:
            print("✅ Appointment created successfully!")

        await page.wait_for_timeout(10000)
        await browser.close()


asyncio.run(main())
