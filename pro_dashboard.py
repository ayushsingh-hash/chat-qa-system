import streamlit as st
import pandas as pd
import plotly.express as px
import os

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="AI Chat QA Dashboard",
    layout="wide"
)

# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.metric-card {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 12px;
    text-align: center;
}

.small-font {
    font-size:14px !important;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# TITLE
# =====================================

st.title("🤖 AI Chat QA Dashboard")

# =====================================
# LOAD CHAT DATA
# =====================================

chat_df = pd.read_csv("uploads/chat_data.csv")

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🎯 Filters")

agents = st.sidebar.multiselect(
    "Select Agents",
    options=chat_df["Attender"].dropna().unique(),
    default=chat_df["Attender"].dropna().unique()
)

filtered_chat_df = chat_df[
    chat_df["Attender"].isin(agents)
]

# =====================================
# KPI ROW
# =====================================

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="📞 Total Chats",
        value=len(filtered_chat_df)
    )

with col2:
    st.metric(
        label="👨‍💼 Agents Selected",
        value=len(agents)
    )

# =====================================
# LOAD QA RESULTS
# =====================================

qa_path = "reports/structured_qa_results.csv"

qa_df = None

if os.path.exists(qa_path):

    qa_df = pd.read_csv(qa_path)

    with col3:
        st.metric(
            label="⭐ Avg QA Score",
            value=round(qa_df["Overall"].mean(), 1)
        )

# =====================================
# CHAT DISTRIBUTION
# =====================================

st.markdown("---")

st.subheader("📊 Chats Handled By Agents")

agent_counts = (
    filtered_chat_df["Attender"]
    .value_counts()
    .reset_index()
)

agent_counts.columns = ["Agent", "Chats"]

fig = px.bar(
    agent_counts,
    x="Agent",
    y="Chats",
    color="Chats",
    text="Chats",
    height=350
)

fig.update_layout(
    xaxis_title="",
    yaxis_title="Chats",
    showlegend=False,
    margin=dict(l=20, r=20, t=30, b=20)
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =====================================
# QA REVIEWS
# =====================================

if qa_df is not None:

    st.markdown("---")

    st.subheader("📝 AI QA Reviews")

    display_df = qa_df[[
        "Transcript",
        "Empathy",
        "Professionalism",
        "Clarity",
        "Resolution",
        "Overall"
    ]]

    st.dataframe(
        display_df.sort_values(
            by="Overall",
            ascending=False
        ),
        use_container_width=True,
        height=250
    )

    # =====================================
    # SCORE TREND
    # =====================================

    


else:

    st.warning("No QA results found yet.")
    # =====================================
# QA INSIGHTS
# =====================================

st.markdown("---")

st.subheader("📈 QA Insights")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Avg Empathy",
        round(qa_df["Empathy"].mean(), 1)
    )

with col2:
    st.metric(
        "Avg Professionalism",
        round(qa_df["Professionalism"].mean(), 1)
    )

with col3:
    st.metric(
        "Avg Clarity",
        round(qa_df["Clarity"].mean(), 1)
    )

with col4:
    st.metric(
        "Avg Resolution",
        round(qa_df["Resolution"].mean(), 1)
    )