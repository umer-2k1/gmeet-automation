import asyncio
from playwright.async_api import async_playwright


async def toggle_button(page, label_keyword, desired_state):
    """
    Toggles a button (mic/cam) only if its current state differs from desired_state.
    :param label_keyword: e.g. "microphone" or "camera"
    :param desired_state: "on" or "off"
    """
    try:
        button = await page.query_selector(f'button[aria-label*="{label_keyword}"]')
        if not button:
            print(f"❌ {label_keyword.capitalize()} button not found.")
            return

        state = await button.get_attribute("aria-pressed")
        is_pressed = state == "true"

        should_be_on = desired_state == "on"

        if is_pressed == should_be_on:
            print(f"✅ {label_keyword.capitalize()} is already {desired_state}.")
        else:
            await button.click()
            print(f"🔄 Toggled {label_keyword} to {desired_state}.")

    except Exception as e:
        print(f"❌ Error toggling {label_keyword}: {e}")


async def run():
    meet_link = input("Enter Google Meet link: ")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            permissions=["microphone", "camera"],
            viewport={"width": 1280, "height": 720},
        )
        page = await context.new_page()

        await page.goto(meet_link)
        await page.wait_for_timeout(5000)  # wait for page load

        print("Waiting for user to manually log in (if required)...")
        await page.wait_for_timeout(15000)  # Give time for login

        # Turn off mic
        try:
            mic_button = await page.wait_for_selector(
                'button[aria-label*="Turn off microphone"]', timeout=5000
            )
            await mic_button.click()
            print("Mic turned off.")
        except:
            print("Mic button not found.")

        # Turn off camera
        try:
            cam_button = await page.wait_for_selector(
                'button[aria-label*="Turn off camera"]', timeout=5000
            )
            await cam_button.click()
            print("Camera turned off.")
        except:
            print("Camera button not found.")

        # Join the meeting
        try:
            join_button = await page.wait_for_selector(
                'button:has-text("Ask to join")', timeout=5000
            )
            await join_button.click()
            print("Clicked 'Ask to join'. Waiting for host to admit...")
            await page.wait_for_selector(
                'button[aria-label*="Leave call"]', timeout=30000
            )
            print("✅ Successfully admitted to the meeting!")

        except:
            try:
                # If "Ask to join" not found, try "Join now"
                join_now = await page.wait_for_selector(
                    'button:has-text("Join now")', timeout=10000
                )
                await join_now.click()
                print("✅ Joined the meeting immediately.")
            except:
                print("❌ Neither 'Ask to join' nor 'Join now' buttons were found.")

        # Interactive loop for terminal commands
        while True:
            cmd = input("Command (mic on/off, cam on/off, leave): ").strip().lower()
            if "mic" in cmd:
                await (
                    await page.query_selector('button[aria-label*="microphone"]')
                ).click()
            elif "cam" in cmd:
                await (
                    await page.query_selector('button[aria-label*="camera"]')
                ).click()
            elif cmd == "leave":
                await (
                    await page.query_selector('button[aria-label*="Leave call"]')
                ).click()
                break

        await browser.close()


asyncio.run(run())
