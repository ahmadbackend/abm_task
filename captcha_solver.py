import os

from patchright.async_api import async_playwright
import asyncio, json, datetime
import random

# Proxy credentials come from environment variables (see .env.example).
# Never commit real credentials to the repository.
PROXY = {
    "server": os.getenv("PROXY_SERVER", ""),
    "username": os.getenv("PROXY_USERNAME", ""),
    "password": os.getenv("PROXY_PASSWORD", ""),
}
page_url = "https://cd.captchaaiplus.com/recaptcha-v3-2.php"
async def humanize(page):
    # move mouse
    for _ in range(8):
        x = random.randint(100, 900)
        y = random.randint(100, 700)
        await page.mouse.move(x, y, steps=random.randint(10, 25))
        await asyncio.sleep(random.uniform(0.1, 0.4))

    # scroll
    for _ in range(4):
        await page.mouse.wheel(0, random.randint(200, 600))
        await asyncio.sleep(random.uniform(0.4, 1.2))

    # small pause
    await asyncio.sleep(random.uniform(3, 6))
async def launch_browser():
    #os.makedirs("single_thread", exist_ok=True)
    async with async_playwright() as p:
        #persistant data attempt 4
        browser = await p.chromium.launch_persistent_context(
            user_data_dir="./user_data",
            channel="chrome",
            headless=False,
            no_viewport=True,
            #proxy=PROXY,
            # success to get 0.9 in first attempt
            # try again as headless -> failed as headless 0.1 score
            # try again under head mode getting 0.9 score
            # try with proxy to see if it affect or lower it -> still getting 0.9 score
            # launch it as multithread to see if it affect the score -> check multi_launcher.py
            # only 1/3 gets 0.9 score, the rest 0.3 to 0.7 also if more than 5 instances resouces deplet to 0.1 to 0.3 and timeout error happens

        )

        page = await browser.new_page()

        await page.goto(page_url)
        # third addition random moves

        await humanize(page)


        await page.click("#btn")

        # Wait until JSON appears in the <pre>
        await page.wait_for_function(
            "() => document.querySelector('#out') && document.querySelector('#out').innerText.trim().startsWith('{')",
            timeout=30000
        )

        raw = await page.inner_text("#out")

        captcha_result = json.loads(raw)

        filename = f"captcha_result__head_mode_proxy{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w") as f:
            json.dump(captcha_result, f, indent=2)

        print("Saved to", filename)

        await browser.close()
        return captcha_result


if __name__ == "__main__":
    asyncio.run(launch_browser())

##################end of task 1 Q1 included as comments#################
############q2##############
"""
What are the different types of recaptcha v3, if any.
State the differences & make a Parameter-Issue-Solution report for each type to solve it.

i believe it is only one type of recaptcha v3, but it has different scores based on the user behavior and risk analysis. The score ranges from 0.0 to 1.0, where 1.0 is a good interaction and 0.0 is a bad interaction. The differences in scores can be due to various factors such as mouse movements, scrolling, time spent on the page, and other behavioral patterns.
the most valuable parameters that raised my score from 0.3 to 0.9 and persist over several runs are:
1. Running the browser in head mode instead of headless mode -> headless mode is always 0.1-0.3 score while head mode always reach 0.9 score.
2. user data storage which allows the browser to store cookies and other session data, making it appear more like a regular user.
3. Human-like interactions such as random mouse movements and scrolling -> it does not goes above 0.3 but without it may fail to 0.1


What are the two ways to inject tokens?
1- js injection: after click the submit button name="g-recaptcha-response" gets token value then use it in normal requests library or may be 
requests from curl_Cffi, the token has very short-live
2- network interception: intercept the request that contains the token and extract it before it gets sent to the server, this can be done using Playwright router interception
"""

