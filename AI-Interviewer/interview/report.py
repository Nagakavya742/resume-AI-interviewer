import json
from config import model

def generate_report(results):

    prompt = f"""
These are interview results.

{results}

Generate

1. Overall Performance
2. Strengths
3. Weaknesses
4. Recommended Topics
5. Hiring Recommendation

Return ONLY JSON.

{{
"overall_performance":"",
"strengths":"",
"weaknesses":"",
"recommended_topics":"",
"hiring_recommendation":""
}}
"""

    response = model.generate_content(prompt)

    text = response.text.strip()

    if text.startswith("```"):
        text = text.replace("```json","").replace("```","").strip()

    return json.loads(text)