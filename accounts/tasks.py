# import asyncio
# from celery import shared_task
# from playwright.async_api import async_playwright
# from asgiref.sync import sync_to_async
# from django.utils import timezone

# @shared_task
# def run_wafid_automation(slip_id, card_id):
#     """Entry point for Celery"""
#     asyncio.run(wafid_bot_logic(slip_id, card_id))

# async def wafid_bot_logic(slip_id, card_id):
#     from .models import AppointmentSlip, BankCard
    
#     # --- STEP 1: FETCH DATA PROPERLY ---
#     # We must extract all strings/data into a simple dictionary 
#     # so we don't touch the "Slip" object inside the async browser logic.
#     try:
#         slip = await sync_to_async(AppointmentSlip.objects.get)(id=slip_id)
#         card = await sync_to_async(BankCard.objects.get)(id=card_id)
        
#         # This helper extracts all the data we need safely
#         def get_data():
#             return {
#                 "c_code": slip.country.code,
#                 "ct_id": slip.city.wafid_id,
#                 "traveled": slip.traveled_country,
#                 "f_name": slip.first_name,
#                 "l_name": slip.last_name,
#                 "dob": slip.dob.strftime("%d/%m/%Y"),
#                 "nat_id": slip.nationality.wafid_id,
#                 "gender": slip.gender,
#                 "marital": slip.marital_status,
#                 "passport": slip.passport_no,
#                 "issue_date": slip.passport_issue_date.strftime("%d/%m/%Y"),
#                 "issue_place": slip.passport_issue_place,
#                 "expiry": slip.passport_expiry_date.strftime("%d/%m/%Y"),
#                 "visa": slip.visa_type,
#                 "email": slip.email,
#                 "phone": slip.phone,
#                 "n_id": slip.national_id,
#                 "pos_id": slip.applied_position.wafid_id if slip.applied_position else "88",
#                 # Card Data
#                 "card_name": card.card_holder_name,
#                 "card_num": card.card_number,
#                 "card_exp": card.expiry_date,
#                 "card_cvv": card.cvv
#             }

#         data = await sync_to_async(get_data)()
#         print(f"[*] Data gathered for Passport: {data['passport']}")

#     except Exception as e:
#         print(f"❌ Database Fetch Error: {e}")
#         return

#     async with async_playwright() as p:
#         print("[*] Opening Wafid (Headless Mode)...")
#         browser = await p.chromium.launch(
#             headless=True,
#             args=["--disable-blink-features=AutomationControlled"]
#         )
#         context = await browser.new_context(
#             user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
#             viewport={'width': 1920, 'height': 1080}
#         )
#         page = await context.new_page()

#         try:
#             await page.goto("https://wafid.com/en/book-appointment/")

#             # Wait for Captcha
#             await page.wait_for_function("""
#                 () => document.querySelector("input[name='captcha']")?.value.length > 20
#             """, timeout=45000)

#             captcha_token = await page.locator("input[name='captcha']").input_value()
#             csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

#             # --- STEP 2: SUBMIT FORM ---
#             payload = {
#                 "csrfmiddlewaretoken": csrf_token,
#                 "country": data["c_code"],
#                 "city": data["ct_id"],
#                 "traveled_country": data["traveled"],
#                 "appointment_type": "standard",
#                 "first_name": data["f_name"],
#                 "last_name": data["l_name"],
#                 "dob": data["dob"],
#                 "nationality": data["nat_id"],
#                 "gender": data["gender"],
#                 "marital_status": data["marital"],
#                 "passport": data["passport"],
#                 "confirm_passport": data["passport"],
#                 "passport_issue_date": data["issue_date"],
#                 "passport_issue_place": data["issue_place"],
#                 "passport_expiry_on": data["expiry"],
#                 "visa_type": data["visa"],
#                 "email": data["email"],
#                 "phone": data["phone"],
#                 "national_id": data["n_id"],
#                 "applied_position": data["pos_id"],
#                 "captcha": captcha_token,
#                 "confirm": "on",
#             }

#             print(f"[*] Submitting appointment form...")
#             response = await context.request.post(
#                 "https://wafid.com/en/book-appointment/", 
#                 form=payload, 
#                 headers={"Referer": "https://wafid.com/en/book-appointment/"}
#             )
            
#             # --- STEP 3: PAYMENT ---
#             print(f"[*] Navigating to Payment Page: {response.url}")
#             await page.goto(response.url)
#             await page.wait_for_load_state("networkidle")

#             if await page.locator("#pay-form").is_visible():
#                 print("✅ Payment Form Visible. Filling card details...")
#                 await page.fill("#id_card_holder_name", data["card_name"])
#                 await page.fill("#id_card_number", data["card_num"])
#                 await page.fill("#id_expiry_date", data["card_exp"])
#                 await page.fill("#id_card_security_code", data["card_cvv"])

#                 print("[*] Submitting payment...")
#                 async with page.expect_navigation(wait_until="load"):
#                     await page.click("button[type='submit']")

#                 print(f"[*] Final URL: {page.url}")
                
#                 if "appointment/confirm" in page.url or ("appointment" in page.url and "pay" not in page.url):
#                     print("✅ SUCCESS: Processed Headless.")
#                     status_result = "DONE"
#                 else:
#                     print("[!] Finished with unexpected URL.")
#                     status_result = "ERROR"
#             else:
#                 print("❌ FAILED: Payment form not found.")
#                 status_result = "ERROR"

#         except Exception as e:
#             print(f"❌ Automation Error: {e}")
#             status_result = "ERROR"
        
#         # --- STEP 4: SAVE STATUS ---
#         def save_status():
#             # Re-fetch slip to avoid any stale data issues
#             s = AppointmentSlip.objects.get(id=slip_id)
#             s.status = status_result
#             s.save()
        
#         await sync_to_async(save_status)()
#         await browser.close()
#         print("[*] Task Complete.")




import asyncio
from celery import shared_task
from playwright.async_api import async_playwright
from asgiref.sync import sync_to_async


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=10, retry_kwargs={"max_retries": 2})
def run_wafid_automation(self, slip_id, card_id):
    """Celery Entry"""
    print("\n========== 🚀 TASK START ==========")
    print(f"Slip ID: {slip_id}, Card ID: {card_id}")
    asyncio.run(wafid_bot_logic(slip_id, card_id))


async def wafid_bot_logic(slip_id, card_id):
    from .models import AppointmentSlip, BankCard, PaymentSession

    # =============================
    # STEP 1: FETCH DATA
    # =============================
    print("\n========== STEP 1: DATABASE ==========")

    try:
        slip = await sync_to_async(AppointmentSlip.objects.get)(id=slip_id)
        card = await sync_to_async(BankCard.objects.get)(id=card_id)

        def get_data():
            return {
                "c_code": slip.country.code,
                "ct_id": slip.city.wafid_id,
                "traveled": slip.traveled_country,
                "f_name": slip.first_name,
                "l_name": slip.last_name,
                "dob": slip.dob.strftime("%d/%m/%Y"),
                "nat_id": slip.nationality.wafid_id,
                "gender": slip.gender,
                "marital": slip.marital_status,
                "passport": slip.passport_no,
                "issue_date": slip.passport_issue_date.strftime("%d/%m/%Y"),
                "issue_place": slip.passport_issue_place,
                "expiry": slip.passport_expiry_date.strftime("%d/%m/%Y"),
                "visa": slip.visa_type,
                "email": slip.email,
                "phone": slip.phone,
                "n_id": slip.national_id,
                "pos_id": slip.applied_position.wafid_id if slip.applied_position else "88",
                "card_name": card.card_holder_name,
                "card_num": card.card_number,
                "card_exp": card.expiry_date,
                "card_cvv": card.cvv
            }

        data = await sync_to_async(get_data)()

        print("\n[DATA DEBUG]")
        for k, v in data.items():
            print(f"{k}: {v}")

    except Exception as e:
        print(f"❌ Database Fetch Error: {e}")
        return


    # =============================
    # STEP 2: BROWSER START
    # =============================
    async with async_playwright() as p:
        print("\n========== STEP 2: BROWSER ==========")

        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            viewport={"width": 1920, "height": 1080}
        )

        page = await context.new_page()

        try:
            await page.goto("https://wafid.com/en/book-appointment/", timeout=60000)
            print(f"[OPENED]: {page.url}")

            # =============================
            # STEP 3: CAPTCHA
            # =============================
            print("\n[CAPTCHA] Waiting...")

            await page.wait_for_function(
                "() => document.querySelector(\"input[name='captcha']\")?.value.length > 20",
                timeout=60000
            )

            captcha_token = await page.locator("input[name='captcha']").input_value()
            csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

            print("\n[TOKEN DEBUG]")
            print(f"CSRF: {csrf_token}")
            print(f"CAPTCHA (first 80): {captcha_token[:80]}...")


            # =============================
            # STEP 4: PAYLOAD
            # =============================
            payload = {
                "csrfmiddlewaretoken": csrf_token,
                "country": data["c_code"],
                "city": data["ct_id"],
                "traveled_country": data["traveled"],
                "appointment_type": "standard",
                "first_name": data["f_name"],
                "last_name": data["l_name"],
                "dob": data["dob"],
                "nationality": data["nat_id"],
                "gender": data["gender"],
                "marital_status": data["marital"],
                "passport": data["passport"],
                "confirm_passport": data["passport"],
                "passport_issue_date": data["issue_date"],
                "passport_issue_place": data["issue_place"],
                "passport_expiry_on": data["expiry"],
                "visa_type": data["visa"],
                "email": data["email"],
                "phone": data["phone"],
                "national_id": data["n_id"],
                "applied_position": data["pos_id"],
                "captcha": captcha_token,
                "confirm": "on",
            }

            print("\n[PAYLOAD DEBUG]")
            for k, v in payload.items():
                print(f"{k}: {v}")


            # =============================
            # STEP 5: SUBMIT FORM
            # =============================
            print("\n========== STEP 5: REQUEST ==========")

            response = await context.request.post(
                "https://wafid.com/en/book-appointment/",
                form=payload,
                headers={"Referer": "https://wafid.com/en/book-appointment/"}
            )

            print(f"[RESPONSE STATUS]: {response.status}")
            print(f"[REDIRECT URL]: {response.url}")

            # ✅ SAVE PAYMENT SESSION HERE
            print("\n[SAVING PAYMENT SESSION]")
            payment_session = await sync_to_async(PaymentSession.objects.create)(
                slip_id=slip_id,
                payment_url=response.url,
                status="PAYMENT_PENDING"
            )


            # =============================
            # STEP 6: PAYMENT PAGE
            # =============================
            await page.goto(response.url)
            await page.wait_for_load_state("networkidle")

            print(f"[CURRENT URL]: {page.url}")

            is_visible = await page.locator("#pay-form").is_visible()
            print(f"[PAYMENT FORM FOUND]: {is_visible}")

            if is_visible:
                print("✅ Filling card...")

                await page.fill("#id_card_holder_name", data["card_name"])
                await page.fill("#id_card_number", data["card_num"])
                await page.fill("#id_expiry_date", data["card_exp"])
                await page.fill("#id_card_security_code", data["card_cvv"])

                async with page.expect_navigation():
                    await page.click("button[type='submit']")

                print(f"[FINAL URL]: {page.url}")

                if "confirm" in page.url:
                    status_result = "DONE"
                    print("✅ SUCCESS")

                    # ✅ UPDATE PAYMENT SESSION
                    payment_session.status = "SUCCESS"
                    await sync_to_async(payment_session.save)()

                else:
                    status_result = "ERROR"
                    print("❌ Unexpected result")

            else:
                print("❌ Payment form not found")

                html = await page.content()
                print(html[:2000])

                await page.screenshot(path=f"error_{slip_id}.png")

                status_result = "ERROR"

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            await page.screenshot(path=f"exception_{slip_id}.png")
            status_result = "ERROR"


        # =============================
        # STEP 7: SAVE STATUS
        # =============================
        print("\n========== STEP 7: SAVE ==========")

        def save_status():
            s = AppointmentSlip.objects.get(id=slip_id)
            s.status = status_result
            s.save()

        await sync_to_async(save_status)()

        print(f"[STATUS]: {status_result}")

        await browser.close()

    print("\n========== ✅ TASK COMPLETE ==========\n")