from fastapi import FastAPI
from pydantic import BaseModel
import uuid, asyncio
from captcha_solver import launch_browser

app = FastAPI()

tasks = {}

class RecaptchaIn(BaseModel):
    #sitekey: str  -> will be used in the future to target specific sites or for logging, but currently not needed for the solver
    url: str

@app.post("/recaptcha/in")
async def recaptcha_in(req: RecaptchaIn):
    task_id = str(uuid.uuid4())

    tasks[task_id] = {
        "status": "PENDING",
        "token": None,
        "error": None
    }

    asyncio.create_task(run_solver(task_id))

    return {
        "status": "OK",
        "taskId": task_id
    }

async def run_solver(task_id):
    try:
        token = await launch_browser()
        tasks[task_id]["status"] = "SOLVED"
        tasks[task_id]["token"] = token
    except Exception as e:
        tasks[task_id]["status"] = "ERROR"
        tasks[task_id]["error"] = str(e)

@app.get("/recaptcha/res")
def recaptcha_res(taskId: str):
    if taskId not in tasks:
        return {"status": "NOT_FOUND"}

    task = tasks[taskId]

    if task["status"] == "SOLVED":
        return {
            "status": "READY",
            "token": task["token"]
        }

    if task["status"] == "ERROR":
        return {
            "status": "ERROR",
            "message": task["error"]
        }

    return {"status": "PROCESSING"}
