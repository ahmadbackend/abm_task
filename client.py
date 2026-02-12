import requests
import time

BASE = "http://localhost:8000"

print("Submitting captcha...")

r = requests.post(BASE + "/recaptcha/in", json={
    "sitekey": "6LcXXXX",
    "url": "https://example.com"
})

task_id = r.json()["taskId"]
print("Task:", task_id)

while True:
    time.sleep(3)

    r = requests.get(BASE + "/recaptcha/res", params={
        "taskId": task_id
    })
    data = r.json()

    print("Status:", data["status"])

    if data["status"] == "READY":
        print("Token:", data["token"])
        break

    if data["status"] == "ERROR":
        print("Failed:", data["message"])
        break
