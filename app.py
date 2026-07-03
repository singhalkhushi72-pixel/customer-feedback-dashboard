import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from textblob import TextBlob
import re
from collections import Counter
import warnings
warnings.filterwarnings("ignore")

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Customer Feedback Dashboard",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark theme overrides */
    .stApp {
        background-color: #0f1117;
    }

    .main-header {
        background: linear-gradient(135deg, #1a1f2e 0%, #16213e 50%, #0d1b2a 100%);
        border: 1px solid #2d3748;
        border-radius: 16px;
        padding: 32px 40px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
        border-radius: 50%;
    }
    .main-header h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.2rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #94a3b8;
        margin: 8px 0 0 0;
        font-size: 1rem;
        font-weight: 400;
    }
    .accent-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        background: #6366f1;
        border-radius: 50%;
        margin-right: 10px;
        box-shadow: 0 0 12px rgba(99,102,241,0.6);
    }

    .metric-card {
        background: #1a1f2e;
        border: 1px solid #2d3748;
        border-radius: 12px;
        padding: 20px 24px;
        text-align: center;
        transition: border-color 0.2s;
    }
    .metric-card:hover { border-color: #6366f1; }
    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.4rem;
        font-weight: 700;
        color: #e2e8f0;
        line-height: 1;
    }
    .metric-label {
        font-size: 0.8rem;
        font-weight: 500;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 6px;
    }
    .metric-sub {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 4px;
    }

    .sentiment-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .badge-positive { background: rgba(34,197,94,0.15); color: #22c55e; border: 1px solid rgba(34,197,94,0.3); }
    .badge-negative { background: rgba(239,68,68,0.15); color: #ef4444; border: 1px solid rgba(239,68,68,0.3); }
    .badge-neutral  { background: rgba(148,163,184,0.15); color: #94a3b8; border: 1px solid rgba(148,163,184,0.3); }

    .section-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.1rem;
        font-weight: 600;
        color: #e2e8f0;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .feedback-card {
        background: #1a1f2e;
        border: 1px solid #2d3748;
        border-left: 3px solid #6366f1;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .feedback-card.negative { border-left-color: #ef4444; }
    .feedback-card.neutral  { border-left-color: #64748b; }

    .stSidebar { background-color: #141824 !important; }
    .stSidebar [data-testid="stSidebarContent"] { background-color: #141824; }

    div[data-testid="metric-container"] {
        background: #1a1f2e;
        border: 1px solid #2d3748;
        border-radius: 12px;
        padding: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ─── Helpers ─────────────────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#94a3b8", family="Inter"),
    margin=dict(l=20, r=20, t=40, b=20),
)

def analyze_sentiment(text):
    analysis = TextBlob(str(text))
    polarity = analysis.sentiment.polarity
    subjectivity = analysis.sentiment.subjectivity
    if polarity > 0.1:
        label = "Positive"
    elif polarity < -0.1:
        label = "Negative"
    else:
        label = "Neutral"
    return polarity, subjectivity, label

def get_keywords(texts, n=20):
    stop = {"the","a","an","and","or","but","in","on","at","to","for","of","with",
            "this","that","it","is","was","are","were","be","been","have","has",
            "had","do","does","did","will","would","could","should","may","might",
            "i","my","me","we","our","you","your","they","their","very","so","just",
            "not","no","more","its","also","really","quite","much","been","after",
            "than","can","all","any","some","there","what","which","who","how","if"}
    words = []
    for text in texts:
        cleaned = re.sub(r'[^a-zA-Z\s]', '', str(text).lower())
        words += [w for w in cleaned.split() if w not in stop and len(w) > 3]
    return Counter(words).most_common(n)

@st.cache_data
def load_data(path="data/feedback.csv"):
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"])
    results = df["feedback"].apply(lambda t: analyze_sentiment(t))
    df["polarity"]     = [r[0] for r in results]
    df["subjectivity"] = [r[1] for r in results]
    df["sentiment"]    = [r[2] for r in results]
    df["month"]        = df["date"].dt.to_period("M").astype(str)
    return df

# ─── Load & Sidebar ──────────────────────────────────────────────────────────
df_full = load_data()

st.sidebar.markdown("## 🔍 Filters")
categories = ["All"] + sorted(df_full["category"].unique().tolist())
sel_cat = st.sidebar.selectbox("Category", categories)

sentiments = ["All", "Positive", "Neutral", "Negative"]
sel_sent = st.sidebar.selectbox("Sentiment", sentiments)

min_r, max_r = st.sidebar.slider("Rating Range", 1, 5, (1, 5))

date_min = df_full["date"].min().date()
date_max = df_full["date"].max().date()
date_range = st.sidebar.date_input("Date Range", [date_min, date_max])

st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Load Your Data")
uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"])
if uploaded:
    df_full = pd.read_csv(uploaded)
    df_full["date"] = pd.to_datetime(df_full["date"])
    results = df_full["feedback"].apply(lambda t: analyze_sentiment(t))
    df_full["polarity"]     = [r[0] for r in results]
    df_full["subjectivity"] = [r[1] for r in results]
    df_full["sentiment"]    = [r[2] for r in results]
    df_full["month"]        = df_full["date"].dt.to_period("M").astype(str)
    st.sidebar.success("✅ Custom data loaded!")

# ─── Apply Filters ────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_cat != "All":
    df = df[df["category"] == sel_cat]
if sel_sent != "All":
    df = df[df["sentiment"] == sel_sent]
df = df[(df["rating"] >= min_r) & (df["rating"] <= max_r)]
if len(date_range) == 2:
    df = df[(df["date"].dt.date >= date_range[0]) & (df["date"].dt.date <= date_range[1])]

# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1><span class="accent-dot"></span>Customer Feedback Dashboard</h1>
    <p>Sentiment analysis · Rating trends · Keyword insights — powered by TextBlob & Plotly</p>
</div>
""", unsafe_allow_html=True)

if df.empty:
    st.warning("No data matches the selected filters. Adjust the sidebar options.")
    st.stop()

# ─── KPI Row ─────────────────────────────────────────────────────────────────
pos_pct = (df["sentiment"] == "Positive").mean() * 100
neg_pct = (df["sentiment"] == "Negative").mean() * 100
avg_pol = df["polarity"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("📝 Total Reviews",  len(df))
k2.metric("⭐ Avg Rating",     f"{df['rating'].mean():.2f}")
k3.metric("😊 Positive",       f"{pos_pct:.1f}%")
k4.metric("😡 Negative",       f"{neg_pct:.1f}%")
k5.metric("🔬 Avg Polarity",   f"{avg_pol:.3f}")

st.markdown("---")

# ─── Row 1: Sentiment Donut + Rating Bar ────────────────────────────────────
c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="section-title">💡 Sentiment Distribution</div>', unsafe_allow_html=True)
    sent_counts = df["sentiment"].value_counts().reset_index()
    sent_counts.columns = ["Sentiment", "Count"]
    colors = {"Positive": "#22c55e", "Neutral": "#94a3b8", "Negative": "#ef4444"}
    fig_donut = px.pie(
        sent_counts, names="Sentiment", values="Count",
        color="Sentiment", color_discrete_map=colors,
        hole=0.55
    )
    fig_donut.update_traces(textfont_size=13, textfont_color="white",
                            marker=dict(line=dict(color="#0f1117", width=2)))
    fig_donut.update_layout(**PLOTLY_LAYOUT, height=320,
                            legend=dict(orientation="h", y=-0.1, x=0.5, xanchor="center"))
    st.plotly_chart(fig_donut, use_container_width=True)

with c2:
    st.markdown('<div class="section-title">⭐ Rating Distribution</div>', unsafe_allow_html=True)
    rating_counts = df["rating"].value_counts().sort_index().reset_index()
    rating_counts.columns = ["Rating", "Count"]
    fig_bar = px.bar(
        rating_counts, x="Rating", y="Count",
        color="Rating", color_continuous_scale=["#ef4444","#f97316","#eab308","#84cc16","#22c55e"],
        text="Count"
    )
    fig_bar.update_traces(textposition="outside", textfont_color="#e2e8f0",
                          marker_line_width=0)
    fig_bar.update_layout(**PLOTLY_LAYOUT, height=320,
                          coloraxis_showscale=False,
                          xaxis=dict(tickvals=[1,2,3,4,5], gridcolor="#2d3748"),
                          yaxis=dict(gridcolor="#2d3748"))
    st.plotly_chart(fig_bar, use_container_width=True)

# ─── Row 2: Monthly Trend ────────────────────────────────────────────────────
st.markdown('<div class="section-title">📈 Monthly Sentiment Trend</div>', unsafe_allow_html=True)
monthly = df.groupby(["month","sentiment"]).size().reset_index(name="count")
fig_line = px.line(
    monthly, x="month", y="count", color="sentiment",
    color_discrete_map={"Positive":"#22c55e","Neutral":"#94a3b8","Negative":"#ef4444"},
    markers=True
)
fig_line.update_traces(line_width=2.5)
fig_line.update_layout(**PLOTLY_LAYOUT, height=300,
                       xaxis=dict(gridcolor="#2d3748"),
                       yaxis=dict(gridcolor="#2d3748"),
                       legend=dict(orientation="h", y=1.1, x=0))
st.plotly_chart(fig_line, use_container_width=True)

# ─── Row 3: Category Heatmap + Scatter ───────────────────────────────────────
c3, c4 = st.columns(2)

with c3:
    st.markdown('<div class="section-title">🗂️ Avg Rating by Category & Sentiment</div>', unsafe_allow_html=True)
    heat_df = df.groupby(["category","sentiment"])["rating"].mean().reset_index()
    pivot = heat_df.pivot(index="category", columns="sentiment", values="rating").fillna(0)
    fig_heat = px.imshow(
        pivot, text_auto=".1f",
        color_continuous_scale=["#1e0a0a","#ef4444","#eab308","#22c55e"],
        aspect="auto"
    )
    fig_heat.update_layout(**PLOTLY_LAYOUT, height=300,
                           coloraxis_colorbar=dict(tickfont=dict(color="#94a3b8")))
    st.plotly_chart(fig_heat, use_container_width=True)

with c4:
    st.markdown('<div class="section-title">🔬 Polarity vs Subjectivity</div>', unsafe_allow_html=True)
    fig_scatter = px.scatter(
        df, x="polarity", y="subjectivity",
        color="sentiment", size="rating",
        color_discrete_map={"Positive":"#22c55e","Neutral":"#94a3b8","Negative":"#ef4444"},
        hover_data=["customer_name","product","feedback"],
        opacity=0.75
    )
    fig_scatter.update_layout(**PLOTLY_LAYOUT, height=300,
                              xaxis=dict(gridcolor="#2d3748", title="Polarity"),
                              yaxis=dict(gridcolor="#2d3748", title="Subjectivity"))
    st.plotly_chart(fig_scatter, use_container_width=True)

# ─── Row 4: Category Avg Rating + Keyword Bar ────────────────────────────────
c5, c6 = st.columns(2)

with c5:
    st.markdown('<div class="section-title">📊 Category Performance</div>', unsafe_allow_html=True)
    cat_perf = df.groupby("category").agg(
        avg_rating=("rating","mean"),
        count=("id","count"),
        avg_polarity=("polarity","mean")
    ).reset_index().sort_values("avg_rating", ascending=True)
    fig_cat = px.bar(
        cat_perf, x="avg_rating", y="category", orientation="h",
        color="avg_polarity", color_continuous_scale=["#ef4444","#eab308","#22c55e"],
        text=cat_perf["avg_rating"].apply(lambda x: f"{x:.2f}"),
        hover_data=["count"]
    )
    fig_cat.update_traces(textposition="outside", textfont_color="#e2e8f0")
    fig_cat.update_layout(**PLOTLY_LAYOUT, height=300,
                          xaxis=dict(range=[0,5.5], gridcolor="#2d3748"),
                          yaxis=dict(gridcolor="#2d3748"),
                          coloraxis_colorbar=dict(title="Polarity", tickfont=dict(color="#94a3b8")))
    st.plotly_chart(fig_cat, use_container_width=True)

with c6:
    st.markdown('<div class="section-title">🔑 Top Keywords</div>', unsafe_allow_html=True)
    kw = get_keywords(df["feedback"].tolist(), n=15)
    if kw:
        kw_df = pd.DataFrame(kw, columns=["word","count"]).sort_values("count")
        fig_kw = px.bar(
            kw_df, x="count", y="word", orientation="h",
            color="count", color_continuous_scale=["#312e81","#6366f1","#a5b4fc"]
        )
        fig_kw.update_layout(**PLOTLY_LAYOUT, height=300,
                             xaxis=dict(gridcolor="#2d3748"),
                             yaxis=dict(gridcolor="#2d3748"),
                             coloraxis_showscale=False)
        st.plotly_chart(fig_kw, use_container_width=True)

# ─── Row 5: Polarity Over Time ────────────────────────────────────────────────
st.markdown('<div class="section-title">📉 Avg Sentiment Polarity Over Time</div>', unsafe_allow_html=True)
pol_time = df.groupby("month")["polarity"].mean().reset_index()
fig_pol = go.Figure()
fig_pol.add_trace(go.Scatter(
    x=pol_time["month"], y=pol_time["polarity"],
    fill="tozeroy",
    line=dict(color="#6366f1", width=2.5),
    fillcolor="rgba(99,102,241,0.12)",
    mode="lines+markers",
    marker=dict(color="#6366f1", size=7)
))
fig_pol.add_hline(y=0, line_dash="dash", line_color="#ef4444", opacity=0.4)
fig_pol.update_layout(**PLOTLY_LAYOUT, height=260,
                      xaxis=dict(gridcolor="#2d3748"),
                      yaxis=dict(gridcolor="#2d3748", title="Polarity"))
st.plotly_chart(fig_pol, use_container_width=True)

# ─── Row 6: Individual Feedback Cards ────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="section-title">💬 Individual Feedback Reviews</div>', unsafe_allow_html=True)

col_search, col_sort = st.columns([3,1])
with col_search:
    search = st.text_input("🔍 Search feedback…", placeholder="Type a keyword")
with col_sort:
    sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Rating ↑", "Rating ↓", "Polarity ↑", "Polarity ↓"])

display_df = df.copy()
if search:
    display_df = display_df[display_df["feedback"].str.contains(search, case=False, na=False)]

sort_map = {
    "Date (Newest)": ("date", False),
    "Date (Oldest)": ("date", True),
    "Rating ↑":      ("rating", True),
    "Rating ↓":      ("rating", False),
    "Polarity ↑":    ("polarity", True),
    "Polarity ↓":    ("polarity", False),
}
scol, sasc = sort_map[sort_by]
display_df = display_df.sort_values(scol, ascending=sasc)

for _, row in display_df.head(15).iterrows():
    sent_class = row["sentiment"].lower()
    badge_class = f"badge-{sent_class}"
    stars = "⭐" * int(row["rating"]) + "☆" * (5 - int(row["rating"]))
    st.markdown(f"""
    <div class="feedback-card {sent_class}">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <div>
                <strong style="color:#e2e8f0;">{row['customer_name']}</strong>
                <span style="color:#64748b; font-size:0.8rem; margin-left:8px;">· {row['product']} · {row['date'].strftime('%b %d, %Y')}</span>
            </div>
            <div style="display:flex; align-items:center; gap:8px;">
                <span style="color:#eab308; font-size:0.9rem;">{stars}</span>
                <span class="sentiment-badge {badge_class}">{row['sentiment']}</span>
            </div>
        </div>
        <p style="color:#94a3b8; margin:0; font-size:0.92rem; line-height:1.5;">"{row['feedback']}"</p>
        <div style="margin-top:8px; font-size:0.75rem; color:#475569;">
            Polarity: <strong style="color:#6366f1;">{row['polarity']:.3f}</strong> &nbsp;|&nbsp;
            Subjectivity: <strong style="color:#6366f1;">{row['subjectivity']:.3f}</strong> &nbsp;|&nbsp;
            Category: <strong style="color:#6366f1;">{row['category']}</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#475569; font-size:0.8rem; padding: 12px 0;">
    Built with <strong style="color:#6366f1;">Streamlit</strong> ·
    <strong style="color:#6366f1;">Plotly</strong> ·
    <strong style="color:#6366f1;">TextBlob</strong>
</div>
""", unsafe_allow_html=True)
