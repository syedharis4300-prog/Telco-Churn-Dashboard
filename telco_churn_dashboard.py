import os

import pandas as pd
import plotly.express as px
import streamlit as st

DEFAULT_DATA_PATH = "WA_Fn-UseC_-Telco-Customer-Churn.csv"


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [col.strip() for col in df.columns]

    if "TotalCharges" in df.columns:
        df["TotalCharges"] = (
            df["TotalCharges"].astype(str).str.strip().replace({"": pd.NA})
        )
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    if "SeniorCitizen" in df.columns:
        df["SeniorCitizen"] = df["SeniorCitizen"].astype(int)

    return df


def filter_data(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filter dataset")

    if "gender" in df.columns:
        genders = st.sidebar.multiselect(
            "Gender",
            options=df["gender"].dropna().unique().tolist(),
            default=df["gender"].dropna().unique().tolist(),
        )
        df = df[df["gender"].isin(genders)]

    if "SeniorCitizen" in df.columns:
        senior_values = st.sidebar.multiselect(
            "Senior Citizen",
            options=df["SeniorCitizen"].dropna().unique().tolist(),
            default=df["SeniorCitizen"].dropna().unique().tolist(),
        )
        df = df[df["SeniorCitizen"].isin(senior_values)]

    for field in ["Partner", "Dependents", "PhoneService", "InternetService", "Contract", "PaymentMethod", "Churn"]:
        if field in df.columns:
            values = df[field].dropna().unique().tolist()
            df = df[df[field].isin(st.sidebar.multiselect(field, options=values, default=values))]

    if "tenure" in df.columns:
        min_t, max_t = int(df["tenure"].min()), int(df["tenure"].max())
        tenure_range = st.sidebar.slider("Tenure range", min_value=min_t, max_value=max_t, value=(min_t, max_t))
        df = df[df["tenure"].between(tenure_range[0], tenure_range[1])]

    if "MonthlyCharges" in df.columns:
        min_chg, max_chg = float(df["MonthlyCharges"].min()), float(df["MonthlyCharges"].max())
        charge_range = st.sidebar.slider(
            "Monthly charges range",
            min_value=min_chg,
            max_value=max_chg,
            value=(min_chg, max_chg),
            step=1.0,
        )
        df = df[df["MonthlyCharges"].between(charge_range[0], charge_range[1])]

    return df


def render_metrics(df: pd.DataFrame) -> None:
    total_customers = len(df)
    churn_rate = 0.0
    if "Churn" in df.columns:
        churn_rate = 100.0 * df["Churn"].eq("Yes").sum() / max(total_customers, 1)

    avg_tenure = df["tenure"].mean() if "tenure" in df.columns else 0
    avg_monthly = df["MonthlyCharges"].mean() if "MonthlyCharges" in df.columns else 0
    avg_total = df["TotalCharges"].mean() if "TotalCharges" in df.columns else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total customers", f"{total_customers:,}")
    col2.metric("Churn rate", f"{churn_rate:.1f}%")
    col3.metric("Average tenure", f"{avg_tenure:.1f} months")
    col4.metric("Average monthly charge", f"${avg_monthly:,.2f}")

    if "TotalCharges" in df.columns:
        st.markdown(f"**Average total charges:** ${avg_total:,.2f}")


def plot_churn_breakdown(df: pd.DataFrame) -> None:
    if "Churn" not in df.columns:
        return

    st.subheader("Churn breakdown")
    churn_counts = df["Churn"].value_counts().reset_index()
    churn_counts.columns = ["Churn", "Count"]
    fig = px.pie(churn_counts, names="Churn", values="Count", color="Churn", title="Churn distribution")
    st.plotly_chart(fig, use_container_width=True)

    if "Contract" in df.columns:
        contract_churn = (
            df.groupby(["Contract", "Churn"]).size().reset_index(name="Count")
        )
        fig2 = px.bar(
            contract_churn,
            x="Contract",
            y="Count",
            color="Churn",
            barmode="group",
            title="Churn by contract type",
        )
        st.plotly_chart(fig2, use_container_width=True)

    if "InternetService" in df.columns:
        internet_churn = (
            df.groupby(["InternetService", "Churn"]).size().reset_index(name="Count")
        )
        fig3 = px.bar(
            internet_churn,
            x="InternetService",
            y="Count",
            color="Churn",
            barmode="group",
            title="Churn by internet service",
        )
        st.plotly_chart(fig3, use_container_width=True)


def plot_distributions(df: pd.DataFrame) -> None:
    st.subheader("Customer behavior and distribution")

    if "tenure" in df.columns:
        fig = px.histogram(df, x="tenure", nbins=30, title="Tenure distribution")
        st.plotly_chart(fig, use_container_width=True)

    if "MonthlyCharges" in df.columns:
        fig = px.histogram(df, x="MonthlyCharges", nbins=30, title="Monthly charges distribution")
        st.plotly_chart(fig, use_container_width=True)

    if "TotalCharges" in df.columns:
        fig = px.histogram(df, x="TotalCharges", nbins=30, title="Total charges distribution")
        st.plotly_chart(fig, use_container_width=True)


def plot_service_summary(df: pd.DataFrame) -> None:
    st.subheader("Service summary")

    if "PaymentMethod" in df.columns:
        payment_counts = df["PaymentMethod"].value_counts().reset_index()
        payment_counts.columns = ["PaymentMethod", "Count"]
        fig = px.bar(payment_counts, x="PaymentMethod", y="Count", title="Customers by payment method")
        st.plotly_chart(fig, use_container_width=True)

    if "OnlineSecurity" in df.columns:
        security_counts = df["OnlineSecurity"].value_counts().reset_index()
        security_counts.columns = ["OnlineSecurity", "Count"]
        fig = px.bar(security_counts, x="OnlineSecurity", y="Count", title="Online security subscription")
        st.plotly_chart(fig, use_container_width=True)


def main() -> None:
    st.set_page_config(
        page_title="Telco Customer Churn Dashboard",
        page_icon="📊",
        layout="wide",
    )

    st.title("Telco Customer Churn Dashboard")
    st.markdown(
        "Use this dashboard to explore the Telco churn dataset, inspect customer segments, and analyze churn trends."
    )

    st.sidebar.header("Data source")
    uploaded_file = st.sidebar.file_uploader("Upload a CSV dataset", type=["csv"])

    if uploaded_file is not None:
        df = load_data(uploaded_file)
        st.sidebar.success("Loaded uploaded dataset")
    else:
        if not os.path.exists(DEFAULT_DATA_PATH):
            st.error(f"Default dataset not found: {DEFAULT_DATA_PATH}")
            return
        df = load_data(DEFAULT_DATA_PATH)
        st.sidebar.info(f"Loaded default dataset: {DEFAULT_DATA_PATH}")

    st.sidebar.markdown("---")
    st.sidebar.write("Use the filters below to narrow the dataset.")

    filtered_df = filter_data(df)

    render_metrics(filtered_df)
    plot_churn_breakdown(filtered_df)
    plot_distributions(filtered_df)
    plot_service_summary(filtered_df)

    st.subheader("Filtered dataset preview")
    st.dataframe(filtered_df.head(20))

    with st.expander("Show full dataset details"):
        st.write("Rows:", filtered_df.shape[0])
        st.write("Columns:", filtered_df.shape[1])
        st.write(filtered_df)


if __name__ == "__main__":
    main()
