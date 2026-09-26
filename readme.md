# reCAPTCHA v3 Assessment – Browser Automation, API & Queue Design

A four-part technical assessment covering browser automation, a FastAPI service, image recognition with a Hugging Face model, and a queue-based architecture for running the work at scale.

## Project structure

| Task | Files | Description |
|------|-------|-------------|
| 1 | `captcha_solver.py`, `multi_launcher.py`, `Task1QA_AHMAD.pdf` | Browser automation with Patchright, plus written answers to the task questions |
| 2 | `main.py`, `client.py` | FastAPI service with an async submit / poll API |
| 3 | `task_3.py`, `task_3_record.mp4` | Image-based challenge: OCR with a Hugging Face model and answer matching |
| 4 | `task_4_diagram.png` | Architecture diagram for a queue-based processing system |

Sample results are stored in `single_thread/` and `multi_thread/`.

## Task 1 – Browser automation

`captcha_solver.py` launches a persistent Chromium context, simulates natural mouse movement and scrolling, submits the test form and saves the returned JSON.

Findings (full write-up in `Task1QA_AHMAD.pdf`):
- Headed mode scored consistently higher than headless mode.
- A persistent browser profile (cookies and session data) improved results across runs.
- Parallel runs (`multi_launcher.py`) lowered scores and caused timeouts beyond about 5 instances, due to resource contention.

## Task 2 – FastAPI service

`main.py` exposes an asynchronous job API:

- `POST /recaptcha/in` creates a task and returns a `taskId`
- `GET /recaptcha/res?taskId=...` returns `PROCESSING`, `READY` (with the result) or `ERROR`

`client.py` shows the submit-then-poll flow.

```bash
uvicorn main:app --reload
python client.py
```

## Task 3 – Image recognition

`task_3.py` finds the visible challenge images, reads the digits in each one with Microsoft's TrOCR model (`microsoft/trocr-base-printed`, via Hugging Face Transformers), and matches them against the target number in the question. A recording of a run is in `task_3_record.mp4`.

## Task 4 – Scaling architecture

`task_4_diagram.png` shows how the pieces fit into a production pipeline:

API → main queue (Celery + RabbitMQ/Redis) → workers → retry queue for failed jobs → dead-letter queue after repeated failures

Combined, these parts form a single engine with retries, worker isolation to avoid crashes, and proxy rotation.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # add your proxy credentials if you use one
python captcha_solver.py
```
