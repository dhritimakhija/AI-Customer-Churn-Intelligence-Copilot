import streamlit as st
import pandas as pd
import plotly.express as px
import ollama

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="AI Customer Churn Intelligence Copilot",
    layout="wide"
)

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------

st.title("AI Customer Churn Intelligence Copilot")

st.markdown(
    "AI-powered business intelligence system for churn and revenue analytics."
)

# ---------------------------------------------------
# FILE UPLOAD
# ---------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)

# ---------------------------------------------------
# MAIN APP
# ---------------------------------------------------

if uploaded_file:

    # ---------------------------------------------------
    # READ FILE
    # ---------------------------------------------------

    try:

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)

        else:
            df = pd.read_excel(uploaded_file)

    except Exception as e:

        st.error(f"Error reading file: {e}")

    # ---------------------------------------------------
    # CLEAN DATA
    # ---------------------------------------------------

    df.columns = df.columns.str.strip()

    # Convert Churn column
    df["Churn"] = df["Churn"].astype(str).str.strip()

    df["Churn"] = df["Churn"].replace({
        "Yes": 1,
        "No": 0
    })

    df["Churn"] = pd.to_numeric(df["Churn"])

    # ---------------------------------------------------
    # CREATE RISK CATEGORY
    # ---------------------------------------------------

    def risk_category(tenure):

        if tenure < 12:
            return "High Risk"

        elif tenure < 24:
            return "Medium Risk"

        else:
            return "Low Risk"

    df["RiskCategory"] = df["tenure"].apply(risk_category)

    # ---------------------------------------------------
    # SIDEBAR FILTERS
    # ---------------------------------------------------

    st.sidebar.header("Business Filters")

    contract_filter = st.sidebar.multiselect(
        "Select Contract Type",
        options=df["Contract"].unique(),
        default=df["Contract"].unique()
    )

    internet_filter = st.sidebar.multiselect(
        "Select Internet Service",
        options=df["InternetService"].unique(),
        default=df["InternetService"].unique()
    )

    gender_filter = st.sidebar.multiselect(
        "Select Gender",
        options=df["gender"].unique(),
        default=df["gender"].unique()
    )

    # ---------------------------------------------------
    # FILTER DATA
    # ---------------------------------------------------

    filtered_df = df[
        (df["Contract"].isin(contract_filter)) &
        (df["InternetService"].isin(internet_filter)) &
        (df["gender"].isin(gender_filter))
    ]

    # ---------------------------------------------------
    # KPI CALCULATIONS
    # ---------------------------------------------------

    total_customers = filtered_df.shape[0]

    churn_rate = round(
        filtered_df["Churn"].mean() * 100,
        2
    )

    total_revenue = round(
        filtered_df["MonthlyCharges"].sum(),
        2
    )

    revenue_risk = round(
        filtered_df[filtered_df["Churn"] == 1]["MonthlyCharges"].sum(),
        2
    )

    # ---------------------------------------------------
    # EXECUTIVE SUMMARY
    # ---------------------------------------------------

    executive_summary = f"""
Current churn rate is {churn_rate}% across {total_customers:,} customers.

Revenue at risk is estimated at ${revenue_risk:,.2f}.

Month-to-month customers contribute the highest churn risk.

Fiber optic users and electronic check customers demonstrate elevated churn behavior.

High-risk customers are concentrated among users with lower tenure.

Strategic Recommendation:
Focus on long-term contract conversion, onboarding improvements,
and targeted retention campaigns for high-value customers.
"""

    # ---------------------------------------------------
    # CREATE TABS
    # ---------------------------------------------------

    tab1, tab2, tab3 = st.tabs([
        "Executive Overview",
        "Risk Analysis",
        "AI Assistant"
    ])

    # ===================================================
    # TAB 1 — EXECUTIVE OVERVIEW
    # ===================================================

    with tab1:

        st.success("Dataset uploaded successfully!")

        # -----------------------------------------------
        # KPI SECTION
        # -----------------------------------------------

        st.subheader("Executive KPIs")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Customers",
                f"{total_customers:,}"
            )

        with col2:
            st.metric(
                "Churn Rate %",
                f"{churn_rate}%"
            )

        with col3:
            st.metric(
                "Total Revenue",
                f"${total_revenue:,.2f}"
            )

        with col4:
            st.metric(
                "Revenue At Risk",
                f"${revenue_risk:,.2f}"
            )

        # -----------------------------------------------
        # TOP INSIGHTS
        # -----------------------------------------------

        st.subheader("Top Business Insights")

        st.info("""
• Month-to-month contracts have the highest churn rate.

• Fiber optic customers show elevated churn probability.

• Electronic check users are high-risk customers.

• Customers with low tenure require retention focus.
""")

        # -----------------------------------------------
        # BUSINESS RECOMMENDATIONS
        # -----------------------------------------------

        st.subheader("Business Recommendations")

        st.success("""
• Target month-to-month customers with annual contract discounts.

• Improve onboarding experience for low-tenure customers.

• Promote automatic payment methods to reduce churn.

• Bundle online security and tech support services.

• Launch retention campaigns for high-value customers.
""")

        # -----------------------------------------------
        # AI GENERATED INSIGHTS
        # -----------------------------------------------

        st.subheader("AI Generated Business Insights")

        if st.button("Generate AI Insights"):

            with st.spinner("AI is analyzing business data..."):

                prompt = f"""
                You are a telecom business analyst.

                Analyze the following customer churn metrics.

                Dataset Metrics:
                - Total Customers: {total_customers}
                - Churn Rate: {churn_rate}%
                - Revenue At Risk: ${revenue_risk:,.2f}

                Known Business Insights:
                - Month-to-month contracts show highest churn.
                - Fiber optic customers have elevated churn.
                - Electronic check users are high-risk customers.
                - Low tenure customers are more likely to churn.

                Generate:
                1. Executive summary
                2. Key churn risks
                3. Revenue impact
                4. Customer behavior analysis
                5. Strategic business recommendations

                Keep insights concise, realistic, and business-focused.
                Avoid inventing unsupported statistics.
                """

                response = ollama.chat(
                    model='phi3',
                    messages=[
                        {
                            'role': 'user',
                            'content': prompt
                        }
                    ]
                )

                ai_output = response['message']['content']

                st.success("AI Insights Generated Successfully")

                st.write(ai_output)

        # -----------------------------------------------
        # DOWNLOAD REPORT
        # -----------------------------------------------

        st.subheader("Download Executive Report")

        st.download_button(
            label="Download Executive Summary",
            data=executive_summary,
            file_name="executive_summary.txt",
            mime="text/plain"
        )

        # -----------------------------------------------
        # DATASET PREVIEW
        # -----------------------------------------------

        st.subheader("Dataset Preview")

        st.dataframe(filtered_df.head())

    # ===================================================
    # TAB 2 — RISK ANALYSIS
    # ===================================================

    with tab2:

        st.subheader("Customer Risk Distribution")

        risk_chart = px.pie(
            filtered_df,
            names="RiskCategory",
            title="Customer Risk Segmentation"
        )

        st.plotly_chart(risk_chart)

        # -----------------------------------------------
        # CHURN BY CONTRACT
        # -----------------------------------------------

        contract_result = (
            filtered_df.groupby("Contract")["Churn"]
            .mean()
            .sort_values(ascending=False)
            * 100
        )

        fig_contract = px.bar(
            contract_result.reset_index(),
            x="Contract",
            y="Churn",
            title="Churn Rate by Contract",
            text_auto=".2f"
        )

        st.plotly_chart(fig_contract)

        # -----------------------------------------------
        # PAYMENT METHOD ANALYSIS
        # -----------------------------------------------

        payment_result = (
            filtered_df.groupby("PaymentMethod")["Churn"]
            .mean()
            .sort_values(ascending=False)
            * 100
        )

        fig_payment = px.bar(
            payment_result.reset_index(),
            x="PaymentMethod",
            y="Churn",
            title="Payment Method Churn Analysis",
            text_auto=".2f"
        )

        st.plotly_chart(fig_payment)

    # ===================================================
    # TAB 3 — AI ASSISTANT
    # ===================================================

    with tab3:

        st.subheader("AI Business Assistant")

        # -----------------------------------------------
        # SUGGESTED QUESTIONS
        # -----------------------------------------------

        st.markdown("""
### Suggested Questions

- highest churn contract
- payment method risk
- internet service churn
- revenue at risk
- high risk customers
- top churn drivers
- executive summary
- retention strategy
""")

        # -----------------------------------------------
        # CHAT INPUT
        # -----------------------------------------------

        question = st.chat_input(
            "Ask strategic business questions..."
        )

        # -----------------------------------------------
        # QUESTION LOGIC
        # -----------------------------------------------

        if question:

            # QUESTION 1

            if "highest churn contract" in question.lower():

                result = (
                    filtered_df.groupby("Contract")["Churn"]
                    .mean()
                    .sort_values(ascending=False)
                    * 100
                )

                st.subheader("Churn Rate by Contract")

                fig = px.bar(
                    result.reset_index(),
                    x="Contract",
                    y="Churn",
                    title="Churn Rate by Contract",
                    text_auto=".2f"
                )

                st.plotly_chart(fig)

                st.info(
                    "Month-to-month contracts show the highest churn probability."
                )

            # QUESTION 2

            elif "payment method risk" in question.lower():

                result = (
                    filtered_df.groupby("PaymentMethod")["Churn"]
                    .mean()
                    .sort_values(ascending=False)
                    * 100
                )

                fig = px.bar(
                    result.reset_index(),
                    x="PaymentMethod",
                    y="Churn",
                    title="Payment Method Risk",
                    text_auto=".2f"
                )

                st.plotly_chart(fig)

                st.success(
                    "Recommendation: Promote automatic payment methods to improve retention."
                )

            # QUESTION 3

            elif "internet service churn" in question.lower():

                result = (
                    filtered_df.groupby("InternetService")["Churn"]
                    .mean()
                    .sort_values(ascending=False)
                    * 100
                )

                fig = px.bar(
                    result.reset_index(),
                    x="InternetService",
                    y="Churn",
                    title="Internet Service Churn",
                    text_auto=".2f"
                )

                st.plotly_chart(fig)

                st.success(
                    "Recommendation: Improve service quality for fiber customers."
                )

            # QUESTION 4

            elif "revenue at risk" in question.lower():

                st.metric(
                    "Revenue At Risk",
                    f"${revenue_risk:,.2f}"
                )

                fig = px.histogram(
                    filtered_df[filtered_df["Churn"] == 1],
                    x="MonthlyCharges",
                    title="Revenue Risk Distribution"
                )

                st.plotly_chart(fig)

            # QUESTION 5

            elif "high risk customers" in question.lower():

                high_risk = filtered_df[
                    filtered_df["RiskCategory"] == "High Risk"
                ]

                st.metric(
                    "High Risk Customers",
                    f"{high_risk.shape[0]:,}"
                )

                fig = px.histogram(
                    high_risk,
                    x="tenure",
                    title="High Risk Customer Distribution"
                )

                st.plotly_chart(fig)

            # QUESTION 6

            elif "top churn drivers" in question.lower():

                drivers = pd.DataFrame({
                    "Top Drivers": [
                        "Month-to-month contracts",
                        "Electronic check payment",
                        "Fiber optic internet",
                        "Low tenure customers"
                    ]
                })

                st.dataframe(drivers)

            # QUESTION 7

            elif "executive summary" in question.lower():

                st.write(executive_summary)

            # QUESTION 8

            elif "retention strategy" in question.lower():

                st.success("""
1. Convert monthly users into yearly contracts.

2. Improve onboarding for new customers.

3. Promote automatic payment methods.

4. Bundle security and tech support services.

5. Launch targeted retention offers.
""")

            # DEFAULT

            else:

                st.warning("""
Question not recognized.

Try:
- highest churn contract
- payment method risk
- internet service churn
- revenue at risk
- high risk customers
- top churn drivers
- executive summary
- retention strategy
""")

# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------

st.divider()

st.caption(
    "Built by Dhriti Makhija | AI-Powered Business Intelligence System using Streamlit, Python, Pandas, Plotly & Ollama"
)