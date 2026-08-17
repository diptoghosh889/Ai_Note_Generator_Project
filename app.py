import streamlit as st
from PIL import Image

from api_calling import (
    extract_text_from_images,
    note_generator,
    audio_transcription,
    quiz_generator,
    chat_with_ai,
)

from database import (
    init_db,
    register_user,
    authenticate_user,
    get_user,
    update_profile,
)


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="📚",
    layout="wide",
)


# =========================================================
# DATABASE
# =========================================================

init_db()


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "logged_in": False,
    "user_id": None,
    "username": None,

    "page": "Dashboard",

    "notes_text": "",
    "uploaded_images": [],

    "summary": "",
    "audio": None,
    "quiz": "",

    "quiz_score": 0,
    "quiz_total": 0,

    "exam_score": 0,
    "exam_total": 0,

    "chat_messages": [],

    "weak_topics": [],
    "roadmap": "",

    "notes_count": 0,
    "quiz_attempts": 0,
    "exam_attempts": 0,
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #212121;
    }

    section[data-testid="stSidebar"] {
        background-color: #171717;
    }

    .stButton > button {
        border-radius: 8px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# LOGIN PAGE
# =========================================================

def login_page():

    st.title("📚 StudyMate AI")

    st.caption(
        "Your intelligent AI-powered study companion"
    )

    st.divider()

    login_tab, register_tab = st.tabs(
        ["🔐 Login", "📝 Register"]
    )

    # -----------------------------------------------------
    # LOGIN
    # -----------------------------------------------------

    with login_tab:

        st.subheader("Welcome Back")

        username = st.text_input(
            "Username",
            key="login_username",
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password",
        )

        if st.button(
            "Login",
            type="primary",
            use_container_width=True,
        ):

            user = authenticate_user(
                username,
                password,
            )

            if user:

                st.session_state.logged_in = True

                st.session_state.user_id = user["id"]

                st.session_state.username = user["username"]

                st.session_state.page = "Dashboard"

                st.rerun()

            else:

                st.error(
                    "Invalid username or password."
                )

    # -----------------------------------------------------
    # REGISTER
    # -----------------------------------------------------

    with register_tab:

        st.subheader("Create Account")

        name = st.text_input(
            "Full Name",
            key="register_name",
        )

        username = st.text_input(
            "Username",
            key="register_username",
        )

        password = st.text_input(
            "Password",
            type="password",
            key="register_password",
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password",
            key="register_confirm",
        )

        if st.button(
            "Create Account",
            use_container_width=True,
        ):

            if not name or not username or not password:

                st.error(
                    "Please fill in all fields."
                )

            elif password != confirm:

                st.error(
                    "Passwords do not match."
                )

            elif len(password) < 4:

                st.error(
                    "Password must contain at least 4 characters."
                )

            else:

                ok, message = register_user(
                    name,
                    username,
                    password,
                )

                if ok:

                    st.success(
                        message
                        + " You can now login."
                    )

                else:

                    st.error(message)


# =========================================================
# LOGIN CHECK
# =========================================================

if not st.session_state.logged_in:

    login_page()

    st.stop()


# =========================================================
# USER
# =========================================================

user = get_user(
    st.session_state.user_id
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.title("📚 StudyMate AI")

    st.caption(
        f"Welcome, {user['name']}"
    )

    st.divider()

    st.subheader("Navigation")

    # -----------------------------------------------------
    # NAVIGATION BUTTONS
    # -----------------------------------------------------

    navigation = {
        "🏠 Dashboard": "Dashboard",
        "📄 My Notes": "My Notes",
        "🤖 AI Tutor": "AI Tutor",
        "📝 Smart Summary": "Smart Summary",
        "🧠 Practice Quiz": "Practice Quiz",
        "⏱️ Exam Mode": "Exam Mode",
        "📊 My Progress": "My Progress",
        "⚠️ Weak Topics": "Weak Topics",
        "🗺️ Study Roadmap": "Study Roadmap",
        "🔊 Audio Revision": "Audio Revision",
        "👤 Profile": "Profile",
    }

    for label, page_name in navigation.items():

        if st.button(
            label,
            use_container_width=True,
            key=f"nav_{page_name}",
        ):

            st.session_state.page = page_name

            st.rerun()

    st.divider()

    # -----------------------------------------------------
    # LOGOUT
    # -----------------------------------------------------

    if st.button(
        "🚪 Logout",
        use_container_width=True,
    ):

        st.session_state.logged_in = False

        st.session_state.user_id = None

        st.session_state.username = None

        st.rerun()


# =========================================================
# HELPER
# =========================================================

def require_notes():

    if not st.session_state.notes_text:

        st.warning(
            "📄 Please upload your notes first from **My Notes**."
        )

        return False

    return True


# =========================================================
# DASHBOARD
# =========================================================

if st.session_state.page == "Dashboard":

    st.title("🏠 Dashboard")

    st.write(
        f"Hello **{user['name']}** 👋"
    )

    st.write(
        "Welcome to your personalized AI learning space."
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "📄 Notes",
            st.session_state.notes_count,
        )

    with col2:

        st.metric(
            "🧠 Quiz Attempts",
            st.session_state.quiz_attempts,
        )

    with col3:

        st.metric(
            "⏱️ Exams",
            st.session_state.exam_attempts,
        )

    with col4:

        st.metric(
            "🏆 Quiz Score",
            f"{st.session_state.quiz_score}%",
        )

    st.divider()

    st.subheader(
        "🚀 Start Learning"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "📄 Upload Notes",
            use_container_width=True,
        ):

            st.session_state.page = "My Notes"

            st.rerun()

    with col2:

        if st.button(
            "🤖 Ask AI Tutor",
            use_container_width=True,
        ):

            st.session_state.page = "AI Tutor"

            st.rerun()

    with col3:

        if st.button(
            "🧠 Practice Quiz",
            use_container_width=True,
        ):

            st.session_state.page = "Practice Quiz"

            st.rerun()

    st.divider()

    st.subheader(
        "💡 AI Study Features"
    )

    st.info(
        """
        📄 Upload notes  
        🤖 Ask questions like ChatGPT  
        📝 Generate smart summaries  
        🧠 Practice adaptive quizzes  
        ⏱️ Take exams  
        📊 Track your performance  
        ⚠️ Find weak topics  
        🗺️ Generate study roadmap  
        🔊 Listen to audio revision
        """
    )


# =========================================================
# MY NOTES
# =========================================================

elif st.session_state.page == "My Notes":

    st.title("📄 My Notes")

    st.write(
        "Upload up to 3 images of your study notes."
    )

    images = st.file_uploader(
        "Upload Note Images",
        type=[
            "jpg",
            "jpeg",
            "png",
        ],
        accept_multiple_files=True,
    )

    if len(images) > 3:

        st.error(
            "Maximum 3 images are allowed."
        )

    elif images:

        st.subheader(
            "Uploaded Notes"
        )

        cols = st.columns(
            len(images)
        )

        pil_images = []

        for i, uploaded_file in enumerate(images):

            image = Image.open(
                uploaded_file
            ).convert("RGB")

            pil_images.append(image)

            with cols[i]:

                st.image(
                    image,
                    caption=f"Note {i + 1}",
                    use_container_width=True,
                )

        if st.button(
            "🔍 Analyze My Notes",
            type="primary",
            use_container_width=True,
        ):

            try:

                with st.spinner(
                    "AI is reading your notes..."
                ):

                    text = extract_text_from_images(
                        pil_images
                    )

                st.session_state.notes_text = text

                st.session_state.uploaded_images = pil_images

                st.session_state.notes_count = len(
                    pil_images
                )

                st.success(
                    "Notes analyzed successfully!"
                )

                st.rerun()

            except Exception as e:

                st.error(
                    "Could not analyze notes."
                )

                st.exception(e)

    if st.session_state.notes_text:

        st.divider()

        st.subheader(
            "📖 Extracted Notes"
        )

        st.text_area(
            "Your note text",
            st.session_state.notes_text,
            height=300,
        )


# =========================================================
# AI TUTOR
# =========================================================

elif st.session_state.page == "AI Tutor":

    st.title("🤖 AI Tutor")

    st.caption(
        "Ask questions naturally, just like ChatGPT."
    )

    if st.session_state.notes_text:

        st.success(
            "📄 Your uploaded notes are available as context."
        )

    # -----------------------------------------------------
    # OLD CHAT
    # -----------------------------------------------------

    for message in st.session_state.chat_messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

    question = st.chat_input(
        "Ask anything..."
    )

    if question:

        st.session_state.chat_messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "🤖 Thinking..."
            ):

                try:

                    answer = chat_with_ai(
                        question,
                        st.session_state.notes_text,
                    )

                    st.markdown(answer)

                    st.session_state.chat_messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                        }
                    )

                except Exception as e:

                    st.error(
                        "AI could not answer your question."
                    )

                    st.exception(e)


# =========================================================
# SMART SUMMARY
# =========================================================

elif st.session_state.page == "Smart Summary":

    st.title("📝 Smart Summary")

    if not require_notes():

        st.stop()

    if st.button(
        "✨ Generate Smart Summary",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "🤖 AI is creating your summary..."
        ):

            try:

                summary = note_generator(
                    st.session_state.notes_text
                )

                st.session_state.summary = summary

            except Exception as e:

                st.error(
                    "Summary generation failed."
                )

                st.exception(e)

    if st.session_state.summary:

        st.divider()

        st.subheader(
            "📚 Your Smart Summary"
        )

        st.markdown(
            st.session_state.summary
        )


# =========================================================
# PRACTICE QUIZ
# =========================================================

elif st.session_state.page == "Practice Quiz":

    st.title("🧠 Practice Quiz")

    if not require_notes():

        st.stop()

    difficulty = st.selectbox(
        "Choose Difficulty",
        [
            "Easy",
            "Medium",
            "Hard",
        ],
    )

    if st.button(
        "🚀 Generate Quiz",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "🧠 AI is creating your quiz..."
        ):

            try:

                quiz = quiz_generator(
                    st.session_state.notes_text,
                    difficulty,
                )

                st.session_state.quiz = quiz

                st.session_state.quiz_attempts += 1

            except Exception as e:

                st.error(
                    "Quiz generation failed."
                )

                st.exception(e)

    if st.session_state.quiz:

        st.divider()

        st.markdown(
            st.session_state.quiz
        )

        st.info(
            "💡 Read the answers carefully and use the mistakes to identify weak topics."
        )


# =========================================================
# EXAM MODE
# =========================================================

elif st.session_state.page == "Exam Mode":

    st.title("⏱️ Exam Mode")

    if not require_notes():

        st.stop()

    st.write(
        "Test yourself using your uploaded notes."
    )

    number_questions = st.slider(
        "Number of Questions",
        5,
        20,
        10,
    )

    exam_difficulty = st.selectbox(
        "Exam Difficulty",
        [
            "Easy",
            "Medium",
            "Hard",
        ],
    )

    if st.button(
        "🚀 Start Exam",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Preparing your exam..."
        ):

            try:

                exam = quiz_generator(
                    st.session_state.notes_text,
                    exam_difficulty,
                )

                st.session_state.quiz = exam

                st.session_state.exam_attempts += 1

            except Exception as e:

                st.error(
                    "Exam generation failed."
                )

                st.exception(e)

    if st.session_state.quiz:

        st.divider()

        st.subheader(
            f"📝 {exam_difficulty} Exam"
        )

        st.markdown(
            st.session_state.quiz
        )

        st.info(
            f"Your exam contains approximately {number_questions} questions."
        )


# =========================================================
# MY PROGRESS
# =========================================================

elif st.session_state.page == "My Progress":

    st.title("📊 My Progress")

    st.subheader(
        "Learning Statistics"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Notes Uploaded",
            st.session_state.notes_count,
        )

    with col2:

        st.metric(
            "Quiz Attempts",
            st.session_state.quiz_attempts,
        )

    with col3:

        st.metric(
            "Exam Attempts",
            st.session_state.exam_attempts,
        )

    st.divider()

    st.subheader(
        "🎯 Learning Status"
    )

    if st.session_state.quiz_attempts == 0:

        st.info(
            "Take your first quiz to start tracking your learning progress."
        )

    else:

        progress = (
            st.session_state.quiz_score
            / 100
        )

        st.progress(
            min(progress, 1.0)
        )

        st.write(
            f"Current Quiz Performance: "
            f"{st.session_state.quiz_score}%"
        )


# =========================================================
# WEAK TOPICS
# =========================================================

elif st.session_state.page == "Weak Topics":

    st.title("⚠️ Weak Topics")

    if not require_notes():

        st.stop()

    st.write(
        "AI will identify topics that need more practice."
    )

    if st.button(
        "🔍 Analyze Weak Topics",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "🤖 AI is analyzing your notes..."
        ):

            try:

                prompt = """
Analyze the following study notes.

Identify 5 topics that a beginner student
is most likely to find difficult.

Return only a numbered list.

For each topic:
1. Topic name
2. Why it may be difficult
3. What the student should practice

NOTES:

""" + st.session_state.notes_text

                result = chat_with_ai(
                    prompt
                )

                st.session_state.weak_topics = [
                    result
                ]

            except Exception as e:

                st.error(
                    "Weak topic analysis failed."
                )

                st.exception(e)

    if st.session_state.weak_topics:

        st.divider()

        st.markdown(
            st.session_state.weak_topics[0]
        )


# =========================================================
# STUDY ROADMAP
# =========================================================

elif st.session_state.page == "Study Roadmap":

    st.title("🗺️ Study Roadmap")

    if not require_notes():

        st.stop()

    st.write(
        "AI will create a learning sequence from your notes."
    )

    if st.button(
        "🗺️ Generate Study Roadmap",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "AI is creating your roadmap..."
        ):

            try:

                prompt = """
Create a structured study roadmap from these notes.

Requirements:

1. Identify the main topics.
2. Arrange them from beginner to advanced.
3. Explain what should be studied first.
4. Mention prerequisites.
5. Add a short goal for each topic.

Use this format:

# Study Roadmap

## Step 1
Topic:
Goal:

## Step 2
Topic:
Goal:

Continue until all important topics are covered.

NOTES:

""" + st.session_state.notes_text

                roadmap = chat_with_ai(
                    prompt
                )

                st.session_state.roadmap = roadmap

            except Exception as e:

                st.error(
                    "Roadmap generation failed."
                )

                st.exception(e)

    if st.session_state.roadmap:

        st.divider()

        st.markdown(
            st.session_state.roadmap
        )


# =========================================================
# AUDIO REVISION
# =========================================================

elif st.session_state.page == "Audio Revision":

    st.title("🔊 Audio Revision")

    if not require_notes():

        st.stop()

    st.write(
        "Generate an audio version of your study summary."
    )

    if not st.session_state.summary:

        if st.button(
            "📝 Generate Summary First",
            type="primary",
            use_container_width=True,
        ):

            with st.spinner(
                "Creating summary..."
            ):

                try:

                    st.session_state.summary = (
                        note_generator(
                            st.session_state.notes_text
                        )
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        "Could not generate summary."
                    )

                    st.exception(e)

    if st.session_state.summary:

        st.subheader(
            "📝 Summary"
        )

        st.markdown(
            st.session_state.summary
        )

        st.divider()

        if st.button(
            "🎧 Generate Audio",
            type="primary",
            use_container_width=True,
        ):

            with st.spinner(
                "🎧 Generating audio..."
            ):

                try:

                    audio = audio_transcription(
                        st.session_state.summary
                    )

                    st.session_state.audio = audio

                except Exception as e:

                    st.error(
                        "Audio generation failed."
                    )

                    st.exception(e)

        if st.session_state.audio:

            st.subheader(
                "▶️ Listen to Revision"
            )

            st.audio(
                st.session_state.audio,
                format="audio/mp3",
            )


# =========================================================
# PROFILE
# =========================================================

elif st.session_state.page == "Profile":

    st.title("👤 Profile")

    st.write(
        "Manage your account."
    )

    name = st.text_input(
        "Full Name",
        value=user["name"],
    )

    email = st.text_input(
        "Email",
        value=user["email"] or "",
    )

    st.text_input(
        "Username",
        value=user["username"],
        disabled=True,
    )

    if st.button(
        "💾 Update Profile",
        type="primary",
    ):

        update_profile(
            st.session_state.user_id,
            name,
            email,
        )

        st.success(
            "Profile updated successfully."
        )

        st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "📚 StudyMate AI — Intelligent Personalized Learning Companion"
)