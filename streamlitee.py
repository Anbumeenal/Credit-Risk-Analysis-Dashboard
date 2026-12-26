import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Credit Risk Analysis Dashboard",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Credit Risk Analysis & Loan Repayment Behaviour Dashboard")
st.markdown("Interactive Credit Risk Analytics and Customer Financial Insights connected to MySQL Database.")

# ==========================================
# 2. MYSQL DATABASE CONNECTION
# ==========================================
@st.cache_resource
def init_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",               # MySQL username
        password="Anbu@1988",       #  MySQL password
        database="credit_risk_db"  #  Database name
    )

try:
    conn = init_connection()
except Exception as e:
    conn = None

@st.cache_data(ttl=600)
def run_query(query):
    return pd.read_sql(query, conn)

# Load initial dataset from MySQL (Fallback to CSV if DB is not connected yet)
try:
    if conn is not None:
        df = run_query("SELECT * FROM loan_data LIMIT 50000;")
    else:
        raise Exception("Database connection unavailable")
except Exception as e:
    st.warning(f"MySQL Connection Notice: {e}. Loading data from 'cleaned_loan_data.csv' for preview.")
    df = pd.read_csv("cleaned_loan_data.csv")

# ==========================================
# 3. SIDEBAR FILTERS
# ==========================================
st.sidebar.header("🔍 Dashboard Filters")

contract_types = st.sidebar.multiselect(
    "Select Contract Type:",
    options=df["NAME_CONTRACT_TYPE"].dropna().unique(),
    default=df["NAME_CONTRACT_TYPE"].dropna().unique()
)

client_types = st.sidebar.multiselect(
    "Select Client Type:",
    options=df["NAME_CLIENT_TYPE"].dropna().unique(),
    default=df["NAME_CLIENT_TYPE"].dropna().unique()
)

contract_status = st.sidebar.multiselect(
    "Select Contract Status:",
    options=df["NAME_CONTRACT_STATUS"].dropna().unique(),
    default=df["NAME_CONTRACT_STATUS"].dropna().unique()
)

# Apply filters
filtered_df = df[
    (df["NAME_CONTRACT_TYPE"].isin(contract_types)) &
    (df["NAME_CLIENT_TYPE"].isin(client_types)) &
    (df["NAME_CONTRACT_STATUS"].isin(contract_status))
]
if filtered_df.empty:
    st.warning("⚠️ No matching records found for this filter combination (or please select at least one option).")
    st.stop()


# ==========================================
# 4. KEY PERFORMANCE INDICATORS (KPIs)
# ==========================================
st.subheader("📊 Key Financial & Credit Risk KPIs")

total_apps = len(filtered_df)
total_credit = filtered_df["AMT_CREDIT"].sum()
avg_app_amt = filtered_df["AMT_APPLICATION"].mean()
approval_rate = (filtered_df["NAME_CONTRACT_STATUS"] == "Approved").mean() * 100
refusal_rate = (filtered_df["NAME_CONTRACT_STATUS"] == "Refused").mean() * 100

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Applications", f"{total_apps:,}")
col2.metric("Total Credit Granted", f"${total_credit:,.0f}")
col3.metric("Avg Application Amount", f"${avg_app_amt:,.0f}")
col4.metric("Approval Rate", f"{approval_rate:.1f}%")
col5.metric("Refusal Rate", f"{refusal_rate:.1f}%")

st.divider()

# ==========================================
# 5. DASHBOARD TABS
# ==========================================
tab1, tab2, tab3 = st.tabs([
    "📈 Visual Insights", 
    "🎯 High-Risk Segments", 
    "🗄️ SQL Queries (20 Predefined)"
])

# --- TAB 1: VISUAL INSIGHTS ---
with tab1:
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown("#### 1. Loan Application Contract Status Distribution")
        status_counts = filtered_df["NAME_CONTRACT_STATUS"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig1 = px.pie(
            status_counts, 
            names="Status", 
            values="Count", 
            hole=0.4, 
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        st.markdown("#### 2. Average Credit Amount by Contract Type")
        avg_credit_type = filtered_df.groupby("NAME_CONTRACT_TYPE")["AMT_CREDIT"].mean().reset_index()
        fig2 = px.bar(
            avg_credit_type, 
            x="NAME_CONTRACT_TYPE", 
            y="AMT_CREDIT", 
            color="NAME_CONTRACT_TYPE", 
            text_auto=".2s",
            labels={"NAME_CONTRACT_TYPE": "Contract Type", "AMT_CREDIT": "Average Credit Amount"}
        )
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### 3. Client Type vs. Contract Status")
        client_status = filtered_df.groupby(["NAME_CLIENT_TYPE", "NAME_CONTRACT_STATUS"]).size().reset_index(name="Count")
        fig3 = px.bar(
            client_status, 
            x="NAME_CLIENT_TYPE", 
            y="Count", 
            color="NAME_CONTRACT_STATUS", 
            barmode="group",
            labels={"NAME_CLIENT_TYPE": "Client Type", "NAME_CONTRACT_STATUS": "Status"}
        )
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        st.markdown("#### 4. Credit Amount vs. Annuity Payment")
        sample_df = filtered_df.sample(min(2000, len(filtered_df)))
        fig4 = px.scatter(
            sample_df, 
            x="AMT_CREDIT", 
            y="AMT_ANNUITY", 
            color="NAME_CONTRACT_STATUS", 
            opacity=0.6,
            labels={"AMT_CREDIT": "Credit Amount", "AMT_ANNUITY": "Annuity Amount"}
        )
        st.plotly_chart(fig4, use_container_width=True)

# --- TAB 2: HIGH-RISK SEGMENTS ---
with tab2:
    st.markdown("#### 🚨 Top Rejection Reasons for Refused Applications")
    refused_only = filtered_df[filtered_df["NAME_CONTRACT_STATUS"] == "Refused"]
    
    if not refused_only.empty:
        reject_counts = refused_only["CODE_REJECT_REASON"].value_counts().reset_index()
        reject_counts.columns = ["Reject Reason", "Count"]
        fig_rej = px.bar(
            reject_counts, 
            x="Count", 
            y="Reject Reason", 
            orientation="h", 
            color="Count", 
            color_continuous_scale="Reds"
        )
        st.plotly_chart(fig_rej, use_container_width=True)
    else:
        st.info("No refused applications found under the selected filter criteria.")

    st.markdown("#### 🏭 Application Status Breakdown by Seller Industry")
    industry_risk = filtered_df.groupby(["NAME_SELLER_INDUSTRY", "NAME_CONTRACT_STATUS"]).size().reset_index(name="Count")
    fig_ind = px.bar(
        industry_risk, 
        x="NAME_SELLER_INDUSTRY", 
        y="Count", 
        color="NAME_CONTRACT_STATUS", 
        barmode="stack",
        labels={"NAME_SELLER_INDUSTRY": "Seller Industry", "NAME_CONTRACT_STATUS": "Contract Status"}
    )
    st.plotly_chart(fig_ind, use_container_width=True)

# --- TAB 3: 20 PREDEFINED SQL QUERIES (MANDATORY) ---
with tab3:
    st.markdown("#### 🗄️ Execute Predefined SQL Queries (Total: 20)")
    
    sql_queries = {
        "1. Retrieve all records from loan_data (Top 100)": "SELECT * FROM loan_data LIMIT 100;",
        "2. Display all loan applications with contract type and status": "SELECT SK_ID_CURR, NAME_CONTRACT_TYPE, NAME_CONTRACT_STATUS FROM loan_data LIMIT 100;",
        "3. Retrieve all applications where contract status is 'Approved'": "SELECT * FROM loan_data WHERE NAME_CONTRACT_STATUS = 'Approved' LIMIT 100;",
        "4. Display all applications where contract status is 'Refused'": "SELECT * FROM loan_data WHERE NAME_CONTRACT_STATUS = 'Refused' LIMIT 100;",
        "5. Retrieve all applications belonging to 'Repeater' client type": "SELECT * FROM loan_data WHERE NAME_CLIENT_TYPE = 'Repeater' LIMIT 100;",
        "6. Calculate total number of loan applications": "SELECT COUNT(*) AS Total_Applications FROM loan_data;",
        "7. Calculate total credit amount across all applications": "SELECT SUM(AMT_CREDIT) AS Total_Credit_Amount FROM loan_data;",
        "8. Calculate average loan application amount": "SELECT AVG(AMT_APPLICATION) AS Avg_Application_Amount FROM loan_data;",
        "9. Count number of applications for each contract status": "SELECT NAME_CONTRACT_STATUS, COUNT(*) AS Application_Count FROM loan_data GROUP BY NAME_CONTRACT_STATUS;",
        "10. Calculate average annuity amount for each contract type": "SELECT NAME_CONTRACT_TYPE, AVG(AMT_ANNUITY) AS Avg_Annuity FROM loan_data GROUP BY NAME_CONTRACT_TYPE;",
        "11. Retrieve loan applications where credit amount > 500,000": "SELECT * FROM loan_data WHERE AMT_CREDIT > 500000 LIMIT 100;",
        "12. Find applications where down payment amount > 50,000": "SELECT * FROM loan_data WHERE AMT_DOWN_PAYMENT > 50000 LIMIT 100;",
        "13. Count number of applications for each client type": "SELECT NAME_CLIENT_TYPE, COUNT(*) AS Client_Count FROM loan_data GROUP BY NAME_CLIENT_TYPE;",
        "14. Calculate average credit amount for each loan contract status": "SELECT NAME_CONTRACT_STATUS, AVG(AMT_CREDIT) AS Avg_Credit FROM loan_data GROUP BY NAME_CONTRACT_STATUS;",
        "15. Find top 5 product combinations with highest number of applications": "SELECT PRODUCT_COMBINATION, COUNT(*) AS Total_Apps FROM loan_data GROUP BY PRODUCT_COMBINATION ORDER BY Total_Apps DESC LIMIT 5;",
        "16. Calculate total credit amount for Approved and Refused separately": "SELECT NAME_CONTRACT_STATUS, SUM(AMT_CREDIT) AS Total_Credit FROM loan_data WHERE NAME_CONTRACT_STATUS IN ('Approved', 'Refused') GROUP BY NAME_CONTRACT_STATUS;",
        "17. Find top 3 contract types with highest average credit amount": "SELECT NAME_CONTRACT_TYPE, AVG(AMT_CREDIT) AS Avg_Credit FROM loan_data GROUP BY NAME_CONTRACT_TYPE ORDER BY Avg_Credit DESC LIMIT 3;",
        "18. Calculate total application amount for each payment type": "SELECT NAME_PAYMENT_TYPE, SUM(AMT_APPLICATION) AS Total_App_Amount FROM loan_data GROUP BY NAME_PAYMENT_TYPE;",
        "19. Identify top 5 seller industries based on total credit amount": "SELECT NAME_SELLER_INDUSTRY, SUM(AMT_CREDIT) AS Total_Credit FROM loan_data GROUP BY NAME_SELLER_INDUSTRY ORDER BY Total_Credit DESC LIMIT 5;",
        "20. Calculate approval percentage for each contract type": """
         SELECT NAME_CONTRACT_TYPE,
         ROUND(SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Approval_Percentage
         FROM loan_data
         GROUP BY NAME_CONTRACT_TYPE;
         """
         }
         
    selected_q = st.selectbox("Select a SQL Query to Execute:", list(sql_queries.keys()))
    st.code(sql_queries[selected_q], language="sql")
    if st.button("▶️ Run Query"):
        try:
            res_df = run_query(sql_queries[selected_q])
            st.success(f"Query executed successfully! Returned {len(res_df)} rows.")
            st.dataframe(res_df, use_container_width=True)
        except Exception as err:
            st.error(f"Error executing query: {err}")

# --- கீழே உள்ள வரிகள் இடது ஓரத்திலிருந்து (0 Space) தொடங்குகின்றன ---
st.divider()
st.subheader("🏦 Lending Decision Summary (For Bank Risk & Credit Teams)")

ins_col1, ins_col2, ins_col3 = st.columns(3)

with ins_col1:
    st.info("### 📊 Portfolio Insights")
    st.markdown("""
    * **Approval Rate:** 63.9% (31,885) approved out of 49,896 apps; 17.3% refused & 17.0% canceled.
    * **High-Ticket Refusals:** Refused loans average $358.2K (1.84x higher than approved $194.7K).
    * **Risk Concentration:** Unsecured Cash loans average $303.4K (3.3x higher than Consumer loans).
    * **Repeat Borrower Base:** 72.3% (36,073) of demand comes from Repeater clients.
    """)

with ins_col2:
    st.warning("### 🎯 Key Takeaways for Lenders")
    st.markdown("""
    * **Risk vs. Operational Delay:** Large loans ($358K+) fail due to credit risk, while small loans ($6.9K avg) fail due to approval delays (cancellations).
    * **Safe Growth Engine:** Low-ticket POS Consumer loans onboard new borrowers safely, while Cash X-Sell drives profit from proven repeaters.
    * **Collection Risk:** 84.4% rely on manual bank cash payments; auto-debit adoption is under 0.52%.
    """)

with ins_col3:
    st.success("### 🚀 Bank Action Plan")
    st.markdown("""
    * **Down-Sized Counter-Offers:** Offer lower limits ($180K–$200K) instead of outright rejecting $358K+ requests.
    * **Instant POS Approvals:** Automate <1-hour approvals on POS Household/Mobile loans to cut the 17% cancellation rate.
    * **Tiered Underwriting:** Fast-track Cash X-Sell for reliable Repeaters; tighten DTI checks for New cash-loan applicants.
    * **Auto-Debit & Follow-Ups:** Incentivize auto-debit repayments and convert 858 Unused Offers via reminders.
    """)
