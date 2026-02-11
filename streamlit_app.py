import streamlit as st
import pandas as pd
import plotly.express as px
from snowflake.snowpark.context import get_active_session

st.set_page_config(page_title="Customer 360", layout="wide")
st.title("📊 Customer 360 + Behavior + Churn Dashboard")

session = get_active_session()

# Set your context
session.sql("USE DATABASE CUSTOMER_360_DB").collect()
session.sql("USE SCHEMA GOLD").collect()

@st.cache_data(ttl=60)
def run_query(q):
    return session.sql(q).to_pandas()

# Load data
df_churn = run_query("SELECT * FROM CUSTOMER_CHURN_SCORING")
df_funnel = run_query("SELECT * FROM FUNNEL_SUMMARY")
df_channel = run_query("SELECT * FROM CHANNEL_ENGAGEMENT")
df_daily = run_query("""
    SELECT day, SUM(total_events) AS events, SUM(purchases) AS purchases
    FROM CUSTOMER_ENGAGEMENT_DAILY
    GROUP BY day
    ORDER BY day
""")

# KPIs
st.subheader("📌 Key KPIs")
c1, c2, c3 = st.columns(3)
c1.metric("Total Customers", len(df_churn))
c2.metric("High Churn", int((df_churn["CHURN_RISK"] == "HIGH").sum()))
c3.metric("Avg Churn Score", round(df_churn["CHURN_SCORE"].mean(), 2))

# Churn pie
st.subheader("🔥 Churn Risk Distribution")
risk = df_churn.groupby("CHURN_RISK").size().reset_index(name="COUNT")
st.plotly_chart(px.pie(risk, names="CHURN_RISK", values="COUNT"), use_container_width=True)

# Funnel bar
st.subheader("🧭 Funnel Summary")
funnel_long = df_funnel.melt(var_name="STAGE", value_name="COUNT")
st.plotly_chart(px.bar(funnel_long, x="STAGE", y="COUNT", color="STAGE"), use_container_width=True)

# Daily trend
st.subheader("📈 Daily Events vs Purchases")
st.plotly_chart(px.line(df_daily, x="DAY", y=["EVENTS","PURCHASES"]), use_container_width=True)

# Channel engagement
st.subheader("📡 Channel Engagement")
st.plotly_chart(px.bar(df_channel, x="CHANNEL", y="INTERACTIONS", color="UNIQUE_CUSTOMERS"), use_container_width=True)
