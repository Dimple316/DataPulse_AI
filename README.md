# 📊 DataPulse AI
### Automated Data Analysis & Predictive Intelligence Platform

DataPulse AI is an intelligent, web-based data analytics platform designed to simplify the process of exploring datasets, identifying data quality issues, generating insights, visualizing patterns, and building machine learning models.

It transforms raw datasets into meaningful information through an integrated analytics workflow.

---

## 🚀 Key Features

### 1. Dataset Management
- Upload CSV and Excel datasets.
- View dataset previews.
- Automatically identify column data types.
- Generate dataset profiles and statistical summaries.

### 2. Data Quality Analysis
- Detect missing values.
- Identify duplicate records.
- Analyze column-level data quality.
- Generate data quality summaries.

### 3. Visual Analytics
- Interactive data visualizations using Plotly.
- Numerical data distributions.
- Categorical data analysis.
- Correlation heatmaps.

### 4. AI-Powered Insights
- Automated dataset summaries.
- Statistical observations.
- Identification of important patterns.
- Highlighting potential data issues.

### 5. Machine Learning
- Train models using uploaded datasets.
- Support for Classification and Regression.
- Automated preprocessing.
- Missing-value handling.
- Categorical encoding.
- Model performance evaluation.
- Actual vs. predicted value comparison.

### 6. Automated Reports
- Generate analytical reports.
- Download reports in supported formats.
- Access summarized dataset statistics.

### 7. User Authentication & History
- User registration and login.
- Secure password hashing.
- User-specific dataset history.
- Revisit previously uploaded datasets.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualization | Plotly |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Development Environment | Visual Studio Code |

---

## 📁 Project Structure

```text
DataPulse_AI/
│
├── backend/
│   ├── app.py
│   ├── config.py
│   │
│   └── services/
│       ├── auth_service.py
│       ├── dataset_service.py
│       ├── visualization_service.py
│       ├── insights_service.py
│       ├── ml_service.py
│       └── report_service.py
│
├── frontend/
│   ├── static/
│   │   ├── style.css
│   │   └── js/
│   │       └── app.js
│   │
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── dataset.html
│       ├── quality.html
│       ├── visual_analytics.html
│       ├── ai_insights.html
│       ├── machine_learning.html
│       ├── reports.html
│       ├── history.html
│       ├── login.html
│       └── register.html
│
├── models/
├── uploads/
├── reports/
├── database/
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or later
- Visual Studio Code
- pip package manager

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```

### Step 2: Navigate to the Project

```bash
cd DataPulse_AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
cd backend
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

---

## 🔄 Application Workflow

1. Register or log in.
2. Upload a CSV or Excel dataset.
3. Explore dataset structure and statistics.
4. Analyze missing values and duplicate records.
5. Generate interactive visualizations.
6. Explore automated analytical insights.
7. Select a target column and train a machine learning model.
8. Evaluate model performance.
9. Generate and download analytical reports.
10. Access previous analyses through Analysis History.

---

## 🎯 Project Objectives

- Simplify exploratory data analysis.
- Reduce manual effort in understanding datasets.
- Improve data quality awareness.
- Make machine learning more accessible.
- Convert raw data into actionable analytical insights.

---

## 🔮 Future Enhancements

- Google Colab model development and integration.
- Advanced machine learning algorithms.
- Automated feature selection.
- Model comparison and optimization.
- Advanced predictive analytics.
- Cloud deployment.
- Enhanced data visualization capabilities.

---

## 👩‍💻 Developer

**Developed as an individual AI & Data Analytics project.**

### Project Name
DataPulse AI

### Domain
Artificial Intelligence | Machine Learning | Data Analytics

---

## 📌 Project Status

**Core Application Functional – Documentation and Final Enhancements in Progress.**