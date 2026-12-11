import os
import streamlit as st
from fastapi import HTTPException
from workoutplanner import WorkoutPlanGenerator, promptBuilder   

APP_NAME = "FIT Plan Generator (AI)"
COMPANY_NAME = "FIT AS FIDDLE"
GOALS = ["Weight Loss", "Muscle Gain", "Endurance", "Flexibility"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
EQUIPMENT = ["No Equipment", "Basic Equipment", "Full Gym Access"]
GOAL_ICONS = {"Weight Loss": "🔥", "Muscle Gain": "💪", "Endurance": "🏃", "Flexibility": "🧘"}

st.set_page_config(page_title=APP_NAME, page_icon="🏋️", layout="wide")

st.markdown(
    """
    <style>
    #MainMenu, footer {visibility: hidden;}
    .block-container {padding-top: 1.5rem; padding-bottom: 6rem;}

    .app-header {
        background: linear-gradient(120deg, #FF5A36 0%, #FF8A3D 55%, #FFB347 100%);
        border-radius: 18px; padding: 1.6rem 2rem; color: #fff;
        box-shadow: 0 8px 24px rgba(255, 90, 54, 0.25); margin-bottom: 1.5rem;
    }
    .app-header h1 {color: #fff; margin: 0; font-size: 2.1rem; font-weight: 800;}
    .app-header p {margin: .35rem 0 0; opacity: .92; font-size: 1.02rem;}

    [data-testid="stSidebar"] {background: #1F2333;}
    [data-testid="stSidebar"] * {color: #EDEFF7;}
    [data-testid="stSidebar"] textarea {
        background: #2A2F45 !important; border-color: #3A4060 !important;
    }

    /* Select boxes: white field with dark, bold text so the chosen value is easy to read.
       Covers both the newer (react-aria) and older (baseweb) Streamlit selectbox markup. */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #FFFFFF !important; border: 1px solid #FF8A3D !important; border-radius: 10px !important;
    }
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] *,
    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #1F2333 !important; -webkit-text-fill-color: #1F2333 !important;
        font-weight: 600; opacity: 1 !important;
    }
    [data-testid="stSidebar"] [data-testid="stSelectbox"] svg,
    [data-testid="stSidebar"] [data-baseweb="select"] svg {fill: #1F2333 !important;}

    /* Dropdown list: white background, dark text, selected/hovered row highlighted */
    [data-testid="stSelectboxVirtualDropdown"],
    [data-testid="stSelectboxVirtualDropdown"] [role="listbox"],
    [data-baseweb="popover"] ul {background: #FFFFFF !important;}
    [role="listbox"] [role="option"],
    [role="listbox"] [role="option"] * {
        color: #1F2333 !important; -webkit-text-fill-color: #1F2333 !important;
    }
    [role="listbox"] [role="option"][data-focused="true"],
    [role="listbox"] [role="option"]:hover {background: #FFF1EB !important;}
    [role="listbox"] [role="option"][aria-selected="true"] {background: #FFD9CC !important; font-weight: 700;}
    
    [data-testid="stSidebar"] .form_submit_button > form_submit_button {
        width: 100%; background: linear-gradient(120deg, #FF5A36, #FF8A3D);
        color: #fff; border: none; border-radius: 12px; padding: .7rem 1rem;
        font-weight: 700; font-size: 1.02rem; transition: transform .1s ease;
    }
    [data-testid="stSidebar"] .form_submit_button > form_submit_button:hover {transform: translateY(-1px); color: #fff;}

    .chip-row {display: flex; gap: .6rem; flex-wrap: wrap; margin-bottom: 1rem;}
    .chip {
        background: #fff; border: 1px solid #E6E8F0; border-radius: 999px;
        padding: .35rem .9rem; font-size: .92rem; box-shadow: 0 1px 3px rgba(0,0,0,.04);
    }
    .result-card {
        background: #fff; border: 1px solid #E6E8F0; border-radius: 18px;
        padding: 1.6rem 2rem; box-shadow: 0 4px 16px rgba(31, 35, 51, 0.06);
    }
    .placeholder {text-align: center; padding: 3rem 1rem; color: #6B7089;}
    .placeholder .big {font-size: 3.2rem;}

    .app-footer {
        position: fixed; left: 0; right: 0; bottom: 0; z-index: 100;
        background: #1F2333; color: #B9BED3; text-align: center;
        padding: .7rem 1rem; font-size: .85rem;
    }
    .app-footer a {color: #FF8A3D; text-decoration: none;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Header ----------
st.markdown(
    f"""
    <div class="app-header">
        <h1>🏋️ {APP_NAME}</h1>
        <p>Your personalised workout plan, built in seconds. Set your preferences on the left and hit generate.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
try:
    workoutplan = WorkoutPlanGenerator()
    woplan =""
    with st.sidebar:
        st.markdown("## ⚙️ Plan settings")
        with st.form("Workout Plan Generator"):
            workoutplan.fitness_goal = st.selectbox("Select Fitness Goal",GOALS )
            workoutplan.fitness_level = st.selectbox("Select your fitness level", LEVELS)
            workoutplan.equipment_access = st.selectbox("Select your Equipment access", EQUIPMENT)
            workoutplan.available_days = st.slider("Select your available workout days per week", 1, 7, 3)
            workoutplan.specific_preferences = st.text_area(
                "Any specific preferences or restrictions? (Optional)",
                placeholder="e.g. bad knees, 300-minute sessions, prefer yoga, vegetarian...",
                height=120,
            )
            if st.form_submit_button("Generate Workout Plan", type="primary"):
                prompt = promptBuilder().build_prompt(workoutplan)
                woplan =workoutplan.generate_plan(prompt)
except HTTPException as e:
    st.error(f"Error {e.status_code} : {e.detail}")                

with st.container():
        st.markdown(
            f""" <div class="result-card"><p>{woplan}</p></div> """,
            unsafe_allow_html=True,      
        )

        st.markdown(
        
            f"""
             <div class="app-footer">
            &copy; 2024 <a href="https://www.fit-as-fiddle.com" target="_blank">{APP_NAME}</a>. All rights reserved.
         </div>
            """,
        unsafe_allow_html=True,
    )


       

