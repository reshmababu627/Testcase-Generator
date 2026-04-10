import streamlit as st
import requests
from requests.auth import HTTPBasicAuth
from groq import Groq
import pandas as pd
import json

# Page configuration
st.set_page_config(
    page_title="JiraGen AI | Test Automation Suite",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium UI Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background: radial-gradient(circle at top right, #1e1b4b, #0f172a);
    }

    /* Custom Title */
    .main-title {
        color: #ffffff !important;
        font-size: 3.5rem;
        font-weight: 800;
        margin-top: -50px;
        margin-bottom: 0px;
        text-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
    }
    
    .logo-accent {
        color: #ffffff !important; /* Changed to white as requested */
    }

    /* Sidebar Headers */
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Subtitle */
    .subtitle {
        color: #94a3b8;
        font-size: 1.2rem;
        font-weight: 400;
        margin-bottom: 3rem;
        letter-spacing: 0.5px;
    }

    /* Cards */
    .st-emotion-cache-12w0qpk {
        background: rgba(30, 41, 59, 0.5) !important;
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 1rem !important;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.98) !important;
        border-right: 1px solid rgba(129, 140, 248, 0.2);
    }
    
    /* Input Labels Visibility */
    section[data-testid="stSidebar"] label p {
        color: #ffffff !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
    }

    /* Style Text Inputs for Sidebar */
    div[data-testid="stSidebar"] .stTextInput input {
        background-color: rgba(30, 41, 59, 0.8) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
    }

    div[data-testid="stSidebar"] .stTextInput input:focus {
        border-color: #818cf8 !important;
    }

    /* Hide 'Press enter to apply' instructions */
    div[data-testid="stInputInstructions"] {
        display: none !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%) !important;
        color: white !important;
        border: none !important;
        padding: 0.8rem 1.5rem !important;
        border-radius: 0.6rem !important;
        font-weight: 700 !important;
        width: 100%;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 0 20px rgba(79, 70, 229, 0.4);
    }

    /* Story Card */
    .story-card {
        background: rgba(15, 23, 42, 0.7);
        border-left: 4px solid #818cf8;
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# App Content
with st.container():
    st.markdown('<h1 class="main-title">JiraGen <span class="logo-accent">AI</span></h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Intelligent Test Suite & Playwright Script Engine</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🔑 JIRA CONNECTIVITY")
    jira_url = st.text_input("Project URL", placeholder="https://domain.atlassian.net")
    jira_email = st.text_input("Email")
    jira_api_key = st.text_input("API Token", type="password")
    jira_username = st.text_input("Username")
    story_id = st.text_input("Story ID", placeholder="PROJ-123")
    
    st.markdown("---")
    st.markdown("### 🤖 Groq AI")
    groq_api_key = st.text_input("Groq Key", type="password")
    
    fetch_btn = st.button("CONNECT & FETCH")

# Session state
if 'story' not in st.session_state:
    st.session_state.story = None

# Logic: Fetch
if fetch_btn:
    if not all([jira_url, jira_email, jira_api_key, story_id]):
        st.error("Please fill in all connection details.")
    else:
        try:
            with st.spinner("Accessing Jira..."):
                auth = HTTPBasicAuth(jira_email, jira_api_key)
                url = f"{jira_url.rstrip('/')}/rest/api/2/issue/{story_id}"
                res = requests.get(url, auth=auth, headers={"Accept": "application/json"})
                if res.status_code == 200:
                    data = res.json()
                    st.session_state.story = {
                        "id": story_id,
                        "title": data['fields'].get('summary', 'Untitled'),
                        "desc": data['fields'].get('description', 'No description.')
                    }
                    st.toast("Connection established!", icon="✅")
                else:
                    st.error(f"Error {res.status_code}: {res.text}")
        except Exception as e:
            st.error(str(e))

# Workspace
if st.session_state.story:
    st.markdown(f"""
    <div class="story-card">
        <label style="color: #818cf8; font-size: 0.75rem; font-weight: 800; letter-spacing: 1px;">CURRENT STORY: {st.session_state.story['id']}</label>
        <h2 style="margin-top: 5px; color: white;">{st.session_state.story['title']}</h2>
        <p style="color: #cbd5e1; font-size: 0.95rem;">{st.session_state.story['desc']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### ✨ Generate Test Suite")
    col1, col2 = st.columns(2)
    with col1:
        gen_manual = st.button("📝 GENERATE MANUAL TESTCASES")
    with col2:
        gen_script = st.button("🤖 GENERATE PLAYWRIGHT")

    # Action: Manual
    if gen_manual:
        if not groq_api_key:
            st.warning("Groq AI Key is required.")
        else:
            with st.spinner("AI is generating comprehensive test cases..."):
                try:
                    client = Groq(api_key=groq_api_key)
                    prompt = f"""
                    Generate a high-quality set of manual test cases (Positive & Negative) for the story below.
                    Story Title: {st.session_state.story['title']}
                    Story Description: {st.session_state.story['desc']}
                    
                    The response must be a JSON array of objects with these EXACT keys:
                    "Test case ID", "Test Description", "Steps", "Expected Result", "Actual Result", "Priority", "Severity", "Status"
                    
                    Values for Priority should be [High, Medium, Low].
                    Values for Severity should be [Critical, Major, Minor].
                    Values for Status should be leave as [New].
                    Expected Result and Actual Result should be detailed.
                    """
                    completion = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[{"role": "user", "content": prompt}],
                        response_format={"type": "json_object"}
                    )
                    
                    data = json.loads(completion.choices[0].message.content)
                    cases = data.get('test_cases', data)
                    if isinstance(cases, dict): cases = list(cases.values())[0] if len(cases)==1 else cases
                    
                    df = pd.DataFrame(cases)
                    
                    st.markdown("---")
                    st.markdown("### 📋 Manual Test Repository")
                    
                    # Professional Table UI
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Test case ID": st.column_config.TextColumn("ID", width="small"),
                            "Test Description": st.column_config.TextColumn("Description", width="medium"),
                            "Steps": st.column_config.TextColumn("Action Steps", width="large"),
                            "Priority": st.column_config.SelectboxColumn("Priority", options=["High", "Medium", "Low"]),
                            "Severity": st.column_config.SelectboxColumn("Severity", options=["Critical", "Major", "Minor"]),
                            "Status": st.column_config.TextColumn("Status", width="small")
                        }
                    )
                    
                    st.download_button("🔽 DOWNLOAD TEST CAESE (CSV)", df.to_csv(index=False), f"TestCases_{st.session_state.story['id']}.csv", "text/csv")
                except Exception as e:
                    st.error(f"Failed to generate: {str(e)}")

    # Action: Script
    if gen_script:
        if not groq_api_key:
            st.warning("Groq AI Key is required.")
        else:
            with st.spinner("Building Playwright framework..."):
                try:
                    client = Groq(api_key=groq_api_key)
                    completion = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[{"role": "user", "content": f"Generate a modular Python Playwright script for: {st.session_state.story['title']}\n{st.session_state.story['desc']}"}]
                    )
                    st.markdown("---")
                    st.markdown("### 🐍 Automation Script (Playwright/Python)")
                    st.code(completion.choices[0].message.content, language="python")
                except Exception as e:
                    st.error(str(e))
else:
    st.info("👈 Enter Jira credentials in the sidebar and click 'CONNECT & FETCH' to start.")
