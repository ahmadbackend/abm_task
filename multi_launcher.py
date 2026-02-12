import threading
import os
import shutil
import subprocess
import sys

# -----------------------------
# CONFIG
# -----------------------------
THREADS = 3               # how many parallel browsers
RUNS_PER_THREAD = 1        # how many times each thread runs
SCRIPT = "captcha_solver.py"         # <-- your Playwright script name
OUTPUT_DIR = "multi_thread"

# -----------------------------
# SETUP
# -----------------------------
BASE_DIR = os.getcwd()
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"Running {THREADS} threads")
print(f"Results will be stored in: {OUTPUT_DIR}")
print("-" * 50)


def worker(thread_id):
    thread_dir = os.path.join(BASE_DIR, f"thread_{thread_id}")
    os.makedirs(thread_dir, exist_ok=True)

    # Copy the Playwright script into this thread folder
    shutil.copy(SCRIPT, thread_dir)

    print(f"[Thread {thread_id}] Started")

    for run in range(1, RUNS_PER_THREAD + 1):
        print(f"[Thread {thread_id}] Run {run}")

        # Run Playwright inside this isolated folder
        subprocess.run(
            [sys.executable, SCRIPT],
            cwd=thread_dir
        )

        # Move all result files into multi_thread/
        for file in os.listdir(thread_dir):
            if file.startswith("captcha_result__") and file.endswith(".json"):
                src = os.path.join(thread_dir, file)
                dst = os.path.join(OUTPUT_DIR, f"t{thread_id}_{file}")
                shutil.move(src, dst)
                print(f"[Thread {thread_id}] Saved → {dst}")

    print(f"[Thread {thread_id}] Finished")


# -----------------------------
# START THREADS
# -----------------------------
threads = []

for i in range(1, THREADS + 1):
    t = threading.Thread(target=worker, args=(i,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()

print("\nAll threads completed.")
