# 🏦 Credit Risk Analysis & Loan Repayment Behaviour Using EDA

## 📌 Project Overview
Financial institutions face significant challenges in identifying loan applicants who may experience repayment difficulties. This project performs an end-to-end **Exploratory Data Analysis (EDA)** on historical loan application data to uncover repayment patterns, high-risk customer segments, and key financial indicators. The cleaned dataset is integrated into a **MySQL database**, queried for business insights, and visualized through an interactive **Streamlit Web Application**.

## 🛠️ Tech Stack & Skills
* **Programming:** Python (Pandas, NumPy)
* **Data Visualization:** Matplotlib, Seaborn, Plotly
* **Database:** MySQL (Data Storage & SQL Analytical Queries)
* **Web Framework:** Streamlit
* **Domain:** Banking, Financial Services & Credit Risk Analytics

## 📂 Project Structure
```text
├── data/
│   ├── loan_data_1st_half.csv, loan_data_1st_half.json         # Original dataset
│   └── loan_df_concat.csv                                   # Preprocessed dataset
├── notebooks/
│   ├── 01_Data_Cleaning.ipynb                                  # Missing value & outlier handling
│   └── 02_EDA_Analysis.ipynb                                   # Univariate & bivariate visual analysis
├── sql/
│   ├── schema.sql                                              # MySQL table creation script
│   └── 20_analytical_queries.sql                               # 20 Business & Financial SQL queries
├── streamlitee.py                                                        # Main Streamlit Web Application
├── requirements.tx               # Required Python libraries
└── README.md                      # Project documentation
```

## 🔄 Project Workflow
1. **Data Cleaning & Preprocessing:** Handled missing values, corrected data types, treated outliers in credit/annuity amounts, and standardized categorical labels.
2. **Exploratory Data Analysis (EDA):** Conducted univariate and bivariate analyses across contract types, client types, credit amounts, down payments, and approval statuses.
3. **MySQL Integration:** Loaded the cleaned dataset into a structured `loan_data` table in MySQL and executed 20 analytical SQL queries covering basic filtering, aggregations, and financial tracking.
4. **Streamlit Dashboard:** Built an interactive web dashboard connected to MySQL featuring KPIs, dynamic filters, visual charts, and a live SQL query executor.

## 📊 Key Features of the Streamlit App
* **KPI Metrics:** Total Applications, Total Credit Granted, Approval Rate, and Refusal Rate.
* **Interactive Filters:** Filter data dynamically by Contract Type, Client Type, Yield Group, and Payment Type.
* **Visual Insights:** Distribution of contract statuses, top seller industries, and credit vs. application amount comparisons.
* **Predefined SQL Query Runner:** Execute all 20 business SQL queries directly from the UI and view real-time tabular results.

## 💡 Key Business Insights
*  **Risk vs. Operational Delay:** Large loans ($358K+) fail due to credit risk, while small loans ($6.9K avg) fail due to approval delays (cancellations).
    * **Safe Growth Engine:** Low-ticket POS Consumer loans onboard new borrowers safely, while Cash X-Sell drives profit from proven repeaters.
    * **Collection Risk:** 84.4% rely on manual bank cash payments; auto-debit adoption is under 0.52%.

## 🚀 How to Run the Project Locally
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd credit-risk-analysis
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Setup MySQL Database:**
   * Create a database named `credit_risk_db` and import the cleaned dataset into the `loan_data` table.
   * Update your MySQL credentials in `sql_analysis.ipnybss`.
4. **Run the Streamlit App:**
   ```bash
   streamlit run streamlitee.py
   ```
