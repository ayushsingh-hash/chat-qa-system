import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Chat QA Dashboard",
    layout="wide"
)

st.title("📊 Chat QA Dashboard")

# =========================
# LOAD CHAT DATA
# =========================

df = pd.read_csv("uploads/chat_data.csv")

# =========================
# SIDEBAR FILTERS
# =========================

st.sidebar.header("Filters")

agents = st.sidebar.multiselect(
    "Select Agents",
    df["Attender"].dropna().unique(),
    default=df["Attender"].dropna().unique()
)

filtered_df = df[df["Attender"].isin(agents)]

# =========================
# TOP METRICS
# =========================

total_chats = len(filtered_df)

top_performer = (
    filtered_df["Attender"]
    .value_counts()
    .idxmax()
)

col1, col2 = st.columns(2)

col1.metric(
    "Total Chats",
    total_chats
)

col2.metric(
    "Top Performer",
    top_performer
)

# =========================
# CHATS BY AGENT
# =========================

st.subheader("Chats Handled By Agents")

agent_counts = (
    filtered_df["Attender"]
    .value_counts()
    .reset_index()
)

agent_counts.columns = [
    "Agent",
    "Chats"
]

fig = px.bar(
    agent_counts,
    x="Agent",
    y="Chats",
    color="Chats"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =========================
# RAW DATA
# =========================

st.subheader("Raw Chat Data")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# =========================
# AI QA REVIEWS
# =========================

st.subheader("🤖 AI QA Reviews")

try:
    qa_df = pd.read_csv(
        "reports/qa_results.csv"
    )

    st.dataframe(
        qa_df,
        use_container_width=True
    )

except:
    st.warning(
        "QA results not found yet."
    )

# =========================
# STRUCTURED AI QA ANALYTICS
# =========================

st.subheader("🤖 AI QA Analytics")

try:

    structured_df = pd.read_csv(
        "reports/structured_qa_results.csv"
    )

    # CONVERT SCORES TO NUMBERS
    score_columns = [
        "Empathy",
        "Professionalism",
        "Clarity",
        "Resolution",
        "Overall"
    ]

    for col in score_columns:
        structured_df[col] = pd.to_numeric(
            structured_df[col],
            errors="coerce"
        )

    # REMOVE EMPTY ROWS
    structured_df = structured_df.dropna(
        subset=score_columns
    )

    if len(structured_df) > 0:

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric(
            "Avg Empathy",
            round(structured_df["Empathy"].mean(), 1)
        )

        c2.metric(
            "Avg Professionalism",
            round(structured_df["Professionalism"].mean(), 1)
        )

        c3.metric(
            "Avg Clarity",
            round(structured_df["Clarity"].mean(), 1)
        )

        c4.metric(
            "Avg Resolution",
            round(structured_df["Resolution"].mean(), 1)
        )

        c5.metric(
            "Avg Overall QA",
            round(structured_df["Overall"].mean(), 1)
        )

        st.markdown("### Overall QA Scores")

        fig2 = px.bar(
            structured_df,
            x="Transcript",
            y="Overall",
            title="Overall QA Scores"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    else:

        st.warning(
            "No valid structured QA data found."
        )

except Exception as e:

    st.warning(
        "Structured QA results not found."
    )

    st.write(e)