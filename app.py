import streamlit as st
import google.generativeai as genai
import time
from fpdf import FPDF
import base64
import pandas as pd

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title="AI Fitness Planner Pro",
    page_icon="💪",
    layout="wide"
)

# ---------------- GLASSMORPHISM + APPLE UI CSS ---------------- #
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    color: white;
}

.glass {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    margin-bottom: 25px;
}

.metric-card {
    background: rgba(255,255,255,0.06);
    padding: 20px;
    border-radius: 15px;
    text-align: center;
}

.stButton>button {
    background: white;
    color: black;
    border-radius: 12px;
    height: 3em;
    font-weight: 600;
    border: none;
    transition: 0.3s;
}
.stButton>button:hover {
    transform: scale(1.05);
}

</style>
""", unsafe_allow_html=True)

# ---------------- GEMINI CONFIG ---------------- #
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
except:
    st.error("Missing GEMINI API Key")
    st.stop()

model = genai.GenerativeModel('gemini-2.5-flash')

# ---------------- HEADER ---------------- #
st.markdown('<div class="glass"><h1>💪 AI Fitness Planner Pro</h1><p>Personalized Workout, Nutrition & Analytics Dashboard</p></div>', unsafe_allow_html=True)

# ---------------- SIDEBAR ---------------- #
with st.sidebar:
    st.header("User Profile")

    age = st.number_input("Age", 12, 100, 25)
    weight = st.number_input("Weight (kg)", 30, 200, 70)
    height = st.number_input("Height (cm)", 120, 220, 170)
    fitness_goal = st.selectbox("Fitness Goal", ["Muscle Gain", "Weight Loss", "Maintain", "Endurance"])
    diet = st.text_input("Diet Preference", "Vegetarian")
    budget = st.selectbox("Budget", ["Low", "Medium", "High"])
    generate = st.button("Generate Plan")

# ---------------- METRICS ---------------- #
col1, col2 = st.columns(2)

bmi = round(weight / ((height/100)**2), 2)
calories = 2000

if fitness_goal == "Muscle Gain":
    calories += 300
elif fitness_goal == "Weight Loss":
    calories -= 400

with col1:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("BMI", bmi)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("Daily Calorie Target", f"{calories} kcal")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- TABS ---------------- #
tab1, tab2, tab3 = st.tabs(["🏋️ Workout Plan", "🥗 Meal Plan", "📊 Progress"])

plan_text = ""

if generate:
    with st.spinner("Generating your elite fitness blueprint..."):
        time.sleep(1)

        prompt = f"""
        Act as an expert fitness coach and nutritionist. Your task is to generate a personalized 7-day workout and meal plan.
The plan must be strict and actionable.

User's Information:
- Age: {age} years
- Fitness Goal: {fitness_goal}
- Dietary Preferences/Cultural Food Habits: {diet if diet else 'None specified'}
- Budget Level: {budget}

Workout Plan Requirements:
- Provide a clear, structured 7-day workout plan.
- Each day should include warm-up, main workout, and cool-down.
- Ensure proper muscle group distribution and recovery across the week.
- Focus on workouts requiring minimal equipment and that can be done at home or with basic gym access.
- Clearly specify sets, reps, rest time, and progression guidance.

Meal Plan Requirements:
- Provide a clear, structured 7-day meal plan.
- Include breakfast, lunch, dinner, and 1–2 healthy snacks per day.
- Prioritize accessible, affordable, and local ingredients.
- Incorporate the user's dietary preferences/cultural food habits.
- Ensure the meals support the specified fitness goal.
- Maintain nutritional balance (protein, carbohydrates, and healthy fats).

Shopping List Requirements:
- Provide a consolidated shopping list covering all 7 days.
- Organize the list by category (Proteins, Vegetables, Fruits, Grains, Dairy/Alternatives, Healthy Fats, Spices/Extras).
- Combine duplicate ingredients and provide approximate weekly quantities.
- Ensure the shopping list aligns with the specified budget level.

Output Format:
Provide the plan in a clear, easy-to-read markdown format with headings for each day (Day 1 through Day 7), including separate sections for workout details and meal details.
After the 7-day plan, include a clearly formatted "Weekly Shopping List" section.
        """

        response = model.generate_content(prompt)
        plan_text = response.text

    st.success("Plan Generated Successfully!")

# ---------------- TAB 1: WORKOUT ---------------- #
with tab1:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    if plan_text:
        st.markdown(plan_text)
    else:
        st.info("Your workout plan will appear here.")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- TAB 2: MEAL ---------------- #
with tab2:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    if plan_text:
        st.markdown(plan_text)
    else:
        st.info("Your meal plan will appear here.")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- TAB 3: PROGRESS CHART ---------------- #
with tab3:
    st.markdown('<div class="glass">', unsafe_allow_html=True)

    progress_data = pd.DataFrame({
        "Day": ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5"],
        "Weight": [weight, weight-0.2, weight-0.5, weight-0.7, weight-1]
    })

    st.line_chart(progress_data.set_index("Day"))

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- PDF DOWNLOAD ---------------- #
def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)

    # 1. Replace common Unicode punctuation with standard ASCII equivalents
    text = text.replace('\u2013', '-').replace('\u2014', '-') # en-dash and em-dash
    text = text.replace('\u2018', "'").replace('\u2019', "'") # smart single quotes
    text = text.replace('\u201c', '"').replace('\u201d', '"') # smart double quotes
    text = text.replace('\u2022', '*') # bullet points
    text = text.replace('**', '') # remove markdown bolding asterisks to make it cleaner

    # 2. Force encode to latin-1 and ignore any remaining unsupported characters (like emojis)
    clean_text = text.encode('latin-1', 'ignore').decode('latin-1')

    for line in clean_text.splitlines():
        pdf.multi_cell(0, 8, line)

    pdf_output = pdf.output(dest="S").encode("latin-1")
    return pdf_output

if plan_text:
    pdf = create_pdf(plan_text)
    b64 = base64.b64encode(pdf).decode()
    href = f'<a href="data:application/pdf;base64,{b64}" download="AI_Fitness_Plan.pdf">📥 Download Plan as PDF</a>'
    st.markdown(href, unsafe_allow_html=True)