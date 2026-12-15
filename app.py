"""Dasbor Ulasan Tokopedia (Streamlit native).
Data: data/data.json dan data/produk.json (dibangun bangun_data_dasbor.py dari tokopedia_product_reviews_2025.csv)."""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Dasbor Ulasan Tokopedia", page_icon="📊", layout="wide",
                   initial_sidebar_state="collapsed")
DATA = Path(__file__).parent / "data"
MIN_N, PROD_MIN = 30, 10
NAVY, RED, MUTED = "#2F4B6E", "#C2452D", "#8A97A8"
STAR = {1: "#C2452D", 2: "#E8896F", 3: "#C5CDD8", 4: "#7F9CC3", 5: "#2F4B6E"}
SEV = [[0, "#7F9CC3"], [0.5, "#F2C48D"], [1, "#C2452D"]]

st.markdown("""<style>
.block-container{padding-top:1.2rem;max-width:1280px}
header[data-testid="stHeader"]{background:transparent}
.hero{background:linear-gradient(120deg,#1F3550 0%,#2F4B6E 60%,#41689A 100%);color:#fff;border-radius:14px;
 padding:22px 28px;margin-bottom:14px}
.hero h1{color:#fff;font-size:1.65rem;margin:0 0 4px 0;padding:0;font-weight:700}
.hero p{margin:0;color:#D5E0EE;font-size:.92rem}
[data-testid="stMetric"]{background:#fff;border:1px solid #E1E7EF;border-radius:12px;padding:14px 18px;
 box-shadow:0 1px 2px rgba(20,40,70,.05)}
[data-testid="stMetricLabel"] p{color:#5B6B7F;font-size:.82rem;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
[data-testid="stMetricValue"]{color:#1E2A38;font-weight:700}
