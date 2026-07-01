import streamlit as st

st.title("AI Interviewer")
from evaluator import evaluate_answer

result = evaluate_answer(question, answer)

st.session_state.results.append(result)


st.write("Score:", result["score"])

st.success(result["feedback"])

st.info("Strengths")
st.write(result["strengths"])

st.warning("Improvements")
st.write(result["improvements"])



from report import generate_report

report = generate_report(st.session_state.results)

st.header("Interview Report")

st.write(report["overall_performance"])
st.write(report["strengths"])
st.write(report["weaknesses"])
st.write(report["recommended_topics"])
st.write(report["hiring_recommendation"])