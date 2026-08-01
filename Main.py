import streamlit as st
import plotly.express as px
import pandas as pd
from streamlit_option_menu import option_menu

# Call connection file
from mysql_con import *

# 1. PAGE CONFIG & HEADER
st.set_page_config(page_title="Global Workforce Performance Analytics", page_icon="📊", layout="wide")
st.subheader("Global Workforce Performance Analytics Dashboard")

# Load CSS
try:
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    pass

# 2. DATA LOADING & PRE-PROCESSING
results = view_all_data()
df = pd.DataFrame(results, columns=["EEID","FullName","JobTitle","Department","BusinessUnit","Gender","Ethnicity","Age","HireDate","AnnualSalary","Bonus","Country","City","id"])

# --- CRITICAL: DATA CLEANING ---
# Converting strings to numbers and dates to prevent chart crashes
df['AnnualSalary'] = pd.to_numeric(df['AnnualSalary'], errors='coerce').fillna(0)
df['Bonus'] = pd.to_numeric(df['Bonus'], errors='coerce').fillna(0)
df['Age'] = pd.to_numeric(df['Age'], errors='coerce').fillna(0)
df['HireDate'] = pd.to_datetime(df['HireDate'], format='mixed', errors='coerce')

# 3. SIDEBAR FILTERS
st.sidebar.header("Filter Dataset")
department = st.sidebar.multiselect("Department", options=df["Department"].unique(), default=df["Department"].unique())
country = st.sidebar.multiselect("Country", options=df["Country"].unique(), default=df["Country"].unique())
business_unit = st.sidebar.multiselect("BusinessUnit", options=df["BusinessUnit"].unique(), default=df["BusinessUnit"].unique())

# Filtered Dataframe
df_selection = df.query("Department in @department & Country in @country & BusinessUnit in @business_unit")

# 4. SIDE NAVIGATION (Defined before usage)
with st.sidebar:
    selected = option_menu(
        menu_title="Main Menu",
        options=["Home", "Table"],
        icons=["house", "table"],
        menu_icon="cast",
        default_index=0,
    )

# 5. VISUALIZATION FUNCTIONS
def metrics():
    from streamlit_extras.metric_cards import style_metric_cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(label="Total Employees", value=df_selection.id.count(), delta="Staff")
    col2.metric(label="Total Salary", value=f"${df_selection.AnnualSalary.sum():,.0f}", delta="Annual")
    col3.metric(label="Max Salary", value=f"${df_selection.AnnualSalary.max():,.0f}", delta="Highest")
    
    # KPI: Average Bonus Percentage
    avg_bonus = df_selection['Bonus'].mean() * 100
    col4.metric(label="Avg Bonus %", value=f"{avg_bonus:.1f}%", delta="Incentive")

    style_metric_cards(background_color="#070211", border_left_color="#1f66bd")

def pie_chart(container):
    with container:
        fig = px.pie(df_selection, values="AnnualSalary", names="Department", 
                     title="<b>Salary Distribution by Dept</b>", hole=0.4)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)

def stacked_bar(container):
    with container:
        fig = px.bar(df_selection, x="Department", y="AnnualSalary", color="Gender",
                     title="<b>Salary by Dept (Stacked by Gender)</b>",
                     barmode="stack", text_auto='.2s')
        st.plotly_chart(fig, use_container_width=True)

def line_trend(container):
    with container:
        # Group by Year
        df_trend = df_selection.dropna(subset=['HireDate'])
        df_trend = df_trend.groupby(df_trend['HireDate'].dt.year).size().reset_index(name='HireCount')
        fig = px.line(df_trend, x="HireDate", y="HireCount", title="<b>Hiring Trends</b>", markers=True)
        st.plotly_chart(fig, use_container_width=True)

def scatter_age(container):
    with container:
        fig = px.scatter(df_selection, x="Age", y="AnnualSalary", color="Gender", 
                         size="Bonus", hover_name="FullName", 
                         title="<b>Age vs Salary (Bubble Size = Bonus)</b>")
        st.plotly_chart(fig, use_container_width=True)

# 6. PAGE LOGIC
if selected == "Home":
    metrics() # KPI Cards
    
    st.markdown("---")
    row1_left, row1_right = st.columns(2)
    pie_chart(row1_left)
    stacked_bar(row1_right)
    
    st.markdown("---")
    row2_left, row2_right = st.columns(2)
    line_trend(row2_left)
    scatter_age(row2_right)

elif selected == "Table":
    with st.expander("View Data Table"):
        showdata = st.multiselect("Filter Columns", df_selection.columns, default=list(df_selection.columns))
        st.dataframe(df_selection[showdata], use_container_width=True)
    st.subheader("Statistical Summary")
    st.dataframe(df_selection.describe().T, use_container_width=True)