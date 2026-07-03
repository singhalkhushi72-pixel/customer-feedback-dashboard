# 💬 Customer Feedback Dashboard

Sentiment analysis dashboard built with **Streamlit**, **TextBlob**, and **Plotly**.

---

## 📁 Project Structure

```
customer_feedback_dashboard/
├── app.py                  ← Main Streamlit application
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
└── data/
    └── feedback.csv        ← Sample dataset (40 reviews)
```

---

## ⚙️ Setup & Run in VS Code

### Step 1 — Open the project
Open VS Code → `File > Open Folder` → select `customer_feedback_dashboard/`

### Step 2 — Create a virtual environment (recommended)

Open the **VS Code Terminal** (`Ctrl + ~`) and run:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Download TextBlob corpora (one-time setup)

```bash
python -m textblob.download_corpora
```

### Step 5 — Run the app

```bash
streamlit run app.py
```

The browser will open automatically at:
```
http://localhost:8501
```

---

## 🚀 Features

| Feature | Description |
|---|---|
| **Sentiment Analysis** | TextBlob polarity & subjectivity per review |
| **Interactive Filters** | Filter by category, sentiment, rating, date |
| **Sentiment Donut** | Visual breakdown of positive/neutral/negative |
| **Rating Distribution** | Color-coded bar chart per star level |
| **Monthly Trend** | Line chart of sentiment counts over time |
| **Category Heatmap** | Avg rating by category × sentiment |
| **Polarity Scatter** | Polarity vs subjectivity with hover details |
| **Keyword Bar** | Top 15 words from filtered reviews |
| **Polarity Timeline** | Area chart of avg polarity per month |
| **Feedback Cards** | Searchable, sortable individual review cards |
| **Upload Your CSV** | Drop any CSV with the same columns to analyze |

---

## 📊 CSV Format (for custom data)

Your CSV must include these columns:

```
id, date, customer_name, product, rating, feedback, category
```

- `date` — any parseable date format (e.g. `2024-03-15`)
- `rating` — integer 1–5
- `feedback` — free text (analyzed by TextBlob)
- `category` — group label (e.g. Shipping, Support, Product)

---

## 🛠️ Tech Stack

- **[Streamlit](https://streamlit.io/)** — web app framework
- **[TextBlob](https://textblob.readthedocs.io/)** — NLP sentiment analysis
- **[Plotly](https://plotly.com/python/)** — interactive charts
- **[Pandas](https://pandas.pydata.org/)** — data manipulation
