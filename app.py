
import pandas as pd
import streamlit as st
import plotly.express as px
import re

st.set_page_config(layout="wide")

# Load
df = pd.read_csv("DAAOP.csv")
df = df[df["Program Name"].notna()]

# --- Base Program Logic ---
df["Base Program"] = df["SFDC Code"].astype(str).str.replace(r"([_-])\d+$","",regex=True)
df["Batch"] = df["SFDC Code"].astype(str).str.extract(r"(\d+)$")
df["Batch Count"] = df.groupby("Base Program")["SFDC Code"].transform("nunique")

# --- Tabs ---
tab1, tab2 = st.tabs(["Summary", "Inside Sales SM Analysis"])

# =========================
# TAB 1: SUMMARY (existing)
# =========================
with tab1:
    st.title("Summary Dashboard")

    total_programs = df["SFDC Code"].nunique()
    base_programs = df["Base Program"].nunique()
    total_batches = df["Batch Count"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Programs", total_programs)
    c2.metric("Base Programs", base_programs)
    c3.metric("Total Batches", total_batches)

    st.subheader("Batch Finder")
    base = st.selectbox("Select Program", sorted(df["Base Program"].unique()))
    batches = df[df["Base Program"]==base]["SFDC Code"].nunique()
    st.success(f"{base} has {batches} batches")

# =========================
# TAB 2: INSIDE SALES SM
# =========================
with tab2:
    st.title("Inside Sales SM Performance")

    sm_df = df.groupby("Inside Sales SM").agg({
        "AOP Target":"sum",
        "AOP Apps":"sum",
        "AOP GSV":"sum",
        "SFDC Code":"nunique"
    }).reset_index()

    sm_df.columns = ["SM","Enrollments Target","Applications","GSV","Programs"]

    # KPIs
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Total SMs", sm_df["SM"].nunique())
    k2.metric("Total Programs", sm_df["Programs"].sum())
    k3.metric("Total Enrollments Target", int(sm_df["Enrollments Target"].sum()))
    k4.metric("Total GSV", f"{sm_df['GSV'].sum():,.2f} Cr")

    st.divider()

    # Bar - GSV
    fig = px.bar(sm_df.sort_values("GSV",ascending=False),
                 x="SM", y="GSV",
                 title="GSV by SM")
    st.plotly_chart(fig,use_container_width=True)

    # Bar - Enrollments
    fig = px.bar(sm_df.sort_values("Enrollments Target",ascending=False),
                 x="SM", y="Enrollments Target",
                 title="Enrollments Target by SM")
    st.plotly_chart(fig,use_container_width=True)

    # Efficiency
    sm_df["App to Enroll Ratio"] = sm_df["Enrollments Target"] / sm_df["Applications"]

    fig = px.bar(sm_df,
                 x="SM", y="App to Enroll Ratio",
                 title="Conversion Efficiency (A2E)")
    st.plotly_chart(fig,use_container_width=True)

    st.subheader("Detailed Table")
    st.dataframe(sm_df, use_container_width=True)

    st.subheader("Deep Dive SM")
    selected_sm = st.selectbox("Select SM", sm_df["SM"])

    sm_detail = df[df["Inside Sales SM"]==selected_sm]

    st.write("Programs handled:", sm_detail["Base Program"].nunique())

    prog = sm_detail.groupby("Base Program").agg({
        "AOP Target":"sum",
        "AOP Apps":"sum",
        "AOP GSV":"sum"
    }).reset_index()

    fig = px.bar(prog, x="Base Program", y="AOP GSV",
                 title=f"GSV by Program - {selected_sm}")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(prog, use_container_width=True)
