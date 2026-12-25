# AfriBiz AI

### Affordable Business Intelligence for African Micro, Small and Medium-Sized Enterprises

**Business Performance • Financial Insights • Better Decisions**

AfriBiz AI is an early-stage initiative developing an affordable, subscription-based business intelligence assistant for micro, small and medium-sized enterprises (MSMEs), beginning in Ethiopia, with the ambition to expand across Africa.

The project aims to make business intelligence and financial insights more accessible to small businesses that cannot afford dedicated financial analysts or business consultants.

## 1. The Problem

Many African MSMEs face challenges in understanding their financial performance, organizing business records, identifying trends, controlling expenses, and making informed business decisions.

Access to professional business intelligence and financial advisory services is often limited by cost and availability.

## 2. The Proposed Solution

AfriBiz AI aims to provide an affordable digital business assistant that helps MSMEs:

- Understand sales, expenses, profit and profitability.
- Monitor monthly and annual business performance.
- Compare financial performance across periods.
- Track and analyze expense categories.
- Identify financial trends and business insights.
- Support more informed business decisions.

## 3. Current Prototype Features

The current demonstration prototype includes:

- **Financial Overview:** Annual sales, expenses, profit and profit margin.
- **Financial Records:** Monthly financial data recording and reporting.
- **Expense Management:** Expense tracking and category-based summaries.
- **Monthly Comparisons:** Comparison of financial performance between selected months.
- **Performance Highlights:** Identification of high- and low-performing periods.
- **Business Action Centre:** Automated observations based on recorded financial figures.
- **Trend Estimation:** Experimental statistical estimates using basic linear trends.
- **Ask AfriBiz AI:** A rule-based assistant for questions about business financial performance.
- **Annual Report Export:** Export of financial reports.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive web interface |
| Pandas | Financial data processing |
| Altair | Data visualization |
| CSV | Local demonstration data storage |

## 5. Current Development Status

AfriBiz AI is an early-stage demonstration prototype.

The current version uses:
- Illustrative financial data.
- Local CSV-based storage.
- Programmed business rules and calculations.
- Basic statistical trend estimation.

**Important limitations:**

- The current assistant does not use a trained machine learning model.
- It is not connected to a generative AI service.
- Statistical estimates are experimental and are not trained AI predictions.
- The prototype has not yet undergone commercial deployment or validated customer testing.
- It is not a production financial management system.

## 6. Project Roadmap

Future development priorities include:

1. Integrating appropriate AI capabilities.
2. Testing and validating the solution with Ethiopian MSMEs across different business sectors.
3. Improving usability, accessibility and affordability.
4. Developing secure user accounts and persistent data storage.
5. Exploring a sustainable subscription-based business model.
6. Evaluating measurable business outcomes through pilot testing.
7. Building technical mentorship and pilot partnerships.

## 7. Installation and Local Setup

### Requirements

- Python 3.10 or later.
- pip package manager.

### Clone the repository

```bash
git clone https://github.com/azmeraa/AfriBiz-AI.git
cd AfriBiz-AI
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the environment

Windows:

```powershell
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

## 8. Demonstration Data

The repository includes illustrative CSV datasets:

- `business_records.csv`
- `business_records_annual.csv`
- `expense_details.csv`
- `expense_details_annual.csv`

These datasets support demonstration and testing. They should not be interpreted as actual customer financial records or verified commercial results.

## 9. Project Vision

AfriBiz AI aims to make practical business intelligence more accessible to African MSMEs, starting in Ethiopia.

The long-term vision is to help small businesses better understand their performance, make informed decisions and strengthen their business operations through affordable digital tools.

## 10. Project Information

**Project:** AfriBiz AI  
**Category:** Business Intelligence / AI for MSMEs  
**Initial Market:** Ethiopia  
**Long-term Market:** Africa  
**Status:** Early-stage demonstration prototype  
**Year:** 2026

### Repository

[GitHub – AfriBiz AI](https://github.com/azmeraa/AfriBiz-AI)

### Live Demonstration

[Open AfriBiz AI](https://afribiz-ai.streamlit.app/)

---

*AfriBiz AI — Affordable business intelligence for African MSMEs.*

*Built with Python, Streamlit, Pandas and Altair.*