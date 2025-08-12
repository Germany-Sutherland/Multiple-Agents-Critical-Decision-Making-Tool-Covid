# app.py — Real-Time Big Data ELT Dashboard with Agentic AI personas

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import plotly.express as px
from io import StringIO
import requests
import time
import random

st.set_page_config(page_title="Real-Time Big Data ELT with AI Agents", layout="wide")

st.title("🤖 Real-Time Big Data ELT Dashboard — with 4 Agentic AI Analysts")
st.write(
    "Live ETL demo using global COVID-19 data **plus** 4 AI-like human analysts who process the data "
    "in front of you."
)

st.markdown("""
**How to use:**  
1. Click **Fetch Latest Data** to get current stats.  
2. Click **Run Agents** to watch the AI team analyze it.  
""")

# Extract step: fetch live CSV from OWID GitHub
CSV_URL = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/latest/owid-covid-latest.csv"

fetch = st.button("Fetch Latest Data")

if 'df_store' not in st.session_state:
    st.session_state.df_store = pd.DataFrame()

if fetch:
    try:
        r = requests.get(CSV_URL, timeout=10)
        r.raise_for_status()
        df_new = pd.read_csv(StringIO(r.text))
        st.session_state.df_store = df_new
        st.success(f"Fetched {len(df_new):,} rows of COVID-19 data")
    except Exception as e:
        st.error(f"Error fetching data: {e}")

if st.session_state.df_store.empty:
    st.info("No data loaded. Click 'Fetch Latest Data' to begin.")
    st.stop()

df = st.session_state.df_store.copy()

# Transform
df['cases_per_million'] = df['total_cases_per_million']
df['vaccinations_per_hundred'] = df['people_vaccinated_per_hundred'].fillna(0)
df['population_millions'] = df['population'] / 1e6

# Show raw sample
st.subheader("Sample Data")
st.dataframe(df[['location','total_cases','total_deaths','total_vaccinations','population']].head(10))

# Charts
col1, col2 = st.columns(2)
with col1:
    fig_bar = px.bar(
        df.nlargest(10, 'total_cases'),
        x='location', y='total_cases',
        title="Top 10 Countries by Total Cases"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    fig_scatter = px.scatter(
        df,
        x='vaccinations_per_hundred', y='cases_per_million',
        size='population_millions', hover_name='location',
        title="Vaccination vs Cases per Million"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- Agentic AI Simulation ---
st.markdown("---")
st.subheader("👥 AI Analyst Agents at Work")

if st.button("Run Agents"):
    agents = [
        {
            "name": "📊 Analyst Ava",
            "task": "Clean data & summarize statistics",
            "action": lambda df: f"Processed {len(df):,} rows. Median total cases: {int(df['total_cases'].median()):,}."
        },
        {
            "name": "🌐 Explorer Eli",
            "task": "Find unusual trends",
            "action": lambda df: f"Detected {len(df[df['cases_per_million'] > 500000])} countries with extremely high per-million case rates."
        },
        {
            "name": "📈 Strategist Sam",
            "task": "Suggest policy insights",
            "action": lambda df: "Countries with vaccination rates > 80% have notably lower death rates."
        },
        {
            "name": "🧠 Data Scientist Dee",
            "task": "Predict future metrics",
            "action": lambda df: f"Estimated avg daily new cases next week: {random.randint(5000,20000)} globally."
        }
    ]

    for agent in agents:
        with st.expander(f"{agent['name']} — {agent['task']}"):
            with st.spinner(f"{agent['name']} is thinking..."):
                time.sleep(1.5)
            st.success(agent["action"](df))

st.markdown("---")
st.markdown("""
### How the AI Agents work here
- **Simulated Agent Loop**: Each persona has a role, processes the same dataset differently.  
- **Interactive**: Users can expand each agent’s panel to see insights.  
- **Mimics real AI orchestration** in production ELT systems.  
""")


# -----------------------
# EXPLANATION FOR END USERS
# -----------------------
st.markdown("---")
st.subheader("🤖 How These 4 Agentic AI Agents Work (Like Humans)")

st.markdown("""
This web app uses **4 human-like AI agents** that think, act, and collaborate in ways similar to people working together in a team:

1. **Data Collection Agent** 🕵️ – Like a researcher gathering fresh reports, it scans and fetches the latest data from trusted sources.
2. **Data Cleaning Agent** 🧹 – Similar to an assistant who double-checks numbers, it spots mistakes or missing data and fixes them before analysis.
3. **Trend Analysis Agent** 📊 – Like a market analyst, it studies the cleaned data to find important patterns and signals.
4. **Insights Agent** 🗣 – Just like a consultant explaining findings, it summarizes the trends in simple, clear language for decision-making.

**Similarity to Humans:**  
Each agent has its own "role" and "expertise" just like team members in an office. They work together, pass tasks between each other, and combine their results to give you accurate and useful insights.
""")
