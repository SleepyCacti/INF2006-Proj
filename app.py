# ============================================================
#  Foot-Care Market Cockpit | FINAL FIXED VERSION (Top 10 Products Sold)
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import re, string
from collections import Counter
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# PAGE SETUP
# ------------------------------------------------------------
st.set_page_config(page_title="Foot-Care Market Cockpit", page_icon="🦶", layout="wide")

st.markdown("""
<style>
body, [data-testid="stAppViewContainer"] {
  background-color: #0b0f19;
  color: #e6e6e6;
  font-family: "Segoe UI", sans-serif;
}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg,#0d1226 0%,#08101d 100%);
}
h1,h2,h3,h4,h5 {
  color: #eaf2ff !important;
  font-weight:700;
}
div.stMetric {
  background: rgba(15,25,45,0.6);
  border: 1px solid #1f49ff55;
  border-radius: 12px;
  padding: 15px;
  text-align:center;
  box-shadow:0 0 12px #1f49ff40;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------
DEFAULT_PATH = "consolidated_market_datasets_final_v3.csv"

st.sidebar.title("🦶 Foot-Care Market Cockpit")
file = st.sidebar.file_uploader("Upload CSV (or use default)", type=["csv"])

if file is not None:
    df = pd.read_csv(file)
else:
    st.sidebar.info("No file uploaded — using default dataset.")
    df = pd.read_csv(DEFAULT_PATH)

df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# ------------------------------------------------------------
# COLUMN DETECTION
# ------------------------------------------------------------
title_col = "product_name" if "product_name" in df.columns else next((c for c in df.columns if "product" in c), None)
desc_col = next((c for c in df.columns if "desc" in c), None)
cat_col = next((c for c in df.columns if "category" in c), None)
price_col = next((c for c in df.columns if "price" in c), None)
sold_col = next((c for c in df.columns if "sold" in c), None)
rating_col = next((c for c in df.columns if "rating" in c), None)
platform_col = next((c for c in df.columns if "platform" in c), None)

# ------------------------------------------------------------
# DATA CLEANING
# ------------------------------------------------------------
for c in [price_col, sold_col, rating_col]:
    if c and c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")

# Normalize ratings
if rating_col:
    df[rating_col] = df[rating_col].clip(lower=0.0, upper=5.0)
    if df[rating_col].mean() > 10:
        df[rating_col] = df[rating_col] / 100
    if df[rating_col].mean() > 10:
        df[rating_col] = df[rating_col] / 1000
    df[rating_col] = df[rating_col].clip(0, 5)

STOP = set("""
a an and are as at be for from in is it of on or the to with by ft foot feet heel heels soap pack set gift product shop store
""".split())

def tokenize(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+|https\S+", "", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = [t for t in text.split() if len(t) > 2 and t not in STOP]
    return tokens

def extract_keywords(df, text_cols, weight_col=None, top_n=100):
    counter = Counter()
    if weight_col not in df.columns or df[weight_col].isna().all():
        weights = pd.Series(1, index=df.index)
    else:
        weights = df[weight_col].fillna(1)
    for _, row in df.iterrows():
        combined = " ".join(str(row[c]) for c in text_cols if c in df.columns)
        tokens = tokenize(combined)
        w = float(weights.get(_, 1))
        for t in tokens:
            counter[t] += w
    kw = pd.DataFrame(counter.most_common(top_n), columns=["keyword", "score"])
    return kw

# ------------------------------------------------------------
# SIDEBAR FILTERS
# ------------------------------------------------------------
with st.sidebar.expander("🔍 Filters", expanded=True):
    platforms = sorted(df[platform_col].dropna().unique()) if platform_col else []
    selected_platforms = st.multiselect("Platform", platforms, default=platforms)
    categories = sorted(df[cat_col].dropna().unique()) if cat_col else []
    selected_cats = st.multiselect("Category", categories, default=categories)
    if rating_col:
        rmin, rmax = 0.0, 5.0
        rating_filter = st.slider("Rating Range", 0.0, 5.0, (rmin, rmax), step=0.1)
    else:
        rating_filter = (0.0, 5.0)

fdf = df.copy()
if platform_col and selected_platforms:
    fdf = fdf[fdf[platform_col].isin(selected_platforms)]
if cat_col and selected_cats:
    fdf = fdf[fdf[cat_col].isin(selected_cats)]
if rating_col:
    fdf = fdf[(fdf[rating_col] >= rating_filter[0]) & (fdf[rating_col] <= rating_filter[1])]

# ------------------------------------------------------------
# KPI METRICS
# ------------------------------------------------------------
st.title("🦶 Foot-Care Market Dashboard")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Products", len(fdf))
if sold_col: c2.metric("Units Sold", f"{int(fdf[sold_col].sum()):,}")
if price_col: c3.metric("Avg Price (SGD)", f"{fdf[price_col].mean():.2f}")
if rating_col: c4.metric("Avg Rating", f"{fdf[rating_col].mean():.2f}")

st.markdown("---")

# ------------------------------------------------------------
# KEYWORD ANALYSIS
# ------------------------------------------------------------
st.subheader("💬 Keyword Analysis from Product Titles & Descriptions")
kw = extract_keywords(fdf, [title_col, cat_col, desc_col], sold_col, top_n=100)

tab1, tab2, tab3 = st.tabs(["🌈 Word Cloud", "📊 Bar Chart", "🫧 Bubble Chart"])

if kw.empty:
    st.warning("⚠️ No valid keywords found to generate Word Cloud.")
else:
    with tab1:
        freq_dict = dict(zip(kw["keyword"], kw["score"]))
        wc = WordCloud(width=1200, height=600, background_color="black",
                       colormap="winter", prefer_horizontal=1.0).generate_from_frequencies(freq_dict)
        fig, ax = plt.subplots(figsize=(12,6))
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig)

    with tab2:
        fig = px.bar(kw.head(25), x="score", y="keyword", orientation="h",
                     color="score", color_continuous_scale=["#1f49ff", "#00eaff"],
                     title="Top 25 Keywords by Frequency")
        fig.update_layout(yaxis={'categoryorder':'total ascending'},
                          plot_bgcolor="#0b0f19", paper_bgcolor="#0b0f19",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        fig = px.scatter(kw.head(50), x="score",
                         y=np.random.uniform(0,1,len(kw.head(50))),
                         size="score", color="score", hover_name="keyword",
                         color_continuous_scale=["#1f49ff","#00eaff"],
                         title="Keyword Bubble Visualization")
        fig.update_layout(yaxis={'visible':False},
                          plot_bgcolor="#0b0f19", paper_bgcolor="#0b0f19",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ------------------------------------------------------------
# PLATFORM SHARE + TOP 10 PRODUCTS SOLD
# ------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Platform Share")

    if file is not None:
        file.seek(0)
        original_df = pd.read_csv(file)
    else:
        original_df = pd.read_csv(DEFAULT_PATH)

    original_df.columns = [c.strip().lower() for c in original_df.columns]

    if "platform" not in original_df.columns:
        st.error("Platform column missing from source data.")
        st.stop()

    original_df["platform"] = original_df["platform"].astype(str).str.strip()

    plat = original_df["platform"].value_counts().reset_index()
    plat.columns = ["platform", "count"]

    fig = px.pie(
        plat,
        names="platform",
        values="count",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_traces(textinfo="percent+label", hoverinfo="label+percent+value")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🔥 Top 10 Products Sold (All Platforms)")

    df_top = original_df.copy()
    required_cols = ["product_name", "number_sold", "platform"]
    if not all(c in df_top.columns for c in required_cols):
        st.error("❌ Missing one of: product_name, number_sold, platform.")
        st.stop()

    df_top["platform"] = (
        df_top["platform"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({
            "amazon sg": "amazon",
            "amazon.com": "amazon",
            "shopee sg": "shopee",
            "lazada sg": "lazada",
            "lazada.com": "lazada",
            "ecommerce": "e-commerce stores",
            "e commerce": "e-commerce stores",
            "": np.nan
        })
    )

    df_top = df_top.dropna(subset=["platform", "product_name"])
    df_top["platform"] = df_top["platform"].str.title()

    df_top["number_sold"] = (
        pd.to_numeric(df_top["number_sold"], errors="coerce")
        .fillna(0)
        .astype(int)
    )
    df_top = df_top[df_top["number_sold"] > 0]

    # --- Clean and shorten product names ---
    def clean_name(name):
        name = str(name)
        name = re.sub(r"https?://(www\.)?", "", name)
        name = re.sub(r"[/\-_.]", " ", name)
        name = re.sub(r"\s+", " ", name).strip().title()
        # Shorten long product names to 4 key words max
        words = name.split()
        if len(words) > 5:
            name = " ".join(words[:4]) + " ..."
        return name

    df_top["clean_product_name"] = df_top["product_name"].apply(clean_name)

    top10 = (
        df_top.groupby(["platform", "clean_product_name"], as_index=False)["number_sold"]
        .sum()
        .sort_values(by="number_sold", ascending=False)
        .head(10)
    )

    fig = px.bar(
        top10,
        x="number_sold",
        y="clean_product_name",
        color="platform",
        orientation="h",
        title="Top 10 Products by Units Sold (All Platforms Corrected)",
        color_discrete_sequence=px.colors.qualitative.Set2,
        hover_data=["platform", "number_sold"]
    )

    fig.update_yaxes(title="", tickfont=dict(size=13))
    fig.update_xaxes(title="Units Sold", tickfont=dict(size=12))
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        plot_bgcolor="#0b0f19",
        paper_bgcolor="#0b0f19",
        font_color="white",
        legend_title_text="Platform",
        title_font_size=20
    )

    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------
# PRICE VS RATING
# ------------------------------------------------------------
if price_col and rating_col:
    st.subheader("💸 Price vs Rating (per Platform)")
    try:
        fig = px.scatter(fdf, x=price_col, y=rating_col, color=platform_col,
                         hover_data=[title_col, cat_col, price_col, rating_col],
                         color_discrete_sequence=px.colors.sequential.Blues,
                         trendline="ols", title="Price vs Rating by Platform")
    except Exception:
        fig = px.scatter(fdf, x=price_col, y=rating_col, color=platform_col,
                         hover_data=[title_col, cat_col, price_col, rating_col],
                         color_discrete_sequence=px.colors.sequential.Blues,
                         title="Price vs Rating by Platform")
    fig.update_layout(plot_bgcolor="#0b0f19", paper_bgcolor="#0b0f19", font_color="white")
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------
# DOWNLOAD
# ------------------------------------------------------------
st.markdown("---")
csv_buf = fdf.to_csv(index=False).encode("utf-8-sig")
st.download_button("📥 Download Filtered Data", csv_buf, "filtered_market_data.csv", "text/csv")
