import streamlit as st
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from prompt_helper import build_prompt

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI Personalized Learning Path Generator",
    page_icon="🎯",
    layout="wide"
)

# -----------------------------
# Paths and Environment
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)
api_key = os.getenv("GEMINI_API_KEY")

# -----------------------------
# Gemini Client
# -----------------------------
client = None
if api_key:
    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        st.error(f"Error initializing Gemini client: {e}")

# -----------------------------
# Load Role Data
# -----------------------------
try:
    with open(BASE_DIR / "roles_data.json", "r", encoding="utf-8") as f:
        roles_data = json.load(f)
except Exception as e:
    st.error(f"Error loading roles_data.json: {e}")
    st.stop()

# -----------------------------
# Helper Function for Gemini
# -----------------------------
def generate_ai_response(client, prompt: str):
    models_to_try = [
        "gemini-2.5-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro"
    ]

    last_error = None

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )

            if hasattr(response, "text") and response.text:
                return response.text, model_name

            response_as_string = str(response).strip()
            if response_as_string:
                return response_as_string, model_name

        except Exception as e:
            last_error = e
            continue

    raise Exception(f"All Gemini model attempts failed. Last error: {last_error}")

# -----------------------------
# Custom Styling
# -----------------------------
background_image = "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1600&q=80"

st.markdown(
    f"""
    <style>
    .stApp {{
        background: linear-gradient(rgba(10, 15, 30, 0.75), rgba(10, 15, 30, 0.82)),
                    url("{background_image}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    .main-container {{
        background: rgba(255, 255, 255, 0.10);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 24px;
        padding: 28px;
        margin-top: 10px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.25);
    }}

    .hero-title {{
        font-size: 52px;
        font-weight: 800;
        color: white;
        margin-bottom: 8px;
        line-height: 1.15;
    }}

    .hero-subtitle {{
        font-size: 18px;
        color: #e5e7eb;
        margin-bottom: 10px;
    }}

    .section-title {{
        font-size: 28px;
        font-weight: 700;
        color: white;
        margin-top: 10px;
        margin-bottom: 16px;
    }}

    .info-card {{
        background: rgba(255,255,255,0.14);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 18px;
        padding: 20px;
        color: white;
        margin-bottom: 16px;
    }}

    .course-card {{
        background: rgba(255,255,255,0.16);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 18px;
        padding: 18px;
        color: white;
        margin-bottom: 14px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }}

    .course-title {{
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 8px;
        color: #ffffff;
    }}

    .course-text {{
        font-size: 16px;
        color: #f3f4f6;
    }}

    .roadmap-box {{
        background: rgba(255,255,255,0.16);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 20px;
        padding: 24px;
        color: white;
        line-height: 1.8;
        font-size: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }}

    div[data-testid="stTextInput"] label,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stNumberInput"] label {{
        color: white !important;
        font-weight: 600;
    }}

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input {{
        background-color: rgba(255,255,255,0.92) !important;
        border-radius: 12px !important;
    }}

    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background-color: rgba(255,255,255,0.92) !important;
        border-radius: 12px !important;
    }}

    .stButton > button {{
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 14px;
        font-size: 18px;
        font-weight: 700;
        padding: 12px 20px;
        box-shadow: 0 6px 20px rgba(99,102,241,0.35);
    }}

    .stButton > button:hover {{
        background: linear-gradient(90deg, #4f46e5, #7c3aed);
        color: white;
    }}

    div[data-testid="stAlert"] {{
        border-radius: 14px;
    }}

    .white-text {{
        color: white !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Header
# -----------------------------
st.markdown(
    """
    <div class="main-container">
        <div class="hero-title">🎯 AI Personalized Learning Path Generator</div>
        <div class="hero-subtitle">
            Build a personalized roadmap based on your current skills, career goal,
            available study time, and preferred duration.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Input Section
# -----------------------------
st.markdown('<div class="section-title">📥 Enter Your Details</div>', unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="main-container">', unsafe_allow_html=True)

    col_left, col_right = st.columns([2, 1])

    with col_left:
        name = st.text_input("Enter your name")
        current_skills = st.text_input(
            "Enter your current skills (comma separated)",
            placeholder="Example: Python, SQL, Excel"
        )
        goal = st.selectbox("Select your career goal", list(roles_data.keys()))

    with col_right:
        weekly_hours = st.number_input(
            "Study hours per week",
            min_value=1,
            max_value=50,
            value=8
        )

        duration = st.selectbox(
            "Preferred duration",
            ["1 Month", "2 Months", "3 Months", "6 Months"]
        )

        st.write("")
        generate = st.button("🚀 Generate Learning Path", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# Main Flow
# -----------------------------
if generate:
    if not current_skills.strip():
        st.error("⚠️ Please enter your current skills.")
        st.stop()

    if not api_key:
        st.error("⚠️ Gemini API key not found. Please check your .env file.")
        st.stop()

    if not client:
        st.error("⚠️ Gemini client could not be initialized.")
        st.stop()

    # Read and process input
    user_skills = [skill.strip() for skill in current_skills.split(",") if skill.strip()]

    # Fetch role data
    required_skills = roles_data[goal]["required_skills"]
    courses_data = roles_data[goal]["courses"]

    # Find missing skills
    missing_skills = [skill for skill in required_skills if skill not in user_skills]

    # -----------------------------
    # Learner Profile
    # -----------------------------
    st.markdown('<div class="section-title">👤 Learner Profile</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="info-card">
            <b>Name:</b> {name if name else "Student"}<br><br>
            <b>Career Goal:</b> {goal}<br><br>
            <b>Current Skills:</b> {", ".join(user_skills) if user_skills else "None"}<br><br>
            <b>Study Hours / Week:</b> {weekly_hours}<br><br>
            <b>Preferred Duration:</b> {duration}
        </div>
    """, unsafe_allow_html=True)

    # -----------------------------
    # Skill Gap Analysis
    # -----------------------------
    st.markdown('<div class="section-title">📊 Skill Gap Analysis</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown(f"""
            <div class="info-card">
                <h4 style="color:white; margin-top:0;">Current Skills</h4>
                {"<br>".join([f"• {skill}" for skill in user_skills])}
            </div>
        """, unsafe_allow_html=True)

    with col_b:
        if missing_skills:
            st.markdown(f"""
                <div class="info-card">
                    <h4 style="color:white; margin-top:0;">Missing Skills</h4>
                    {"<br>".join([f"• {skill}" for skill in missing_skills])}
                </div>
            """, unsafe_allow_html=True)
        else:
            st.success("You already have all the required skills for this goal! 🎉")

    # -----------------------------
    # Recommended Courses
    # -----------------------------
    st.markdown('<div class="section-title">📚 Recommended Courses</div>', unsafe_allow_html=True)

    if missing_skills:
        for skill in missing_skills:
            course = courses_data.get(skill, "Course not available")
            st.markdown(f"""
                <div class="course-card">
                    <div class="course-title">{skill}</div>
                    <div class="course-text">{course}</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.success("No course recommendations needed. You can move to projects and advanced preparation.")

    # -----------------------------
    # Build Prompt
    # -----------------------------
    prompt = build_prompt(
        name=name,
        goal=goal,
        user_skills=user_skills,
        missing_skills=missing_skills,
        weekly_hours=weekly_hours,
        duration=duration
    )

    # -----------------------------
    # AI Output
    # -----------------------------
    st.markdown('<div class="section-title">🤖 AI Generated Learning Path</div>', unsafe_allow_html=True)

    with st.spinner("Generating your personalized roadmap..."):
        try:
            generated_text, used_model = generate_ai_response(client, prompt)

            if generated_text:
                st.caption(f"Generated using: {used_model}")
                st.markdown(f"""
                    <div class="roadmap-box">
                        {generated_text.replace('\n', '<br>')}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("No response generated from Gemini.")

        except Exception as e:
            st.error(f"Error generating AI roadmap: {e}")