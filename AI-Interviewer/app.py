import streamlit as st
import pdfplumber
import json
import os
import random

from ai.evaluator import evaluate_answer
from interview.report import generate_report

QUESTIONS_FOLDER = "questions"

# -----------------------------
# Session State Initialization
# -----------------------------
if "questions" not in st.session_state:
    st.session_state.questions = []

if "index" not in st.session_state:
    st.session_state.index = 0

if "results" not in st.session_state:
    st.session_state.results = []

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "current_result" not in st.session_state:
    st.session_state.current_result = None

if "selected_skill" not in st.session_state:
    st.session_state.selected_skill = ""

if "difficulty" not in st.session_state:
    st.session_state.difficulty = ""
    
if "skip_count" not in st.session_state:
    st.session_state.skip_count = 0


# -----------------------------
# Resume Parsing
# -----------------------------
def extract_resume_text(file):
    text = ""

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text

    return text.lower()


def extract_skills(text):

    skills_db = [
        "python","java","c","cpp","c++",
        "javascript","typescript",
        "html","css",
        "react","angular","vue",
        "node.js","django","flask","spring",
        "sql","mysql","postgresql","mongodb",
        "numpy","pandas","matplotlib",
        "tensorflow","pytorch","scikit-learn",
        "machine learning","deep learning",
        "aws","azure","docker","kubernetes",
        "git","linux","opencv"
    ]

    detected = []

    for skill in skills_db:
        if skill.lower() in text:
            detected.append(skill)

    return detected


# -----------------------------
# Load Questions
# -----------------------------
def load_questions(skill, difficulty):

    path = os.path.join(
        QUESTIONS_FOLDER,
        skill.lower() + ".json"
    )

    if not os.path.exists(path):
        return []

    with open(path, "r") as f:
        data = json.load(f)

    for level in data["questions"]:

        if level["difficulty"].lower() == difficulty.lower():

            questions = level["questions"]

            random.shuffle(questions)

            return questions[:10]

    return []


# -----------------------------
# UI
# -----------------------------
st.title("🤖 AI Resume Interviewer")

uploaded_file = st.file_uploader(
    "Upload Resume (PDF)",
    type=["pdf"]
)

if uploaded_file:

    resume_text = extract_resume_text(uploaded_file)

    skills = extract_skills(resume_text)

    if len(skills) == 0:
        st.error("No supported skills found in resume.")
        st.stop()

    selected_skill = st.selectbox(
        "Select Skill",
        skills
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy","Medium","Hard"]
    )

    # Reset interview when skill changes
    if (
        st.session_state.selected_skill != selected_skill
        or
        st.session_state.difficulty != difficulty
    ):

        st.session_state.selected_skill = selected_skill
        st.session_state.difficulty = difficulty

        st.session_state.questions = load_questions(
            selected_skill,
            difficulty
        )

        st.session_state.index = 0
        st.session_state.results = []
        st.session_state.submitted = False
        st.session_state.current_result = None

    questions = st.session_state.questions

    if len(questions) == 0:
        st.error("No questions available.")
        st.stop()

    # -----------------------------
    # Interview Finished
    # -----------------------------
    if st.session_state.index >= len(questions):

        st.success("🎉 Interview Completed")

        report = generate_report(
            st.session_state.results
        )

        st.header("Overall Performance")

        st.write(report["overall_performance"])

        st.subheader("Strengths")
        st.write(report["strengths"])

        st.subheader("Weaknesses")
        st.write(report["weaknesses"])

        st.subheader("Recommended Topics")
        st.write(report["recommended_topics"])

        st.subheader("Hiring Recommendation")
        st.write(report["hiring_recommendation"])

        st.stop()

    # -----------------------------
    # Current Question
    # -----------------------------
    current_question = questions[
        st.session_state.index
    ]

    st.subheader(
        f"Question {st.session_state.index+1} / {len(questions)}"
    )

    st.write(current_question)

    answer = st.text_area(
        "Your Answer",
        key=f"answer_{st.session_state.index}"
    )
    
    if st.session_state.skip_count < 2:

        if st.button("Skip Question"):

            st.session_state.results.append({
                "question": current_question,
                "answer": "Skipped",
                "score": 0,
                "feedback": "Question Skipped",
                "strengths": "-",
                "improvements": "-"
        })

            st.session_state.skip_count += 1
            st.session_state.index += 1
            st.session_state.submitted = False
            st.session_state.current_result = None

            st.rerun()

    else:
        st.warning("Maximum skip limit reached.")

    # -----------------------------
    # Submit Answer
    # -----------------------------
    if (
        not st.session_state.submitted
        and
        st.button("Submit Answer")
    ):

        if answer.strip() == "":

            st.warning("Please enter your answer.")

        else:

            result = evaluate_answer(
                current_question,
                answer
            )

            st.session_state.current_result = result

            st.session_state.results.append({

                "question": current_question,

                "answer": answer,

                "score": result["score"],

                "feedback": result["feedback"],

                "strengths": result["strengths"],

                "improvements": result["improvements"]

            })

            st.session_state.submitted = True

            st.rerun()

    # -----------------------------
    # Show Evaluation
    # -----------------------------
    if st.session_state.submitted:

        result = st.session_state.current_result

        st.divider()

        st.subheader("AI Evaluation")

        st.metric("Score", result["score"])

        st.success(result["feedback"])

        st.info(result["strengths"])

        st.warning(result["improvements"])

        if st.button("Next Question"):

            st.session_state.index += 1

            st.session_state.submitted = False

            st.session_state.current_result = None

            st.rerun()