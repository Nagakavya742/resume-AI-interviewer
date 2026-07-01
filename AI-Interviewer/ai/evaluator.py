import json
from config import model

def evaluate_answer(question, answer):

    prompt = f"""
You are an experienced technical interviewer at Google.

Question:
{question}

Candidate Answer:
{answer}

Evaluate the answer using these criteria:

1. Technical correctness (5 marks)
2. Completeness (2 marks)
3. Clarity (2 marks)
4. Practical example (1 mark)

Return ONLY valid JSON in this exact format:

{{
    "score": 9,
    "feedback": "Excellent answer",
    "strengths": "Correct explanation with good example",
    "improvements": "Mention edge cases and time complexity"
}}

Do not return any explanation or markdown.
"""

    response = model.generate_content(prompt)

    text = response.text.strip()

    # Remove ```json ... ``` if Gemini returns it
    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        return {
            "score": 0,
            "feedback": "Unable to evaluate the answer.",
            "strengths": "",
            "improvements": "Please try again."
        }

    return {
        "question": question,
        "answer": answer,
        "score": result["score"],
        "feedback": result["feedback"],
        "strengths": result["strengths"],
        "improvements": result["improvements"]
    }