import os
import streamlit as st
from groq import Groq

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MODEL_NAME = "openai/gpt-oss-120b"

st.set_page_config(page_title="AI Quiz Generator", page_icon="📝", layout="centered")
st.title("AI Quiz Generator")
st.caption(f"Generate custom multiple-choice quizzes powered by Groq ({MODEL_NAME})")


def get_groq_api_key() -> str:
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass

    env_key = os.getenv("GROQ_API_KEY", "")
    if env_key:
        return env_key.strip()

    return st.text_input(
        "Groq API Key",
        type="password",
        help="Add GROQ_API_KEY to Streamlit Secrets or enter it here.",
    ).strip()


api_key = get_groq_api_key()

topic = st.text_input("Quiz Topic", placeholder="e.g., Python Basics, World History, Solar System")
num_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=5)
difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
include_answers = st.checkbox("Include Answer Key & Explanations", value=True)

if st.button("Generate Quiz", type="primary"):
    if not api_key:
        st.error("Please configure GROQ_API_KEY in Streamlit Secrets, your environment, or the input box.")
    elif not topic.strip():
        st.error("Please enter a quiz topic.")
    else:
        client = Groq(api_key=api_key)

        answer_instruction = (
            "At the end, include an 'Answer Key & Explanations' section with the correct option and a brief explanation for each question."
            if include_answers
            else "Do not include answers at the end."
        )

        prompt = (
            f"Create a {difficulty.lower()} multiple-choice quiz with {num_questions} questions "
            f"about '{topic.strip()}'. Each question must have 4 options labeled A, B, C, and D. "
            f"Format the output cleanly in Markdown. {answer_instruction}"
        )

        with st.spinner("Generating your quiz..."):
            try:
                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful teacher who writes clear, accurate multiple-choice quizzes.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.5,
                )
                quiz_markdown = response.choices[0].message.content
                st.markdown("---")
                st.markdown(quiz_markdown)
            except Exception as exc:
                st.error(f"Failed to generate quiz: {exc}")
