from interview.questions_loader import load_questions
import random

data = questions("Python")

difficulty = "Easy"

questions = []

for item in data:
    if item["difficulty"] == difficulty:
        questions = item["questions"]

selected = random.sample(questions, 5)

for q in selected:
    print(q)