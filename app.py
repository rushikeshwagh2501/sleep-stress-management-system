import os

# Configure browser settings before Streamlit is imported.
os.environ['STREAMLIT_SERVER_HEADLESS'] = 'false'
os.environ['STREAMLIT_SERVER_ADDRESS'] = 'localhost'
os.environ['STREAMLIT_SERVER_PORT'] = '8501'
os.environ['STREAMLIT_BROWSER_COMMAND'] = 'start chrome'

# Set browser to Edge instead of Chrome (or any other browser you prefer)
# Uncomment and modify the path to your preferred browser
# os.environ['STREAMLIT_BROWSER_COMMAND'] = 'start msedge.exe'  # For Microsoft Edge
# os.environ['STREAMLIT_BROWSER_COMMAND'] = 'start firefox.exe'  # For Firefox
# os.environ['STREAMLIT_BROWSER_COMMAND'] = 'start opera.exe'   # For Opera

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta

# --- SETTINGS & CONFIG ---
st.set_page_config(
    page_title="SleepSync: Stress & Sleep AI",
    page_icon="🌙",
    layout="wide",
)

page_style = """
<style>
body {
    background: linear-gradient(180deg, #0b132b 0%, #1c2541 55%, #3a506b 100%);
}
section.main {
    padding-top: 0px;
}
.stApp {
    color: #f8f9fa;
}
.css-18e3th9 {
    padding-top: 0rem;
}
.metric-card {
    border-radius: 18px;
    padding: 22px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.20);
}
.section-heading {
    font-size: 2.2rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.1rem;
}
.section-subtitle {
    color: #d6e0ff;
    margin-top: 0;
    margin-bottom: 1.5rem;
}
.highlight-card {
    border-radius: 20px;
    background: rgba(31, 41, 55, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 24px;
}
.sidebar .stButton>button {
    background-color: #4b8bbe;
    color: white;
}
</style>
"""

st.markdown(page_style, unsafe_allow_html=True)

@st.cache_data
def load_data(user_profile: str = "User A") -> pd.DataFrame:
    np.random.seed(hash(user_profile) % 2**32)
    dates = [datetime.now() - timedelta(days=x) for x in range(30)]

    if user_profile == "User A":
        hr_base, stress_base, sleep_base = 75, 5, 7
    else:
        hr_base, stress_base, sleep_base = 70, 6, 6.5

    data = {
        "Date": dates,
        "Avg_HR": np.random.randint(hr_base - 15, hr_base + 15, 30),
        "HRV_RMSSD": np.random.randint(20, 80, 30),
        "Steps": np.random.randint(2000, 12000, 30),
        "Caffeine_mg": np.random.choice([0, 100, 200, 400], 30),
        "Sleep_Hours": np.random.uniform(sleep_base - 2, sleep_base + 1.5, 30),
        "Stress_Level": np.random.randint(
            max(1, stress_base - 3), min(10, stress_base + 3), 30
        ),
    }

    df = pd.DataFrame(data)
    df["Sleep_Score"] = (
        df["Sleep_Hours"] * 10
        - df["Stress_Level"] * 2
        + df["HRV_RMSSD"] / 5
    )
    return df

@st.cache_resource
def train_model(dataframe: pd.DataFrame) -> LinearRegression:
    X = dataframe[["Avg_HR", "HRV_RMSSD", "Caffeine_mg", "Stress_Level"]]
    y = dataframe["Sleep_Score"]
    model = LinearRegression()
    model.fit(X, y)
    return model

# --- LAYOUT ---
st.markdown("# <span class='section-heading'>SleepSync: Stress & Sleep AI</span>", unsafe_allow_html=True)
st.markdown(
    "<p class='section-subtitle'>A sleek wellness dashboard that predicts your recovery and visualizes stress impact in real time.</p>",
    unsafe_allow_html=True,
)

with st.container():
    left, right = st.columns([2, 1])
    with left:
        st.markdown(
            """
            **SleepSync connects your daily vitals to smarter nightly recovery.**\n
            - Track stress, heart rate, HRV, and sleep predictions.\n
            - Compare the latest score against a weekly baseline.\n
            - Export trends instantly for personal review.
            """
        )
    with right:
        st.markdown("<div class='highlight-card'>\n**✨ Top Benefits**\n\n- Personalized recovery score\n- Visual stress correlation\n- One-click CSV export\n</div>", unsafe_allow_html=True)

# --- SIDEBAR ---
st.sidebar.header("Control Panel")
selected_user = st.sidebar.selectbox("Select Profile", ["User A", "User B"])
user_hr = st.sidebar.slider("Average Heart Rate (BPM)", 40, 120, 75)
user_hrv = st.sidebar.slider("HRV (RMSSD)", 10, 100, 50)
user_steps = st.sidebar.number_input("Steps", min_value=0, max_value=25000, value=6000, step=100)
user_caffeine = st.sidebar.selectbox("Caffeine Intake (mg)", [0, 100, 200, 300, 400])
user_sleep = st.sidebar.slider("Sleep Hours", 0.0, 12.0, 7.0, step=0.25)
user_stress = st.sidebar.slider("Stress Level", 1, 10, 5)
st.sidebar.write("---")

# --- DATA ---
df = load_data(selected_user)
model = train_model(df)
prediction = model.predict(
    [[user_hr, user_hrv, user_caffeine, user_stress]]
)[0]
weekly_avg = df["Sleep_Score"].tail(7).mean()
current_score = round(prediction, 1)
delta_value = round(current_score - weekly_avg, 1)

# --- METRICS ---
metric_cols = st.columns(4)
metric_cols[0].metric("Sleep Score", f"{current_score} / 100", f"{delta_value:+.1f} from weekly avg")
metric_cols[1].metric("Stress Level", f"{user_stress}", "Higher values need calming")
metric_cols[2].metric("HRV (RMSSD)", f"{user_hrv}", "Recovery indicator")
metric_cols[3].metric("Sleep Hours", f"{user_sleep:.1f}h", "Target 7-9h")

# --- MAIN DASHBOARD ---
with st.container():
    col1, col2 = st.columns([1.3, 1])
    with col1:
        st.markdown("### Prediction Summary")
        card_text = ""
        if current_score < 50:
            card_text = "<div class='highlight-card'><strong>🔴 High stress detected.</strong><br>Focus on breathing tools and calm evening routines.</div>"
        elif current_score < 75:
            card_text = "<div class='highlight-card'><strong>🟡 Moderate recovery.</strong><br>Reduce screens before bed and stay hydrated.</div>"
        else:
            card_text = "<div class='highlight-card'><strong>🟢 Strong recovery.</strong><br>Keep the current routine and maintain consistency.</div>"
        st.markdown(card_text, unsafe_allow_html=True)

    with col2:
        st.markdown("### Stress vs. Sleep")
        df_plot = df.copy()
        df_plot["Date"] = df_plot["Date"].dt.strftime("%Y-%m-%d")
        fig = px.scatter(
            df_plot,
            x="Stress_Level",
            y="Sleep_Score",
            color="Stress_Level",
            color_continuous_scale="RdYlGn_r",
            trendline="ols",
            title="Stress vs. Sleep Quality",
            labels={"Stress_Level": "Stress Level", "Sleep_Score": "Sleep Score"},
            hover_data={"Date": True, "Avg_HR": True, "HRV_RMSSD": True, "Stress_Level": True},
        )
        fig.update_layout(height=440, plot_bgcolor="rgba(0,0,0,0)")
        fig.update_traces(
            marker=dict(showscale=True, colorbar=dict(title="Stress Level")),
            hovertemplate=
                "<b>Date:</b> %{customdata[0]}<br>"
                "<b>Stress:</b> %{x}<br>"
                "<b>Sleep Score:</b> %{y:.1f}<br>"
                "<b>HR:</b> %{customdata[1]} BPM<br>"
                "<b>HRV:</b> %{customdata[2]}<extra></extra>",
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# --- HISTORICAL TRENDS ---
st.markdown("## Historical Wellness Trends")
trend_df = df.copy()
trend_df["Date"] = trend_df["Date"].dt.strftime("%Y-%m-%d")
trend_cols = st.columns(2)
with trend_cols[0]:
    fig_sleep = px.line(
        trend_df,
        x="Date",
        y="Sleep_Hours",
        title="Sleep Hours",
        labels={"Sleep_Hours": "Hours", "Date": "Date"},
    )
    fig_sleep.update_layout(height=340, plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_sleep, use_container_width=True)
with trend_cols[1]:
    fig_hrv = px.line(
        trend_df,
        x="Date",
        y="HRV_RMSSD",
        title="HRV Recovery",
        labels={"HRV_RMSSD": "HRV (RMSSD)", "Date": "Date"},
    )
    fig_hrv.update_layout(height=340, plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_hrv, use_container_width=True)

st.markdown("---")

# --- EXPORT & FOOTER ---
st.markdown("## Export Your Data")
export_df = df[["Date", "Avg_HR", "HRV_RMSSD", "Steps", "Caffeine_mg", "Sleep_Hours", "Stress_Level", "Sleep_Score"]].copy()
export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
csv_data = export_df.to_csv(index=False)

st.download_button(
    label="📥 Download Historical Trends as CSV",
    data=csv_data,
    file_name=f"sleep_sync_{selected_user.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.csv",
    mime="text/csv",
)

st.markdown(
    "<div class='highlight-card'><strong>Why SleepSync?</strong><br>Designed for busy people who want a quick read on sleep and stress with a mobile-ready interface.</div>",
    unsafe_allow_html=True,
)
