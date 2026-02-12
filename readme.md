task1: traightforward for me as it aims to imitate human and get higher score
captcha_solver.py
multi_launcher.py


task2: expose the captcha solution to t he world using api(get/post) done by fastapi
client.py
main.py
task3: i have used HF model to detect the numbers inside the images, also make matching between captcha question and the images. i know it is not exactly what is requested but i want to 
take the task further to solve images
task_3.py
task_3_record.mp4
task4:shortest and most concise by using diagram[celery + rabbitmq or redis] get the jobs by the api -> send them to the main queues -> failed job -> failed queue -> keep failing -> letter queue
task_4_diagram.png

so i belive these tasks merged together can create captcha-fighter engine with retries, clusters to avoid crashing, proxy to avoid ip baning, ...etc
