

from dotenv import load_dotenv
from google import genai

import streamlit as st
from pypdf import PdfReader
import hashlib
import json

# Load environment variables
load_dotenv()
client = genai.Client()

# Page Settings
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="📚",
    layout="wide"
)

# Store generated results
if "summary" not in st.session_state:
    st.session_state.summary = ""

if "quiz" not in st.session_state:
    st.session_state.quiz = ""

if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = []

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False


if "flashcards" not in st.session_state:
    st.session_state.flashcards = ""

if "answer" not in st.session_state:
    st.session_state.answer = ""

if "pdf_hash" not in st.session_state:
    st.session_state.pdf_hash = ""


# Header
st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #667eea, #764ba2);
        padding: 35px;
        border-radius: 15px;
        text-align: center;
        color: white;
    ">
        <h1>📚 AI Study Buddy</h1>
        <p>Your Personal AI Learning Assistant</p>
        <p>Learn Smarter • Study Better • Achieve More</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")

# Sidebar Navigation
st.sidebar.title("📚 Study Menu")

menu = st.sidebar.radio(
    "Choose a Feature:",
    [
        "🏠 Home",
        "📝 Summary",
        "🧠 MCQ Quiz",
        "📚 Flashcards",
        "💬 Ask AI"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("✨ Learn Smarter • Study Better")

# PDF Upload
st.header("📄 Upload Your Study Notes")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)

pdf_text = ""

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()
    current_pdf_hash = hashlib.md5(pdf_bytes).hexdigest()

    # Clear old results when a different PDF is uploaded
    if st.session_state.pdf_hash != current_pdf_hash:

        st.session_state.summary = ""
        st.session_state.quiz = ""
        st.session_state.flashcards = ""
        st.session_state.answer = ""
        st.session_state.quiz_data = []
        st.session_state.quiz_submitted = False
        
        
        st.session_state.pdf_hash = current_pdf_hash

    try:
        pdf_reader = PdfReader(uploaded_file)

        for page in pdf_reader.pages:
            pdf_text += page.extract_text() or ""

        if pdf_text.strip():
            st.success("PDF uploaded successfully! 🎉")
        else:
            st.warning("No readable text found in this PDF.")

    except Exception as e:
        st.error(f"Error reading PDF: {e}")


# Home
if menu == "🏠 Home":

    st.subheader("🏠 Welcome to AI Study Buddy!")

    st.write(
        "Upload your study notes and use AI "
        "to summarize, create quizzes, make flashcards "
        "and ask questions."
    )

    if pdf_text.strip():
        st.info("Your PDF is ready! Select a feature from the sidebar.")


# Summary
elif menu == "📝 Summary":

    st.subheader("✨ Generate AI Summary")

    if st.button("Generate Summary"):

        if pdf_text.strip():

            with st.spinner("Gemini is generating your summary..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=f"""
                        Summarize these study notes in simple English.
                        Use clear headings and bullet points.

                        Study Notes:
                        {pdf_text}
                        """
                    )

                    st.session_state.summary = response.text or ""
                    st.success("Summary saved successfully! 🎉")

                except Exception as e:
                    st.error(f"Error generating summary: {e}")

        else:
            st.warning("Please upload a readable PDF first.")

    if st.session_state.summary:
        st.subheader("📝 AI Generated Summary")
        st.write(st.session_state.summary)


# MCQ Quiz
elif menu == "🧠 MCQ Quiz":

    st.subheader("🧠 Generate MCQ Quiz")

    if st.button("Generate MCQs"):

        if pdf_text.strip():

            with st.spinner("Creating your quiz..."):

                try:
                    quiz_response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=f"""
                        Create 5 multiple choice questions
                        from these study notes.

                        Each question must have:
                        - 4 options (A, B, C, D)
                        - One correct answer
                        - A short explanation

                        Only use information from these notes:

                        {pdf_text}
                        """
                    )

                    st.session_state.quiz = quiz_response.text or ""
                    st.success("Quiz saved successfully! 🎉")

                except Exception as e:
                    st.error(f"Error generating quiz: {e}")

        else:
            st.warning("Please upload a readable PDF first.")

    if st.session_state.quiz:
        st.subheader("🎓 Your AI Generated Quiz")
        st.write(st.session_state.quiz)


# Flashcards
elif menu == "📚 Flashcards":

    st.subheader("🃏 Generate Flashcards")

    if st.button("Create Flashcards"):

        if pdf_text.strip():

            with st.spinner("Creating your flashcards..."):

                try:
                    flashcard_response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=f"""
                        Create 5 important flashcards
                        from these study notes.

                        Each flashcard must contain:
                        Question:
                        Answer:

                        Use simple English.

                        Study Notes:
                        {pdf_text}
                        """
                    )

                    st.session_state.flashcards = flashcard_response.text or ""
                    st.success("Flashcards saved successfully! 🎉")

                except Exception as e:
                    st.error(f"Error generating flashcards: {e}")

        else:
            st.warning("Please upload a readable PDF first.")

    if st.session_state.flashcards:
        st.subheader("🎴 Your AI Flashcards")
        st.write(st.session_state.flashcards)


# Ask AI
elif menu == "💬 Ask AI":

    st.subheader("🤖 Ask AI About Your Notes")

    user_question = st.text_input(
        "Ask anything from your uploaded PDF:"
    )

    if st.button("Ask Gemini"):

        if pdf_text.strip() and user_question.strip():

            with st.spinner("Gemini is thinking..."):

                try:
                    chat_response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=f"""
                        Answer the question using only
                        the information in these study notes.

                        If the answer is not available,
                        say "This information is not
                        available in the uploaded notes."

                        Study Notes:
                        {pdf_text}

                        Question:
                        {user_question}
                        """
                    )

                    st.session_state.answer = chat_response.text or ""
                    st.success("Answer generated successfully! 🎉")

                except Exception as e:
                    st.error(f"Error getting answer: {e}")

        else:
            st.warning("Please upload a readable PDF and enter a question.")

    if st.session_state.answer:
        st.subheader("💬 AI Answer")
        st.write(st.session_state.answer)
