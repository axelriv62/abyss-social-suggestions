import time
import requests
import json

CHATBOT_URL = "http://localhost:8000/agent"

questions = [
    "Get comments on post 42",
    "Recommend posts to user 15",
    "Give me user recommendations similar to user 7",
    "What groups should user 20 join?",
    "Find relevant pages for user 5",
]

request_bodies = [{"text": q} for q in questions]

start_time = time.perf_counter()
outputs = [requests.post(CHATBOT_URL, json=data) for data in request_bodies]
end_time = time.perf_counter()

print(f"Run time: {end_time - start_time} seconds")
for i in range(len(questions)):
    print("-----------------------------------------------------------------")
    print(f"Question {i}: {questions[i]}")
    print(f"Response {i}: {json.loads(outputs[i].content)['output']}")
