import time

from patchright.async_api import async_playwright
import asyncio, json, datetime
import random
from PIL import Image
import base64
import re
from io import BytesIO
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
import torch
page_url = "https://egypt.blsspainglobal.com/Global/CaptchaPublic/GenerateCaptcha?data=4CDiA9odF2%2b%2bsWCkAU8htqZkgDyUa5SR6waINtJfg1ThGb6rPIIpxNjefP9UkAaSp%2fGsNNuJJi5Zt1nbVACkDRusgqfb418%2bScFkcoa1F0I%3d"

async def convert_image_to_number(images):
    processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
    model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
    numbers_text = []
    for img in images:
        src = await img.get_attribute("src")
        if src.startswith("data:image"):
            b64_data = src.split(",")[1]
            image = Image.open(BytesIO(base64.b64decode(b64_data))).convert("RGB")
            pixel_values = processor(images=image, return_tensors="pt").pixel_values
            output_ids = model.generate(pixel_values)
            text = processor.batch_decode(output_ids, skip_special_tokens=True)[0]
            print("text is ", text)
            # convert to int if possible
            numbers_text.append(text)
    print("numbers are ", numbers_text)
    return numbers_text
    """for img in images:
        src = await img.get_attribute("src")  # get the base64 string

        # Remove the prefix
        b64_data = src.split(",")[1]

        # Convert to image
        image = Image.open(BytesIO(base64.b64decode(b64_data))).convert("RGB")

        # OCR
        pixel_values = processor(image, return_tensors="pt").pixel_values
        generated_ids = model.generate(pixel_values)
        text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        numbers_text.append(text)
    return numbers_text  # now we have the numbers, we need to match them with the question using LLM model
    """

def get_target_number(question):
    return int(re.search(r"\d+", question).group())


def match_numbers_with_question(numbers, question):
    target = get_target_number(question)
    return [i for i, n in enumerate(numbers) if n == target]


async def launch_browser():
    #os.makedirs("single_thread", exist_ok=True)
    async with async_playwright() as p:
        #persistant data attempt 4
        browser = await p.chromium.launch_persistent_context(
            user_data_dir="./user_data",
            channel="chrome",
            headless=False,
            no_viewport=True,

        )
        page = await browser.new_page()
        await page.goto(page_url)
        # select all the images
        images = await page.locator('img.captcha-img').all()
        visible_images = []
        for img in images:
            box = await img.bounding_box()
            if not box:
                continue

            # center point of image
            x = box["x"] + box["width"] / 2
            y = box["y"] + box["height"] / 2

            # check if THIS image is the topmost element at that point
            is_top = await page.evaluate("""
                ([x, y, el]) => {
                    const top = document.elementFromPoint(x, y);
                    return top === el || top.contains(el);
                }
            """, [x, y, await img.element_handle()])

            if is_top:
                visible_images.append(img)

        #select the captcha question -> the target number
        print("number of images", len(visible_images))
        labels = await page.locator(".box-label:visible").all()
        active_label = None

        for label in labels:
            box = await label.bounding_box()
            if not box:
                continue

            x = box["x"] + box["width"] / 2
            y = box["y"] + box["height"] / 2

            is_top = await page.evaluate("""
                ([x, y, el]) => {
                    const top = document.elementFromPoint(x, y);
                    return top === el || top.contains(el);
                }
            """, [x, y, await label.element_handle()])

            if is_top:
                active_label = label
                break

        captcha_question = await active_label.inner_text()
        print(captcha_question)
        # convert images to numbers
        print("the number of visible images ", len(visible_images))
        numbers_text = await convert_image_to_number(visible_images)
        numbers_text = [int(num) for num in numbers_text if num.isdigit()]

        print(numbers_text)
        # match the numbers with the question
        indices = match_numbers_with_question(numbers_text, captcha_question)
        print(indices)
        # click on the correct images
        await page.screenshot(path="./task_3/screenshot_5.png")
        for index in indices:
            img = images[index]
            box = await img.bounding_box()

            x = box["x"] + box["width"] / 2
            y = box["y"] + box["height"] / 2

            await page.mouse.click(x, y)
            await asyncio.sleep(0.15)
        await page.click("#submit")
        # Wait until
        #time.sleep(10)
        await page.screenshot(path="./task_3/screenshot_2.png")
        time.sleep(30)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(launch_browser())


# match the numbers with the question and return proper indices to click on
# no need the pattern can be done by python simple way
# async def match_numbers_with_question(numbers_text, question):
#     # use LLM model to match the numbers with the question
#     # and return proper indices to click on
#     API_URL = "https://router.huggingface.co/novita/v3/openai/chat/completions"
#     headers = {"Authorization": f"Bearer {config('HUGGINGFACE_API_KEY')}"}
#     payload = {
#         "messages": [
#             {
#                 "role": "user",
#                 "content": f" im passing python list of numbers{numbers_text} and i want to know which numbers are fullfilling{question}, Always verify your answer, and return python list of indices of correct numbers " }
#         ],
#         "model": "deepseek/deepseek-v3-0324",
#     }
#
#     response = requests.post(API_URL, headers=headers, json=payload)
#     print(response.json()["choices"][0]["message"]["content"])
#     return response.json()["choices"][0]["message"]["content"].strip()




