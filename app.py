from pathlib import Path
import math
import shutil

import altair as alt
import pandas as pd
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AfriBiz AI | MSME Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

APP_DIR = Path(__file__).resolve().parent

RECORDS_FILE = APP_DIR / "business_records_annual.csv"
EXPENSES_FILE = APP_DIR / "expense_details_annual.csv"

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

MONTH_NUMBERS = {month: i for i, month in enumerate(MONTHS, 1)}

CATEGORIES = [
    "Rent", "Salaries", "Inventory", "Transport",
    "Utilities", "Marketing", "Equipment",
    "Communication", "Other"
]

RECORD_COLUMNS = ["Year", "Month", "Sales", "Expenses"]
EXPENSE_COLUMNS = ["Year", "Month", "Category", "Amount", "Notes"]

SAMPLE_RECORDS = pd.DataFrame([
    {"Year": 2026, "Month": "May", "Sales": 50000.0, "Expenses": 35000.0},
    {"Year": 2026, "Month": "June", "Sales": 55000.0, "Expenses": 38000.0},
    {"Year": 2026, "Month": "July", "Sales": 52000.0, "Expenses": 40000.0},
    {"Year": 2026, "Month": "August", "Sales": 60000.0, "Expenses": 42000.0},
    {"Year": 2026, "Month": "September", "Sales": 72000.0, "Expenses": 45000.0},
])

EMPTY_RECORDS = pd.DataFrame(columns=RECORD_COLUMNS)
EMPTY_EXPENSES = pd.DataFrame(columns=EXPENSE_COLUMNS)


# ============================================================
# PAGE DESIGN AND CUSTOM CSS
# ============================================================

st.markdown("""
<style>
.stApp {
    background: #F4F8F6;
    color: #20352E;
    font-family: "Segoe UI", Arial, sans-serif;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #174B3A !important;
    font-weight: 700 !important;
}

p, label {
    color: #33483F;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #123D30, #1C5945);
}

section[data-testid="stSidebar"] * {
    color: white;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] {
    background: white;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] * {
    color: #174B3A !important;
}

/* Header */
.afribiz-header {
    background: linear-gradient(120deg, #123D30, #087653 65%, #15966D);
    padding: 28px;
    border-radius: 17px;
    margin-bottom: 20px;
    box-shadow: 0 6px 20px rgba(20,65,48,.13);
}

.afribiz-title {
    color: white !important;
    font-size: 2.4rem;
    font-weight: 800;
    margin: 0;
}

.afribiz-subtitle {
    color: #D8F3E6 !important;
    font-size: 1.05rem;
    margin-top: 8px;
}

.afribiz-tagline {
    color: #D8F3E6 !important;
    font-size: .84rem;
    margin-top: 12px;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E1EBE5;
    border-left: 5px solid #168565;
    padding: 16px;
    border-radius: 12px;
    box-shadow: 0 3px 12px rgba(24,61,46,.05);
    min-height: 110px;
}

div[data-testid="stMetricLabel"] {
    color: #62766B !important;
    font-weight: 650 !important;
}

div[data-testid="stMetricValue"] {
    color: #174B3A !important;
    font-weight: 750 !important;
    font-size: 1.5rem !important;
}

/* Navigation tabs */
div[data-testid="stTabs"] button[role="tab"] {
    color: #087653 !important;
    font-weight: 900 !important;
    font-size: 16px !important;
}

div[data-testid="stTabs"] button[role="tab"] *,
div[data-testid="stTabs"] button[role="tab"] p {
    color: #087653 !important;
    font-weight: 900 !important;
}

div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: #064E3B !important;
    font-weight: 900 !important;
}

div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background-color: #087653 !important;
    height: 4px !important;
}

div[data-testid="stTabs"] button[role="tab"]:hover {
    color: #16A34A !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg, #087653, #15966D);
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: 650;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #075B40;
    color: white !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background: white !important;
    color: #20352E !important;
    border: 1px solid #CBDCD2 !important;
    border-radius: 8px !important;
}

/* Tables and charts */
div[data-testid="stDataFrame"],
div[data-testid="stVegaLiteChart"] {
    background: white;
    border: 1px solid #E1EBE5;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Footer */
.afribiz-footer {
    text-align: center;
    color: #718279;
    font-size: .82rem;
    padding: 25px 5px 10px;
    border-top: 1px solid #DFE9E3;
    margin-top: 35px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# VALIDATION AND DATA NORMALIZATION
# ============================================================

def validate_records(data):
    if not set(RECORD_COLUMNS).issubset(data.columns):
        return False, "The annual records file is missing required columns."

    if data.empty:
        return True, "No records entered."

    df = data.copy()
    df["Month"] = df["Month"].astype(str).str.strip()

    if not df["Month"].isin(MONTHS).all():
        return False, "Use valid month names from January to December."

    try:
        years = pd.to_numeric(df["Year"], errors="raise")
        sales = pd.to_numeric(df["Sales"], errors="raise")
        expenses = pd.to_numeric(df["Expenses"], errors="raise")
    except (ValueError, TypeError):
        return False, "Year, sales and expenses must be numeric."

    if years.isna().any() or (years % 1 != 0).any():
        return False, "Year must be a whole number."

    if ((years < 2000) | (years > 2100)).any():
        return False, "Year must be between 2000 and 2100."

    if sales.isna().any() or expenses.isna().any():
        return False, "Sales and expenses must both be entered."

    if (sales < 0).any() or (expenses < 0).any():
        return False, "Negative sales and expenses are not allowed."

    if not all(math.isfinite(float(v)) for v in sales):
        return False, "Sales must contain valid finite numbers."

    if not all(math.isfinite(float(v)) for v in expenses):
        return False, "Expenses must contain valid finite numbers."

    duplicates = pd.DataFrame({
        "Year": years.astype(int),
        "Month": df["Month"],
    }).duplicated(keep=False)

    if duplicates.any():
        return False, "Duplicate year/month records were found."

    return True, "Records are valid."


def validate_expenses(data):
    if not set(EXPENSE_COLUMNS).issubset(data.columns):
        return False, "The expense file is missing required columns."

    if data.empty:
        return True, "No expense details."

    df = data.copy()
    df["Month"] = df["Month"].astype(str).str.strip()
    df["Category"] = df["Category"].astype(str).str.strip()

    if not df["Month"].isin(MONTHS).all():
        return False, "An invalid expense month was found."

    if not df["Category"].isin(CATEGORIES).all():
        return False, "An invalid expense category was found."

    try:
        years = pd.to_numeric(df["Year"], errors="raise")
        amounts = pd.to_numeric(df["Amount"], errors="raise")
    except (ValueError, TypeError):
        return False, "Expense year and amount must be numeric."

    if years.isna().any() or (years % 1 != 0).any():
        return False, "Expense year must be a whole number."

    if ((years < 2000) | (years > 2100)).any():
        return False, "Expense year must be between 2000 and 2100."

    if amounts.isna().any() or (amounts < 0).any():
        return False, "Expense amounts must be non-negative."

    if not all(math.isfinite(float(v)) for v in amounts):
        return False, "Expense amounts must be finite numbers."

    return True, "Expense details are valid."


# ============================================================
# SAFE CSV STORAGE
# ============================================================

def backup_existing_file(file_path):
    if file_path.exists():
        backup_path = file_path.with_suffix(file_path.suffix + ".bak")
        shutil.copy2(file_path, backup_path)


def safe_save_csv(data, file_path):
    temporary_file = file_path.with_suffix(".tmp")
    data.to_csv(temporary_file, index=False)
    temporary_file.replace(file_path)


def save_records(data):
    df = data[RECORD_COLUMNS].copy()
    valid, message = validate_records(df)

    if not valid:
        raise ValueError(message)

    backup_existing_file(RECORDS_FILE)
    safe_save_csv(df, RECORDS_FILE)


def save_expenses(data):
    df = data[EXPENSE_COLUMNS].copy()
    valid, message = validate_expenses(df)

    if not valid:
        raise ValueError(message)

    backup_existing_file(EXPENSES_FILE)
    safe_save_csv(df, EXPENSES_FILE)


def load_records():
    if not RECORDS_FILE.exists():
        save_records(SAMPLE_RECORDS)
        return SAMPLE_RECORDS.copy()

    try:
        data = pd.read_csv(RECORDS_FILE)
        valid, message = validate_records(data)

        if not valid:
            st.error(f"Could not load annual records: {message}")
            return EMPTY_RECORDS.copy()

        data = data[RECORD_COLUMNS].copy()
        data["Year"] = pd.to_numeric(data["Year"]).astype(int)
        data["Sales"] = pd.to_numeric(data["Sales"])
        data["Expenses"] = pd.to_numeric(data["Expenses"])
        data["Month"] = data["Month"].astype(str).str.strip()

        return data

    except Exception as error:
        st.error(f"Could not read annual records: {error}")
        return EMPTY_RECORDS.copy()


def load_expenses():
    if not EXPENSES_FILE.exists():
        return EMPTY_EXPENSES.copy()

    try:
        data = pd.read_csv(EXPENSES_FILE)

        for column in EXPENSE_COLUMNS:
            if column not in data.columns:
                data[column] = ""

        data = data[EXPENSE_COLUMNS].copy()
        data["Year"] = pd.to_numeric(data["Year"], errors="coerce")
        data["Amount"] = pd.to_numeric(data["Amount"], errors="coerce")
        data["Month"] = data["Month"].fillna("").astype(str).str.strip()
        data["Category"] = data["Category"].fillna("").astype(str).str.strip()
        data["Notes"] = data["Notes"].fillna("").astype(str)

        if data[["Year", "Amount"]].isna().any().any():
            st.error("Some expense rows contain missing year or amount values.")
            return EMPTY_EXPENSES.copy()

        data["Year"] = data["Year"].astype(int)

        valid, message = validate_expenses(data)

        if not valid:
            st.error(f"Expense data validation issue: {message}")
            return EMPTY_EXPENSES.copy()

        return data

    except Exception as error:
        st.error(f"Could not read expense details: {error}")
        return EMPTY_EXPENSES.copy()


# ============================================================
# FINANCIAL REPORTING
# ============================================================

def prepare_annual_report(records, year):
    year_data = records[records["Year"] == year].copy()

    report = pd.DataFrame({"Month": MONTHS})

    if not year_data.empty:
        report = report.merge(
            year_data[["Month", "Sales", "Expenses"]],
            on="Month",
            how="left",
        )
    else:
        report["Sales"] = float("nan")
        report["Expenses"] = float("nan")

    report["Profit"] = report["Sales"] - report["Expenses"]

    report["Profit Margin (%)"] = report.apply(
        lambda row: (
            row["Profit"] / row["Sales"] * 100
            if pd.notna(row["Sales"]) and row["Sales"] > 0
            else float("nan")
        ),
        axis=1,
    )

    report["Status"] = report["Sales"].notna().map({
        True: "Recorded",
        False: "Missing",
    })

    return report


def calculate_totals(report):
    recorded = report.dropna(subset=["Sales", "Expenses"])

    sales = float(recorded["Sales"].sum())
    expenses = float(recorded["Expenses"].sum())
    profit = sales - expenses

    margin = profit / sales * 100 if sales > 0 else None

    return {
        "sales": sales,
        "expenses": expenses,
        "profit": profit,
        "margin": margin,
        "months_recorded": len(recorded),
        "months_missing": 12 - len(recorded),
    }


def format_etb(value):
    if pd.isna(value):
        return "—"
    return f"ETB {value:,.2f}"


def linear_forecast(report, year):
    """Experimental linear trend estimate, not a trained AI prediction."""

    observed = report.dropna(subset=["Sales", "Expenses"]).copy()

    if len(observed) < 3:
        return None

    observed["Month Number"] = observed["Month"].map(MONTH_NUMBERS)
    observed = observed.sort_values("Month Number")

    x = observed["Month Number"].astype(float).tolist()

    def estimate(values):
        y = [float(v) for v in values]
        x_mean = sum(x) / len(x)
        y_mean = sum(y) / len(y)

        denominator = sum((v - x_mean) ** 2 for v in x)

        if denominator == 0:
            return y_mean

        slope = sum(
            (xi - x_mean) * (yi - y_mean)
            for xi, yi in zip(x, y)
        ) / denominator

        intercept = y_mean - slope * x_mean
        return intercept + slope * (max(x) + 1)

    sales_estimate = estimate(observed["Sales"].tolist())
    expense_estimate = estimate(observed["Expenses"].tolist())

    next_month_number = int(max(x) + 1)

    if next_month_number > 12:
        next_month = "January"
        next_year = year + 1
    else:
        next_month = MONTHS[next_month_number - 1]
        next_year = year

    return {
        "sales": max(0, sales_estimate),
        "expenses": max(0, expense_estimate),
        "profit": sales_estimate - expense_estimate,
        "months_used": len(observed),
        "last_month": observed.iloc[-1]["Month"],
        "next_month": next_month,
        "next_year": next_year,
    }


def make_recommendations(report, totals, expense_data):
    recommendations = []
    recorded = report.dropna(subset=["Sales", "Expenses"])

    if recorded.empty:
        return ["Enter monthly sales and expenses to receive business prompts."]

    if totals["months_missing"] > 0:
        recommendations.append(
            f"Complete the {totals['months_missing']} missing months "
            "before relying on annual comparisons or trend estimates."
        )

    if totals["profit"] > 0:
        recommendations.append(
            "Recorded sales exceed recorded expenses. Monitor cash flow, "
            "collection of payments and operating costs."
        )
    elif totals["profit"] < 0:
        recommendations.append(
            "Recorded expenses exceed sales. Review the main cost areas "
            "and investigate possible ways to improve revenue or manage costs."
        )
    else:
        recommendations.append(
            "Recorded sales and expenses are equal. Review pricing, costs "
            "and cash flow to understand the business position."
        )

    if totals["margin"] is not None and totals["margin"] < 10:
        recommendations.append(
            f"The recorded profit margin is {totals['margin']:.1f}%. "
            "Review pricing, direct costs and operating expenses."
        )

    if len(recorded) >= 2:
        ordered = recorded.copy()
        ordered["Month Number"] = ordered["Month"].map(MONTH_NUMBERS)
        ordered = ordered.sort_values("Month Number")

        previous = ordered.iloc[-2]
        latest = ordered.iloc[-1]

        if latest["Expenses"] > previous["Expenses"]:
            difference = latest["Expenses"] - previous["Expenses"]
            recommendations.append(
                f"Expenses increased by {format_etb(difference)} from "
                f"{previous['Month']} to {latest['Month']}. "
                "Review the transactions behind the increase."
            )

        if latest["Profit"] < previous["Profit"]:
            recommendations.append(
                f"Profit decreased from {previous['Month']} to "
                f"{latest['Month']}. Compare sales and expense movements."
            )

    if not expense_data.empty:
        category_totals = expense_data.groupby("Category")["Amount"].sum()

        if not category_totals.empty:
            largest_category = category_totals.idxmax()
            largest_amount = category_totals.max()

            recommendations.append(
                f"{largest_category} is the largest entered expense category "
                f"at {format_etb(largest_amount)}. Review the underlying "
                "transactions before making cost decisions."
            )
    else:
        recommendations.append(
            "Add expense-category details to understand where business "
            "money is being spent."
        )

    return recommendations


# ============================================================
# BUSINESS ASSISTANT RESPONSE LOGIC
# ============================================================

def answer_business_question(question, report, totals, expense_data, year):
    q = question.lower()
    recorded = report.dropna(subset=["Sales", "Expenses"])

    if recorded.empty:
        return (
            "No monthly financial records are available for this year. "
            "Enter sales and expenses first."
        )

    if any(word in q for word in [
        "category", "categories", "largest expense", "highest expense category"
    ]):
        if expense_data.empty:
            return (
                "No expense-category details have been entered. "
                "Use the Expense Management tab to add categories such as "
                "rent, salaries, transport or utilities."
            )

        categories = (
            expense_data.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        largest = categories.index[0]

        return (
            f"The largest entered expense category for {year} is "
            f"{largest}, totalling {format_etb(categories.iloc[0])}. "
            "This total is based on the separately entered expense details. "
            "It does not automatically change the monthly financial totals."
        )

    if any(word in q for word in [
        "forecast", "predict", "prediction", "next month", "estimate"
    ]):
        result = linear_forecast(report, year)

        if result is None:
            return (
                "At least three recorded months are required for a basic "
                "statistical trend estimate."
            )

        return (
            f"Experimental estimate for {result['next_month']} "
            f"{result['next_year']}:\n\n"
            f"- Estimated sales: {format_etb(result['sales'])}\n"
            f"- Estimated expenses: {format_etb(result['expenses'])}\n"
            f"- Estimated profit/loss: {format_etb(result['profit'])}\n\n"
            "This is a basic statistical trend estimate, not a trained AI "
            "prediction. It may be unreliable and should not be treated "
            "as a guarantee of future performance."
        )

    if any(word in q for word in [
        "compare", "comparison", "change", "changed", "why", "increased",
        "decreased", "difference"
    ]):
        if len(recorded) < 2:
            return "At least two recorded months are needed for comparison."

        ordered = recorded.copy()
        ordered["Month Number"] = ordered["Month"].map(MONTH_NUMBERS)
        ordered = ordered.sort_values("Month Number")

        previous = ordered.iloc[-2]
        latest = ordered.iloc[-1]

        sales_change = latest["Sales"] - previous["Sales"]
        expense_change = latest["Expenses"] - previous["Expenses"]
        profit_change = latest["Profit"] - previous["Profit"]

        return (
            f"Comparing {latest['Month']} with {previous['Month']}:\n\n"
            f"- Sales change: {format_etb(sales_change)}\n"
            f"- Expense change: {format_etb(expense_change)}\n"
            f"- Profit change: {format_etb(profit_change)}\n\n"
            "These figures show what changed, but they do not by themselves "
            "prove why it changed. Review the underlying business activity."
        )

    if any(word in q for word in ["sales", "revenue", "turnover"]):
        best = recorded.loc[recorded["Sales"].idxmax()]

        return (
            f"Total recorded sales for {year} are "
            f"{format_etb(totals['sales'])}.\n\n"
            f"The highest sales month is {best['Month']}, with "
            f"{format_etb(best['Sales'])}."
        )

    if any(word in q for word in ["profit", "loss", "margin", "profitable"]):
        best = recorded.loc[recorded["Profit"].idxmax()]
        weakest = recorded.loc[recorded["Profit"].idxmin()]

        margin_text = (
            f"{totals['margin']:.1f}%"
            if totals["margin"] is not None else "Not available"
        )

        return (
            f"Recorded financial results for {year}:\n\n"
            f"- Total sales: {format_etb(totals['sales'])}\n"
            f"- Total expenses: {format_etb(totals['expenses'])}\n"
            f"- Profit/loss: {format_etb(totals['profit'])}\n"
            f"- Profit margin: {margin_text}\n\n"
            f"Highest monthly profit: {best['Month']} "
            f"({format_etb(best['Profit'])}).\n\n"
            f"Lowest monthly profit: {weakest['Month']} "
            f"({format_etb(weakest['Profit'])})."
        )

    if any(word in q for word in ["expense", "expenses", "cost", "spending"]):
        response = (
            f"Total recorded monthly expenses for {year} are "
            f"{format_etb(totals['expenses'])}."
        )

        if not expense_data.empty:
            category_totals = expense_data.groupby("Category")["Amount"].sum()
            largest = category_totals.idxmax()

            response += (
                f"\n\nThe largest separately entered expense category is "
                f"{largest}, at {format_etb(category_totals.max())}."
            )
        else:
            response += (
                "\n\nNo individual expense-category details have been entered."
            )

        return response

    return (
        f"Here is your recorded financial summary for {year}:\n\n"
        f"- Sales: {format_etb(totals['sales'])}\n"
        f"- Expenses: {format_etb(totals['expenses'])}\n"
        f"- Profit/loss: {format_etb(totals['profit'])}\n\n"
        "You can also ask about sales, expenses, profit margin, "
        "expense categories, monthly comparisons or the next-month estimate."
    )


# ============================================================
# SESSION INITIALIZATION
# ============================================================

if "records" not in st.session_state:
    st.session_state.records = load_records()

if "expense_details" not in st.session_state:
    st.session_state.expense_details = load_expenses()


# ============================================================
# HEADER AND DEMONSTRATION NOTICE
# ============================================================

st.markdown("""
<div class="afribiz-header">
    <div class="afribiz-title">📊 AfriBiz AI</div>
    <div class="afribiz-subtitle">
        Affordable business intelligence for African micro, small
        and medium-sized enterprises
    </div>
    <div class="afribiz-tagline">
        BUSINESS PERFORMANCE &nbsp; • &nbsp;
        FINANCIAL INSIGHTS &nbsp; • &nbsp;
        BETTER DECISIONS
    </div>
</div>
""", unsafe_allow_html=True)

st.info(
    "DEMONSTRATION PROTOTYPE — Financial figures are illustrative. "
    "This version uses programmed business rules and statistical calculations. "
    "It does not yet use a trained AI model or connected generative AI service."
)

st.caption(
    "Local demonstration storage only. Do not enter confidential customer "
    "information or real business financial records."
)


# ============================================================
# SIDEBAR AND SELECTED FINANCIAL YEAR
# ============================================================

records = st.session_state.records

available_years = [2026]

if not records.empty:
    available_years.extend(records["Year"].astype(int).unique().tolist())

available_years = sorted(set(available_years))

st.sidebar.markdown("## 📊 AfriBiz AI")
st.sidebar.caption("MSME business intelligence demonstration")

selected_year = st.sidebar.selectbox(
    "Financial year",
    options=available_years,
    index=available_years.index(2026) if 2026 in available_years else 0,
)

st.sidebar.divider()
st.sidebar.markdown("### Quick information")
st.sidebar.write("**Currency:** ETB")
st.sidebar.write("**Reporting period:** January–December")
st.sidebar.write("**Storage:** Local CSV files")
st.sidebar.write("**Product stage:** Early prototype")
st.sidebar.divider()
st.sidebar.caption(
    "Designed to explore accessible business guidance for enterprises "
    "across different industries."
)


# ============================================================
# COMMON SELECTED-YEAR DATA
# ============================================================

annual_report = prepare_annual_report(
    st.session_state.records,
    selected_year,
)

totals = calculate_totals(annual_report)

year_expenses = st.session_state.expense_details[
    st.session_state.expense_details["Year"] == selected_year
].copy()


# ============================================================
# MAIN NAVIGATION
# ============================================================

tab_dashboard, tab_records, tab_expenses, tab_assistant, tab_about = st.tabs([
    "📊 Overview",
    "📝 Financial Records",
    "💰 Expense Management",
    "🤖 Business Assistant",
    "ℹ️ About AfriBiz AI",
])


# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with tab_dashboard:

    st.subheader(f"{selected_year} Business Performance Overview")
    st.caption("A summary of recorded financial performance for the selected year.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Total Sales", format_etb(totals["sales"]))
    col2.metric("🧾 Total Expenses", format_etb(totals["expenses"]))
    col3.metric("📈 Profit / Loss", format_etb(totals["profit"]))

    margin_text = (
        f"{totals['margin']:.1f}%"
        if totals["margin"] is not None else "N/A"
    )
    col4.metric("🎯 Profit Margin", margin_text)

    st.divider()

    st.markdown("### 📅 Reporting completeness")

    completeness = totals["months_recorded"] / 12
    progress_col, count_col = st.columns([3, 1])

    with progress_col:
        st.progress(completeness)

    with count_col:
        st.metric("Months recorded", f"{totals['months_recorded']} / 12")

    if totals["months_missing"] > 0:
        st.warning(
            f"{totals['months_missing']} months have no records. "
            "Missing months are not treated as zero sales or expenses."
        )
    else:
        st.success("All 12 months have records.")

    st.divider()

    st.markdown("### 💡 Financial performance snapshot")

    if totals["months_recorded"] == 0:
        st.info("Enter financial records to review business performance.")
    elif totals["profit"] > 0:
        st.success(
            "Recorded sales exceed recorded expenses. "
            "This is a positive result for the periods entered."
        )
    elif totals["profit"] < 0:
        st.warning(
            "Recorded expenses exceed recorded sales. "
            "Review the figures and underlying business activity."
        )
    else:
        st.info("Recorded sales and expenses are equal.")

    st.caption(
        "This is a basic calculation from entered figures, not a validated "
        "financial health rating, credit score or professional assessment."
    )

    st.divider()

    st.markdown("### 📋 Monthly financial performance")

    st.dataframe(
        annual_report,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Sales": st.column_config.NumberColumn(
                "Sales (ETB)", format="%,.2f"
            ),
            "Expenses": st.column_config.NumberColumn(
                "Expenses (ETB)", format="%,.2f"
            ),
            "Profit": st.column_config.NumberColumn(
                "Profit / Loss (ETB)", format="%,.2f"
            ),
            "Profit Margin (%)": st.column_config.NumberColumn(
                "Profit Margin", format="%.1f%%"
            ),
        },
    )

    st.divider()

    st.markdown("### 📈 Financial performance trends")

    chart_data = annual_report.dropna(
        subset=["Sales", "Expenses"]
    ).copy()

    if not chart_data.empty:

        chart_long = chart_data.melt(
            id_vars=["Month"],
            value_vars=["Sales", "Expenses", "Profit"],
            var_name="Financial measure",
            value_name="Amount",
        )

        chart = (
            alt.Chart(chart_long)
            .mark_line(
                point=alt.OverlayMarkDef(filled=True, size=75),
                strokeWidth=3,
            )
            .encode(
                x=alt.X(
                    "Month:N",
                    sort=MONTHS,
                    title="Financial month",
                    axis=alt.Axis(labelAngle=0),
                ),
                y=alt.Y(
                    "Amount:Q",
                    title="Amount (ETB)",
                    axis=alt.Axis(format=",.0f"),
                ),
                color=alt.Color(
                    "Financial measure:N",
                    scale=alt.Scale(
                        domain=["Sales", "Expenses", "Profit"],
                        range=["#168565", "#E59A37", "#3478C5"],
                    ),
                ),
                tooltip=[
                    "Month",
                    "Financial measure",
                    alt.Tooltip("Amount:Q", format=",.2f"),
                ],
            )
            .properties(
                height=360,
                title="Monthly sales, expenses and profit",
            )
            .interactive()
        )

        st.altair_chart(chart, use_container_width=True)

    else:
        st.info("Enter monthly records to display financial trends.")

    st.divider()

    st.markdown("### 🔍 Compare two months")

    recorded_months = chart_data["Month"].tolist()

    if len(recorded_months) >= 2:

        compare1, compare2 = st.columns(2)

        with compare1:
            first_month = st.selectbox(
                "First month",
                recorded_months,
                index=0,
                key="comparison_first",
            )

        with compare2:
            second_month = st.selectbox(
                "Second month",
                recorded_months,
                index=len(recorded_months) - 1,
                key="comparison_second",
            )

        first = annual_report[annual_report["Month"] == first_month].iloc[0]
        second = annual_report[annual_report["Month"] == second_month].iloc[0]

        if first_month != second_month:
            a, b, c = st.columns(3)

            a.metric(
                "Sales difference",
                format_etb(second["Sales"] - first["Sales"]),
            )
            b.metric(
                "Expense difference",
                format_etb(second["Expenses"] - first["Expenses"]),
            )
            c.metric(
                "Profit difference",
                format_etb(second["Profit"] - first["Profit"]),
            )

            st.caption(f"Comparison: {second_month} minus {first_month}.")
        else:
            st.info("Select two different months to compare.")

    else:
        st.info("At least two recorded months are needed for comparison.")

    st.divider()

    st.markdown("### 🏆 Performance highlights")

    recorded = annual_report.dropna(subset=["Sales", "Expenses"])

    if recorded.empty:
        st.info("No monthly records are available.")
    else:
        best_sales = recorded.loc[recorded["Sales"].idxmax()]
        best_profit = recorded.loc[recorded["Profit"].idxmax()]
        lowest_profit = recorded.loc[recorded["Profit"].idxmin()]

        a, b, c = st.columns(3)

        a.metric(
            "Highest sales month",
            best_sales["Month"],
            format_etb(best_sales["Sales"]),
        )
        b.metric(
            "Highest profit month",
            best_profit["Month"],
            format_etb(best_profit["Profit"]),
        )
        c.metric(
            "Lowest profit month",
            lowest_profit["Month"],
            format_etb(lowest_profit["Profit"]),
        )

    st.divider()

    st.markdown("### 🎯 Business action centre")

    recommendations = make_recommendations(
        annual_report,
        totals,
        year_expenses,
    )

    for number, recommendation in enumerate(recommendations, start=1):
        with st.container(border=True):
            st.markdown(f"**{number}.** {recommendation}")

    st.caption(
        "These are automated prompts based on entered figures. "
        "They do not establish the cause of a business result."
    )

    st.divider()

    st.markdown("### 🔮 Next-period trend estimate")

    forecast = linear_forecast(annual_report, selected_year)

    if forecast:

        st.write(
            f"Experimental estimate for **{forecast['next_month']} "
            f"{forecast['next_year']}**"
        )

        a, b, c = st.columns(3)

        a.metric("Estimated sales", format_etb(forecast["sales"]))
        b.metric("Estimated expenses", format_etb(forecast["expenses"]))
        c.metric("Estimated profit / loss", format_etb(forecast["profit"]))

        st.caption(
            f"Basic linear trend using {forecast['months_used']} recorded "
            f"months, through {forecast['last_month']}."
        )

        st.warning(
            "This is an experimental statistical estimate, not a trained "
            "AI prediction. It may be unreliable with limited data, missing "
            "months or changing business conditions."
        )

        if totals["months_missing"] > 0:
            st.info(
                "Some months are missing. Complete the records before "
                "using this estimate for planning."
            )

    else:
        st.info(
            "At least three recorded months are required for a basic "
            "statistical trend estimate."
        )

    st.divider()

    st.markdown("### ⬇️ Export your annual report")

    st.download_button(
        "📥 Download annual report (CSV)",
        data=annual_report.to_csv(index=False).encode("utf-8"),
        file_name=f"afribiz_annual_report_{selected_year}.csv",
        mime="text/csv",
        use_container_width=True,
    )


# ============================================================
# TAB 2 — FINANCIAL RECORDS
# ============================================================

with tab_records:

    st.subheader(f"📝 Monthly Financial Records — {selected_year}")

    st.write(
        "Enter monthly sales and expenses for your enterprise. "
        "The application is designed for businesses across different industries."
    )

    st.info(
        "Enter both sales and expenses for a month, or leave both blank "
        "if that month's records are unavailable. Zero is accepted as a "
        "recorded value; a blank month is treated as missing."
    )

    current_year_records = st.session_state.records[
        st.session_state.records["Year"] == selected_year
    ].copy()

    editor_data = pd.DataFrame({"Month": MONTHS})

    if not current_year_records.empty:
        editor_data = editor_data.merge(
            current_year_records[["Month", "Sales", "Expenses"]],
            on="Month",
            how="left",
        )
    else:
        editor_data["Sales"] = None
        editor_data["Expenses"] = None

    edited_records = st.data_editor(
        editor_data,
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        disabled=["Month"],
        column_config={
            "Month": st.column_config.TextColumn("Month"),
            "Sales": st.column_config.NumberColumn(
                "Sales (ETB)",
                min_value=0.0,
                step=100.0,
                format="%.2f",
            ),
            "Expenses": st.column_config.NumberColumn(
                "Expenses (ETB)",
                min_value=0.0,
                step=100.0,
                format="%.2f",
            ),
        },
        key=f"annual_records_editor_{selected_year}",
    )

    if st.button(
        "💾 Save monthly records",
        type="primary",
        use_container_width=True,
    ):
        try:
            entered = edited_records.copy()

            entered = entered.dropna(
                subset=["Sales", "Expenses"],
                how="all",
            )

            partial = entered[
                entered["Sales"].isna()
                | entered["Expenses"].isna()
            ]

            if not partial.empty:
                raise ValueError(
                    "For each month, enter both sales and expenses, "
                    "or leave both blank."
                )

            entered["Year"] = selected_year
            entered = entered[RECORD_COLUMNS]

            other_years = st.session_state.records[
                st.session_state.records["Year"] != selected_year
            ]

            combined = pd.concat(
                [other_years, entered],
                ignore_index=True,
            )

            valid, message = validate_records(combined)

            if not valid:
                raise ValueError(message)

            save_records(combined)
            st.session_state.records = combined

            st.success("Monthly financial records saved successfully.")
            st.rerun()

        except Exception as error:
            st.error(f"Could not save records: {error}")

    st.caption(
        f"Storage file: {RECORDS_FILE.name}. "
        "A backup is created before an existing file is replaced."
    )

    st.divider()

    # Current-year saved records
    st.markdown("### 📄 Current year record summary")

    current_saved = st.session_state.records[
        st.session_state.records["Year"] == selected_year
    ].copy()

    if current_saved.empty:
        st.info("No saved records for this year.")

    else:
        current_saved["Month Number"] = (
            current_saved["Month"].map(MONTH_NUMBERS)
        )

        current_saved = current_saved.sort_values("Month Number")
        current_saved = current_saved.drop(columns=["Month Number"])

        st.dataframe(
            current_saved,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Year": st.column_config.NumberColumn(
                    "Year",
                    format="%d",
                ),
                "Sales": st.column_config.NumberColumn(
                    "Sales (ETB)",
                    format="%,.2f",
                ),
                "Expenses": st.column_config.NumberColumn(
                    "Expenses (ETB)",
                    format="%,.2f",
                ),
            },
        )

        st.divider()

        st.markdown("### 📊 Annual Financial Summary")

        total_sales = float(current_saved["Sales"].sum())
        total_expenses = float(current_saved["Expenses"].sum())
        total_profit = total_sales - total_expenses

        profit_margin = (
            (total_profit / total_sales) * 100
            if total_sales > 0 else None
        )

        margin_text = (
            f"{profit_margin:.1f}%"
            if profit_margin is not None else "N/A"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("💰 Total Sales", format_etb(total_sales))
        col2.metric("🧾 Total Expenses", format_etb(total_expenses))
        col3.metric("📈 Profit / Loss", format_etb(total_profit))
        col4.metric("🎯 Profit Margin", margin_text)

        st.caption(
            f"Summary based on {len(current_saved)} recorded months "
            f"for {selected_year}. Missing months are excluded."
        )


# ============================================================
# TAB 3 — EXPENSE MANAGEMENT
# ============================================================

with tab_expenses:

    st.subheader(f"💰 Expense Management — {selected_year}")

    st.write(
        "Record individual business expenses to understand how money "
        "is being spent across different categories."
    )

    st.info(
        "Expense-category details are stored separately from monthly "
        "financial totals. They do not automatically change the monthly "
        "expense figures entered in Financial Records."
    )

    with st.form("add_expense_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            expense_month = st.selectbox(
                "Financial month",
                MONTHS,
            )

            expense_category = st.selectbox(
                "Expense category",
                CATEGORIES,
            )

        with col2:
            expense_amount = st.number_input(
                "Expense amount (ETB)",
                min_value=0.0,
                step=100.0,
                format="%.2f",
            )

            expense_notes = st.text_input(
                "Description or notes",
                placeholder="Optional description",
            )

        add_expense = st.form_submit_button(
            "➕ Add expense",
            use_container_width=True,
        )

    if add_expense:
        try:
            if expense_amount <= 0:
                raise ValueError("Enter an amount greater than zero.")

            new_expense = pd.DataFrame([{
                "Year": selected_year,
                "Month": expense_month,
                "Category": expense_category,
                "Amount": expense_amount,
                "Notes": expense_notes,
            }])

            updated = pd.concat(
                [st.session_state.expense_details, new_expense],
                ignore_index=True,
            )

            save_expenses(updated)
            st.session_state.expense_details = updated

            st.success("Expense detail added successfully.")
            st.rerun()

        except Exception as error:
            st.error(f"Could not add expense: {error}")

    st.divider()

    st.markdown("### 📋 Saved expense details")

    year_expenses = st.session_state.expense_details[
        st.session_state.expense_details["Year"] == selected_year
    ].copy()

    if year_expenses.empty:
        st.info("No expense-category details have been entered for this year.")

    else:
        st.dataframe(
            year_expenses,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("### 📊 Expense breakdown by category")

        category_totals = (
            year_expenses.groupby("Category", as_index=False)["Amount"]
            .sum()
            .sort_values("Amount", ascending=False)
        )

        category_chart = (
            alt.Chart(category_totals)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                x=alt.X(
                    "Amount:Q",
                    title="Amount (ETB)",
                    axis=alt.Axis(format=",.0f"),
                ),
                y=alt.Y(
                    "Category:N",
                    sort="-x",
                    title="Expense category",
                ),
                color=alt.value("#168565"),
                tooltip=[
                    "Category",
                    alt.Tooltip("Amount:Q", format=",.2f"),
                ],
            )
            .properties(height=330)
            .interactive()
        )

        st.altair_chart(category_chart, use_container_width=True)

        largest = category_totals.iloc[0]

        st.info(
            f"Largest entered category: **{largest['Category']}** "
            f"at {format_etb(largest['Amount'])}."
        )

    st.divider()

    st.markdown("### 🔎 Monthly expense reconciliation")

    if year_expenses.empty:
        st.info(
            "Add expense-category details to compare them with monthly "
            "expense totals."
        )

    else:
        category_monthly = (
            year_expenses.groupby("Month", as_index=False)["Amount"]
            .sum()
            .rename(columns={"Amount": "Categorized Expenses"})
        )

        reconciliation = annual_report.merge(
            category_monthly,
            on="Month",
            how="left",
        )

        reconciliation["Difference"] = (
            reconciliation["Expenses"]
            - reconciliation["Categorized Expenses"]
        )

        def reconciliation_status(row):
            if pd.isna(row["Expenses"]):
                return "Missing monthly total"
            if pd.isna(row["Categorized Expenses"]):
                return "No categories entered"
            if abs(row["Difference"]) < 0.01:
                return "Reconciled"
            if row["Difference"] > 0:
                return "Categories incomplete"
            return "Categories exceed total"

        reconciliation["Reconciliation status"] = reconciliation.apply(
            reconciliation_status,
            axis=1,
        )

        st.dataframe(
            reconciliation[[
                "Month",
                "Expenses",
                "Categorized Expenses",
                "Difference",
                "Reconciliation status",
            ]],
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Reconciliation compares monthly expense totals with the "
            "individual expense details entered. Differences may indicate "
            "missing categories or incorrect entries."
        )

    st.divider()

    if not year_expenses.empty:
        st.download_button(
            "📥 Download expense details (CSV)",
            data=year_expenses.to_csv(index=False).encode("utf-8"),
            file_name=f"afribiz_expenses_{selected_year}.csv",
            mime="text/csv",
            use_container_width=True,
        )


# ============================================================
# TAB 4 — BUSINESS ASSISTANT
# ============================================================

with tab_assistant:

    st.subheader("🤖 Ask AfriBiz AI")

    st.write(
        "Ask questions about sales, expenses, profitability, monthly "
        "performance, expense categories and statistical trend estimates."
    )

    st.info(
        "This demonstration assistant uses programmed rules and "
        "calculations. It does not yet use a trained or connected "
        "generative AI model."
    )

    st.markdown("### Try asking")

    example_questions = [
        "What are my total sales?",
        "What are my total expenses?",
        "How much profit did I make?",
        "What is my profit margin?",
        "Which month had the highest sales?",
        "Which expense category is largest?",
        "Why did my profit change?",
        "What is my next-month trend estimate?",
    ]

    selected_question = st.selectbox(
        "Example business questions",
        ["Choose an example..."] + example_questions,
        key="assistant_example",
    )

    question = st.text_input(
        "Your business question",
        value=(
            selected_question
            if selected_question != "Choose an example..."
            else ""
        ),
        placeholder="For example: Which expense category is largest?",
        key="business_assistant_question",
    )

    if st.button(
        "✨ Ask AfriBiz AI",
        type="primary",
        use_container_width=True,
    ):

        if not question.strip():
            st.warning("Please enter a business question.")

        else:
            response = answer_business_question(
                question,
                annual_report,
                totals,
                year_expenses,
                selected_year,
            )

            st.markdown("### 💬 AfriBiz AI response")
            st.markdown(response)

            if totals["months_missing"] > 0:
                st.caption(
                    f"Data limitation: {totals['months_recorded']} of 12 "
                    "months have been recorded. Responses use available "
                    "records only."
                )


# ============================================================
# TAB 5 — ABOUT AFRIBIZ AI
# ============================================================

with tab_about:

    st.subheader("ℹ️ About AfriBiz AI")

    st.write(
        "AfriBiz AI is an early-stage initiative developing an "
        "affordable, subscription-based business assistant for "
        "micro, small and medium-sized enterprises (MSMEs). "
        "Beginning in Ethiopia, it aims to make practical business "
        "intelligence and AI-powered guidance accessible to "
        "enterprises across different industries, with the potential "
        "to expand into other African markets."
    )

    st.markdown("### 🎯 The business challenge")

    st.write(
        "Many MSMEs cannot afford to hire dedicated financial analysts, "
        "business consultants or other professional advisers. As a result, "
        "business owners may have limited access to useful analysis and "
        "decision-support tools."
    )

    st.markdown("### 💡 Our proposed solution")

    st.write(
        "AfriBiz AI aims to provide an accessible, subscription-based "
        "business assistant that helps enterprise owners understand "
        "financial performance, organize business information, identify "
        "trends and make better-informed decisions."
    )

    st.markdown("### 🌍 Target market")

    st.write(
        "Micro, small and medium-sized enterprises across different "
        "industries and business sectors. The proposed service is not "
        "limited to a particular type of company or industry."
    )

    st.markdown("### 🛠️ Current demonstration capabilities")

    st.markdown("""
    - Monthly sales and expense recording
    - Annual January–December reporting
    - Revenue, expense, profit and margin calculations
    - Interactive financial trend visualization
    - Monthly performance comparison
    - Expense-category tracking and reconciliation
    - Rule-based business question assistant
    - CSV report export
    """)

    st.markdown("### 💻 Current technical architecture")

    st.markdown("""
    | Technology | Current use |
    |---|---|
    | Python | Application logic |
    | Streamlit | Web application interface |
    | Pandas | Financial data processing |
    | Altair | Interactive visualizations |
    | CSV | Local demonstration storage |
    """)

    st.markdown("### ⚠️ Current product status")

    st.markdown("""
    - Early-stage demonstration prototype
    - Illustrative demonstration data
    - Local CSV-based storage
    - Programmed rules and calculations
    - No trained machine-learning model yet
    - No connected generative AI service yet
    - No commercial deployment or validated customer outcomes represented
    """)

    st.markdown("### 🚀 Future development priorities")

    st.markdown("""
    1. Integrate suitable AI capabilities and business guidance.
    2. Validate usefulness with 5–10 Ethiopian MSMEs across different sectors.
    3. Improve usability, affordability and accessibility.
    4. Develop secure user accounts and persistent data storage.
    5. Explore a sustainable subscription-based business model.
    6. Establish measurable pilot and impact evaluation methods.
    7. Explore partnerships for technical mentorship and pilot implementation.
    """)

    st.markdown("### 📁 Local demonstration data")

    st.write(f"Annual business records: `{RECORDS_FILE.name}`")
    st.write(f"Expense details: `{EXPENSES_FILE.name}`")

    st.caption(
        "The original prototype files business_records.csv and "
        "expense_details.csv are not modified by this version. "
        "A .bak backup is created when an existing annual data file is saved."
    )

    st.warning(
        "This prototype is not a production financial system. "
        "Do not use it for confidential records or critical financial decisions."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="afribiz-footer">
    <strong>AfriBiz AI</strong>
    <br>
    Affordable business intelligence for African MSMEs
    <br>
    Early-stage demonstration prototype | 2026
    <br>
    Built with Python, Streamlit, Pandas and Altair
</div>
""", unsafe_allow_html=True)