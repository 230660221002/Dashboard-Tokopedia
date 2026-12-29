"""Dasbor Ulasan Tokopedia (Streamlit native).
Data: data/data.json dan data/produk.json (dibangun bangun_data_dasbor.py dari dataset_tokopedia_2025_diperbaiki.csv).
Opsional WordCloud: dataset_tokopedia_2025_diperbaiki.csv di root proyek atau folder data/."""
import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from wordcloud import WordCloud

st.set_page_config(page_title="Dasbor Ulasan Tokopedia", page_icon="📊", layout="wide",
                   initial_sidebar_state="collapsed")
DATA = Path(__file__).parent / "data"
MIN_N, PROD_MIN = 30, 10
NAVY, RED, MUTED = "#2F4B6E", "#C2452D", "#8A97A8"
STAR = {1: "#C2452D", 2: "#E8896F", 3: "#C5CDD8", 4: "#7F9CC3", 5: "#2F4B6E"}
SEV = [[0, "#7F9CC3"], [0.5, "#F2C48D"], [1, "#C2452D"]]

STOPWORDS_ID = {
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "untuk", "dengan", "nya",
    "tidak", "ga", "gak", "yg", "juga", "saya", "aku", "sudah", "udah", "ada",
    "bisa", "lebih", "sangat", "banget", "ya", "aja", "lagi", "sama", "tapi",
    "buat", "karena", "kalau", "kalo", "barang", "produk", "toko", "beli",
    "order", "pesan", "pesanan", "terima", "kasih", "makasih", "kak", "min",
    "ok", "oke", "sip", "mantap", "bagus", "sesuai", "cepat", "aman"
}

st.markdown("""<style>
:root {
 --primary-color: #2F4B6E;
}
.block-container{padding-top:1.2rem;max-width:1280px}
header[data-testid="stHeader"]{background:transparent}
.hero{background:linear-gradient(120deg,#1F3550 0%,#2F4B6E 60%,#41689A 100%);color:#fff;border-radius:14px;
 padding:22px 28px;margin-bottom:14px}
.hero h1{color:#fff;font-size:1.65rem;margin:0 0 4px 0;padding:0;font-weight:700}
.hero p{margin:0;color:#D5E0EE;font-size:.92rem}
.pita-kuning{background:#FEF9E7;border-left:4px solid #D97706;color:#78350F;padding:10px 14px;
 border-radius:6px;font-size:0.88rem;margin-bottom:14px;line-height:1.45}
[data-testid="stMetric"]{background:#fff;border:1px solid #E1E7EF;border-radius:12px;padding:14px 18px;
 box-shadow:0 1px 2px rgba(20,40,70,.05)}
[data-testid="stMetricLabel"] p{color:#5B6B7F;font-size:.82rem;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
[data-testid="stMetricValue"]{color:#1E2A38;font-weight:700}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:12px}

/* Styling Pills Filter (Biru Solid saat aktif, Putih saat tidak aktif) */
button[data-testid="stBaseButton-pillsActive"],
button[kind="pillsActive"] {
 background-color: #2F4B6E !important;
 color: #FFFFFF !important;
 border-color: #2F4B6E !important;
}
button[data-testid="stBaseButton-pillsActive"] p,
button[kind="pillsActive"] p {
 color: #FFFFFF !important;
}
button[data-testid="stBaseButton-pillsActive"]:hover,
button[kind="pillsActive"]:hover {
 background-color: #1F3550 !important;
 border-color: #1F3550 !important;
}
button[data-testid="stBaseButton-pills"],
button[kind="pills"] {
 background-color: #FFFFFF !important;
 border-color: #CBD5E1 !important;
 color: #334155 !important;
}
button[data-testid="stBaseButton-pills"] p,
button[kind="pills"] p {
 color: #334155 !important;
}
button[data-testid="stBaseButton-pills"]:hover,
button[kind="pills"]:hover {
 border-color: #2F4B6E !important;
}
button[data-testid="stBaseButton-pills"]:hover p,
button[kind="pills"]:hover p {
 color: #2F4B6E !important;
}

/* Styling Tab Navigasi (Kotak Biru saat aktif, tanpa garis merah) */
div[data-baseweb="tab-list"]{gap:8px;border-bottom:none !important}
div[data-baseweb="tab-highlight"]{display:none !important}
button[data-baseweb="tab"]{
 font-weight:600;
 background-color:#FFFFFF;
 border:1px solid #E1E7EF !important;
 border-radius:8px !important;
 padding:8px 18px !important;
 color:#475569 !important;
}
button[data-baseweb="tab"][aria-selected="true"]{
 background-color:#2F4B6E !important;
 color:#FFFFFF !important;
 border-color:#2F4B6E !important;
}
button[data-baseweb="tab"][aria-selected="true"] p{
 color:#FFFFFF !important;
}

/* Hilangkan outline merah pada input fokus */
div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="input"] > div:focus-within {
 border-color: #2F4B6E !important;
 box-shadow: 0 0 0 1px #2F4B6E !important;
}

/* Styling tombol Atur ulang semua filter (tautan biru bergaris bawah, tidak terpotong) */
.st-key-reset_semua_filter {
 width: fit-content !important;
}
.st-key-reset_semua_filter button {
 background: transparent !important;
 border: none !important;
 padding: 0 !important;
 min-height: 0 !important;
 height: auto !important;
 box-shadow: none !important;
 color: #2F4B6E !important;
 white-space: nowrap !important;
}
.st-key-reset_semua_filter button p {
 color: #2F4B6E !important;
 text-decoration: underline !important;
 font-size: 0.86rem !important;
 font-weight: 500 !important;
 margin: 0 !important;
 white-space: nowrap !important;
 overflow: visible !important;
 text-overflow: unset !important;
}
.st-key-reset_semua_filter button:hover p {
 color: #1F3550 !important;
}

.cap{color:#5B6B7F;font-size:.85rem;margin:-6px 0 6px 0}
.note{border-left:4px solid #C2452D;background:#FDF3F0;padding:10px 14px;border-radius:6px;color:#4a2a22;font-size:.9rem}
.kamus-grid{display:grid;grid-template-columns:210px 1fr;gap:10px 20px;font-size:.9rem;line-height:1.45}
.kamus-term{font-weight:700}
</style>""", unsafe_allow_html=True)


@st.cache_data
def muat():
    d = json.loads((DATA / "data.json").read_text(encoding="utf-8"))
    p = json.loads((DATA / "produk.json").read_text(encoding="utf-8"))
    cube = pd.DataFrame(d["cube"], columns=["c", "m", "q", 1, 2, 3, 4, 5])
    cube["tahun"] = cube["m"] // 12
    prod = pd.DataFrame(p["produk"], columns=["id", "nama", "c", "q", "harga", "terjual", "toko"])
    pt = pd.DataFrame(p["produk_tahun"], columns=["pi", "tahun", 1, 2, 3, 4, 5])
    return d, cube, prod, pt


@st.cache_data
def muat_teks_ulasan():
    kandidat = [
        Path(__file__).parent / "dataset_tokopedia_2025_diperbaiki.csv",
        DATA / "dataset_tokopedia_2025_diperbaiki.csv",
        Path(__file__).parent / "tokopedia_product_reviews_2025.csv",
        DATA / "tokopedia_product_reviews_2025.csv",
    ]
    path_csv = next((p for p in kandidat if p.exists()), None)
    if path_csv is None:
        return None
    df = pd.read_csv(path_csv)
    col_map = {}
    for c in df.columns:
        cl = c.lower()
        if "review_text" in cl or "text" in cl or "ulasan" in cl or "komentar" in cl:
            col_map[c] = "teks"
        elif "rating" in cl or "bintang" in cl:
            col_map[c] = "rating"
        elif "category" in cl or "kategori" in cl:
            col_map[c] = "kategori"
        elif "date" in cl or "tanggal" in cl:
            col_map[c] = "tanggal"
    df = df.rename(columns=col_map)
    if "teks" not in df.columns:
        return None
    df["teks"] = df["teks"].fillna("").astype(str)
    if "tanggal" in df.columns:
        df["tahun"] = pd.to_datetime(df["tanggal"], errors="coerce").dt.year
    return df


def ringkas(df):
    n = int(df[[1, 2, 3, 4, 5]].sum().sum())
    neg = int(df[1].sum() + df[2].sum())
    tot = sum(int(df[k].sum()) * k for k in range(1, 6))
    return n, neg, (tot / n if n else 0.0)


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return max(0, c - h) * 100, (c + h) * 100


def tata(fig, h=380):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)",
                      paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter, sans-serif", size=13),
                      legend=dict(orientation="h", y=-0.15))
    fig.update_xaxes(gridcolor="rgba(130,140,155,.25)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(130,140,155,.25)", zeroline=False)
    return fig


def _rp(m):
    v = float(m.group(1).replace(",", "."))
    return "Rp" + (f"{v:,.0f}".replace(",", ".")) + " rb"


d, cube, prod, pt = muat()
kat = d["kategori"]
kuin = [re.sub(r"Rp([\d,.]+) rb", _rp, x) for x in d["kuintil_harga"]]
meta = d["meta"]
tahun_opsi = sorted(cube.tahun.unique().tolist())

# Inisialisasi state filter & pilihan produk
if "filter_kat" not in st.session_state:
    st.session_state.filter_kat = list(kat)
if "filter_y0" not in st.session_state:
    st.session_state.filter_y0 = tahun_opsi[0]
if "filter_y1" not in st.session_state:
    st.session_state.filter_y1 = tahun_opsi[-1]
if "filter_q" not in st.session_state:
    st.session_state.filter_q = list(kuin)
if "pilih_pi" not in st.session_state:
    st.session_state.pilih_pi = None
if "df_ver" not in st.session_state:
    st.session_state.df_ver = 0


def telusuri_kategori():
    pts = st.session_state.get("bar_kat", {}).get("selection", {}).get("points", [])
    if pts:
        nama = pts[0].get("customdata")
        nama = nama[0] if isinstance(nama, (list, tuple)) else nama
        if nama in kat:
            st.session_state.filter_kat = [nama]
            st.session_state.pilih_pi = None
            st.session_state.df_ver += 1
            st.toast(f"Filter kategori diubah ke {nama}. Buka tab 3. Produk untuk melihat produk bermasalah.", icon="🔎")


def reset_semua_filter():
    st.session_state.filter_kat = list(kat)
    st.session_state.filter_y0 = tahun_opsi[0]
    st.session_state.filter_y1 = tahun_opsi[-1]
    st.session_state.filter_q = list(kuin)
    st.session_state.pilih_pi = None
    st.session_state.df_ver += 1


st.markdown(f"""<div class="hero"><h1>Dasbor Ulasan Tokopedia</h1>
<p>{meta['baris']:,} ulasan pembeli &middot; {meta['tanggal_min']} s.d. {meta['tanggal_maks']} &middot;
Sumber: {meta['sumber']} (sudah dibersihkan)</p></div>""", unsafe_allow_html=True)

st.markdown(f"""<div class="pita-kuning"><strong>Catatan periode data:</strong> Data berakhir pada <strong>{meta['tanggal_maks']}</strong>.
Bulan terakhir (Desember 2025) adalah bulan parsial, dan ulasan setelah tanggal tersebut belum tercakup.</div>""", unsafe_allow_html=True)

with st.container(border=True):
    pilih_kat = st.pills("Kategori produk", kat, selection_mode="multi", key="filter_kat") or kat
    c1, c2 = st.columns([1.1, 1.9])
    with c1:
        st.markdown("<div style='font-size:0.85rem; font-weight:600; color:#5B6B7F; margin-bottom:4px;'>Periode ulasan (tahun)</div>", unsafe_allow_html=True)
        col_y0, col_txt, col_y1 = st.columns([10, 5, 10])
        with col_y0:
            y0 = st.selectbox("Dari", tahun_opsi, key="filter_y0", label_visibility="collapsed")
        with col_txt:
            st.markdown("<div style='text-align:center; padding-top:6px; color:#5B6B7F; font-size:0.9rem;'>sampai</div>", unsafe_allow_html=True)
        with col_y1:
            y1 = st.selectbox("Sampai", tahun_opsi, key="filter_y1", label_visibility="collapsed")

        if y0 > y1:
            y0, y1 = y1, y0

    with c2:
        pilih_q = st.pills("Rentang harga produk", kuin, selection_mode="multi", key="filter_q") or kuin

ic = [kat.index(k) for k in pilih_kat]
iq = [kuin.index(k) for k in pilih_q]
f = cube[cube.c.isin(ic) & cube.q.isin(iq) & cube.tahun.between(y0, y1)]
n, neg, avg = ringkas(f)

with st.container(horizontal=True, vertical_alignment="center"):
    st.button("Atur ulang semua filter", key="reset_semua_filter", on_click=reset_semua_filter)
    st.markdown(f"<div style='color:#5B6B7F; font-size:0.86rem; white-space:nowrap;'>{n:,}".replace(",", ".") + " ulasan sesuai filter</div>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["1. Ringkasan", "2. Kategori", "3. Produk"])

with tab1:
    if n == 0:
        st.info("Tidak ada ulasan untuk kombinasi filter ini. Longgarkan filter di atas.")
    else:
        neu = int(f[3].sum())
        pos = int(f[4].sum() + f[5].sum())
        k = st.columns(5)
        k[0].metric("Ulasan", f"{n:,}")
        k[1].metric("Rata-rata rating", f"{avg:.2f}")
        k[2].metric("Negatif (1-2)", f"{neg / n * 100:.2f}%")
        k[3].metric("Netral (3)", f"{neu / n * 100:.2f}%")
        k[4].metric("Positif (4-5)", f"{pos / n * 100:.2f}%")
        lo, hi = wilson(neg, n)
        st.caption(f"Interval kepercayaan 95% (Wilson) untuk % negatif: {lo:.2f}% sampai {hi:.2f}%")

        a, b = st.columns([3, 2])
        with a.container(border=True):
            st.markdown("**Tren bulanan: persentase ulasan bintang 1-2**")
            st.markdown(f'<div class="cap">Bulan dengan kurang dari {MIN_N} ulasan tidak digambar.</div>', unsafe_allow_html=True)
            bln = f.groupby("m")[[1, 2, 3, 4, 5]].sum()
            bln["n"] = bln.sum(axis=1)
            bln = bln[bln.n >= MIN_N].copy()
            bln["neg"] = (bln[1] + bln[2]) / bln.n * 100
            bln["tanggal"] = pd.to_datetime([f"{m // 12}-{m % 12 + 1:02d}-01" for m in bln.index])
            bln["rata"] = bln.neg.rolling(6, min_periods=3).mean()
            fig = go.Figure()
            fig.add_bar(x=bln.tanggal, y=bln.n, name="Jumlah ulasan", marker_color="rgba(127,156,195,.35)", yaxis="y2")
            bln["simbol"] = ["circle-open" if i == len(bln) - 1 else "circle" for i in range(len(bln))]
            bln["ukuran"] = [8 if i == len(bln) - 1 else 5 for i in range(len(bln))]
            bln["catatan"] = ["Bulan parsial (data s.d. " + meta["tanggal_maks"] + ")" if i == len(bln) - 1 else "" for i in range(len(bln))]
            fig.add_scatter(x=bln.tanggal, y=bln.neg, name="% negatif", mode="lines+markers",
                line=dict(color=RED, width=2),
                marker=dict(symbol=bln.simbol, size=bln.ukuran, line=dict(color=RED, width=2)),
                customdata=bln.catatan,
                hovertemplate="%{x|%b %Y}: %{y:.2f}%<br>%{customdata}<extra></extra>")

            fig.add_scatter(x=bln.tanggal, y=bln.rata, name="Rata-rata bergerak 6 bulan", mode="lines",
                            line=dict(color=NAVY, width=3, dash="dot"))
            fig.update_layout(yaxis=dict(title="% negatif", ticksuffix="%"),
                              yaxis2=dict(overlaying="y", side="right", showgrid=False, title="ulasan"))
            st.plotly_chart(tata(fig, 400), use_container_width=True)
        with b.container(border=True):
            st.markdown("**Sebaran bintang**")
            st.markdown('<div class="cap">Jumlah ulasan per bintang.</div>', unsafe_allow_html=True)
            dist = pd.DataFrame({"Bintang": [f"{i} bintang" for i in range(1, 6)],
                                 "Ulasan": [int(f[i].sum()) for i in range(1, 6)]})
            fig = go.Figure(go.Pie(labels=dist.Bintang, values=dist.Ulasan, hole=0.58, sort=False,
                                   marker=dict(colors=[STAR[i] for i in range(1, 6)]),
                                   textinfo="percent", textposition="outside"))
            st.plotly_chart(tata(fig, 400), use_container_width=True)

        # --- WORDCLOUD DI TAB RINGKASAN ---
        with st.container(border=True):
            st.markdown("**WordCloud ulasan pembeli**")
            st.markdown(
                '<div class="cap">Kata yang paling sering muncul pada teks ulasan sesuai filter kategori, tahun, dan sentimen.</div>',
                unsafe_allow_html=True,
            )

            df_teks = muat_teks_ulasan()
            if df_teks is None:
                st.info(
                    "File sumber teks ulasan (`dataset_tokopedia_2025_diperbaiki.csv`) belum ditemukan di folder proyek atau `data/`. "
                    "Letakkan file CSV tersebut agar WordCloud dapat dibuat secara otomatis."
                )
            else:
                wc_col1, wc_col2 = st.columns([2, 1])
                with wc_col1:
                    sentimen_wc = st.radio(
                        "Filter sentimen untuk WordCloud",
                        ["Semua ulasan", "Negatif (bintang 1-2)", "Netral (bintang 3)", "Positif (bintang 4-5)"],
                        horizontal=True,
                        key="wc_sentimen",
                    )
                with wc_col2:
                    max_kata = st.slider("Maksimal kata", min_value=30, max_value=150, value=80, step=10, key="wc_max")

                sub = df_teks.copy()
                if "kategori" in sub.columns:
                    sub = sub[sub["kategori"].isin(pilih_kat)]
                if "tahun" in sub.columns:
                    sub = sub[sub["tahun"].between(y0, y1)]
                if "rating" in sub.columns:
                    if sentimen_wc == "Negatif (bintang 1-2)":
                        sub = sub[sub["rating"].isin([1, 2])]
                    elif sentimen_wc == "Netral (bintang 3)":
                        sub = sub[sub["rating"] == 3]
                    elif sentimen_wc == "Positif (bintang 4-5)":
                        sub = sub[sub["rating"].isin([4, 5])]

                if len(sub) > 5000:
                    sub = sub.sample(5000, random_state=42)

                gabungan_teks = " ".join(sub["teks"].tolist()).lower()
                gabungan_teks = re.sub(r"[^a-zA-Z\s]", " ", gabungan_teks)

                if len(gabungan_teks.strip()) < 10:
                    st.warning("Teks ulasan tidak cukup untuk membentuk WordCloud pada kombinasi filter ini.")
                else:
                    colormap = "Reds" if "Negatif" in sentimen_wc else "Blues"
                    wc = WordCloud(
                        width=1000,
                        height=400,
                        background_color="white",
                        stopwords=STOPWORDS_ID,
                        max_words=max_kata,
                        colormap=colormap,
                        collocations=False,
                    ).generate(gabungan_teks)

                    fig_wc, ax_wc = plt.subplots(figsize=(10, 4))
                    ax_wc.imshow(wc, interpolation="bilinear")
                    ax_wc.axis("off")
                    plt.tight_layout(pad=0)
                    st.pyplot(fig_wc, use_container_width=True)
                    plt.close(fig_wc)
                    st.caption(f"Menampilkan WordCloud dari {len(sub):,} sampel ulasan.".replace(",", "."))

with tab2:
    rows = []
    for i, nama in enumerate(kat):
        if i in ic:
            nn, ng, av = ringkas(f[f.c == i])
            if nn:
                lo, hi = wilson(ng, nn)
                rows.append({"Kategori": nama, "Ulasan": nn, "Rata-rata": av, "neg": ng / nn * 100,
                             "lo": lo, "hi": hi})
    if not rows:
        st.info("Tidak ada data untuk filter ini.")
    else:
        t = pd.DataFrame(rows).sort_values("neg")
        a, b = st.columns([3, 2])
        with a.container(border=True):
            st.markdown("**Persentase ulasan bintang 1-2 per kategori**")
            st.markdown('<div class="cap">Warna menunjukkan tingkat keluhan (biru rendah, merah tinggi). Garis tipis = interval kepercayaan 95% (Wilson). Klik batang untuk menelusuri ke produk di kategori itu.</div>', unsafe_allow_html=True)
            fig = go.Figure(go.Bar(
                x=t.neg, y=[f"{k}  ({v:.2f}%)" for k, v in zip(t.Kategori, t.neg)], orientation="h",
                marker=dict(color=t.neg, colorscale=SEV, cmin=0, cmax=max(t.neg.max(), 0.01), showscale=False),
                error_x=dict(type="data", symmetric=False, array=t.hi - t.neg, arrayminus=t.neg - t.lo, color="#4A5568", thickness=1.2),
            ))
            fig.update_xaxes(ticksuffix="%")
            fig.update_traces(customdata=list(t.Kategori), selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=.45)))
            st.plotly_chart(tata(fig, 380), use_container_width=True, on_select=telusuri_kategori, key="bar_kat",
                            selection_mode="points")
        with b.container(border=True):
            st.markdown("**Porsi ulasan per kategori**")
            st.markdown('<div class="cap">Seberapa besar tiap kategori dalam data terfilter.</div>', unsafe_allow_html=True)
            fig = px.pie(t, names="Kategori", values="Ulasan", hole=0.55,
                         color_discrete_sequence=["#2F4B6E", "#41689A", "#7F9CC3", "#C2452D", "#E8896F", "#B8C2CF"])
            fig.update_traces(textinfo="percent", textposition="outside")
            st.plotly_chart(tata(fig, 380), use_container_width=True)

        with st.container(border=True):
            st.markdown("**Heatmap: kategori x tahun (% bintang 1-2)**")
            st.markdown(f'<div class="cap">Sel dengan kurang dari {MIN_N} ulasan dikosongkan.</div>', unsafe_allow_html=True)
            h = f.groupby(["c", "tahun"])[[1, 2, 3, 4, 5]].sum()
            h["n"] = h.sum(axis=1)
            h["neg"] = (h[1] + h[2]) / h.n * 100
            h.loc[h.n < MIN_N, "neg"] = None
            piv = h["neg"].unstack("tahun")
            piv.index = [kat[i] for i in piv.index]
            fig = px.imshow(piv, aspect="auto", color_continuous_scale=SEV, text_auto=".1f",
                            labels=dict(color="% negatif"))
            fig.update_xaxes(side="top")
            st.plotly_chart(tata(fig, 330), use_container_width=True)

        t2 = t.sort_values("neg", ascending=False).rename(columns={"neg": "% bintang 1-2", "lo": "CI bawah", "hi": "CI atas"})
        st.dataframe(t2, hide_index=True, use_container_width=True, column_config={
            "Ulasan": st.column_config.NumberColumn(format="%d"),
            "Rata-rata": st.column_config.NumberColumn(format="%.2f"),
            "% bintang 1-2": st.column_config.ProgressColumn(format="%.2f%%", min_value=0, max_value=float(max(t2["% bintang 1-2"].max(), 1))),
            "CI bawah": st.column_config.NumberColumn(format="%.2f%%"),
            "CI atas": st.column_config.NumberColumn(format="%.2f%%")})

with tab3:
    g = pt[pt.tahun.between(y0, y1)].groupby("pi")[[1, 2, 3, 4, 5]].sum()
    g = g.join(prod[["nama", "c", "q", "harga", "terjual", "toko"]])
    g = g[g.c.isin(ic) & g.q.isin(iq)]
    g["Ulasan"] = g[[1, 2, 3, 4, 5]].sum(axis=1)
    g = g[g.Ulasan > 0].copy()
    g["Rata-rata"] = sum(g[k] * k for k in range(1, 6)) / g.Ulasan
    g["Bintang 1-2"] = g[1] + g[2]
    g["% bintang 1-2"] = g["Bintang 1-2"] / g.Ulasan * 100

    def tutup_panel():
        st.session_state.pilih_pi = None
        st.session_state.df_ver += 1

    # --- KARTU RINCIAN PRODUK (MUNCUL SAAT BARIS DIKLIK) ---
    if st.session_state.pilih_pi is not None and st.session_state.pilih_pi in g.index:
        row_p = g.loc[st.session_state.pilih_pi]
        with st.container(border=True):
            h_kiri, h_kanan = st.columns([5, 1])
            with h_kiri:
                st.markdown(f"<div style='font-size:1.1rem; font-weight:700; color:#1E2A38;'>{row_p['nama']}</div>", unsafe_allow_html=True)
                harga_fmt = f"Rp{int(row_p['harga']):,}".replace(",", ".")
                terjual_fmt = f"{int(row_p['terjual']):,}".replace(",", ".")
                url_tokped = f"https://www.tokopedia.com/search?st=product&q={row_p['nama'].replace(' ', '%20')}"
                st.markdown(
                    f"<div style='font-size:0.85rem; color:#5B6B7F; margin-bottom:12px;'>"
                    f"{kat[int(row_p['c'])]} &middot; {harga_fmt} &middot; terjual {terjual_fmt} &middot; toko {int(row_p['toko'])} &middot; "
                    f"<a href='{url_tokped}' target='_blank' style='color:#2563EB; text-decoration:underline;'>cari di Tokopedia</a>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            with h_kanan:
                st.button("Tutup rincian", key="tutup_rincian", on_click=tutup_panel, use_container_width=True)

            m1, m2, m3 = st.columns(3)
            with m1:
                st.markdown(f"<div style='font-size:1.6rem; font-weight:700; color:#1E2A38;'>{int(row_p['Ulasan']):,}</div>"
                            f"<div style='font-size:0.82rem; color:#5B6B7F;'>Ulasan (periode terpilih)</div>", unsafe_allow_html=True)
            with m2:
                st.markdown(f"<div style='font-size:1.6rem; font-weight:700; color:#1E2A38;'>{row_p['Rata-rata']:.2f}".replace(".", ",") + "</div>"
                            f"<div style='font-size:0.82rem; color:#5B6B7F;'>Rata-rata rating</div>", unsafe_allow_html=True)
            with m3:
                st.markdown(f"<div style='font-size:1.6rem; font-weight:700; color:#1E2A38;'>{row_p['% bintang 1-2']:.1f}%".replace(".", ",") + "</div>"
                            f"<div style='font-size:0.82rem; color:#5B6B7F;'>% bintang 1-2</div>", unsafe_allow_html=True)

            # Grafik batang sebaran bintang 1 - 5
            bintang_x = [1, 2, 3, 4, 5]
            bintang_y = [int(row_p[b]) for b in bintang_x]
            fig_bar = go.Figure(go.Bar(
                x=bintang_x,
                y=bintang_y,
                marker_color=[STAR[b] for b in bintang_x],
                width=0.65,
                text=bintang_y,
                textposition="none",
                hovertemplate="Bintang %{x}: %{y} ulasan<extra></extra>",
            ))
            fig_bar.update_layout(
                height=210,
                margin=dict(l=10, r=10, t=16, b=10),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(title="Bintang", tickmode="linear", tick0=1, dtick=1, showgrid=False),
                yaxis=dict(title="", rangemode="tozero", gridcolor="rgba(130,140,155,.25)"),
                showlegend=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    # --- CONTAINER TABEL PRODUK ---
    with st.container(border=True):
        t_kiri, t_kanan = st.columns([2.5, 1])
        with t_kanan:
            cari = st.text_input("Cari nama produk", placeholder="Cari nama produk", label_visibility="collapsed")

        g_view = g.copy()
        if cari:
            g_view = g_view[g_view.nama.str.lower().str.contains(cari.lower(), regex=False)]

        tot_produk = len(g_view)
        tot_ulasan_p = int(g_view["Ulasan"].sum())
        tot_neg_p = int(g_view["Bintang 1-2"].sum())

        with t_kiri:
            st.markdown("<div style='font-size:1.05rem; font-weight:700; color:#1E2A38;'>Produk dengan keluhan terbanyak</div>", unsafe_allow_html=True)
            st.markdown(
                f"<div style='font-size:0.84rem; color:#5B6B7F;'>"
                f"{tot_produk:,}".replace(",", ".") + f" produk, {tot_ulasan_p:,}".replace(",", ".") +
                f" ulasan, {tot_neg_p:,}".replace(",", ".") + " berbintang 1-2. Menampilkan 200 teratas. Klik baris untuk rincian."
                f"</div>",
                unsafe_allow_html=True,
            )

        g_view["Catatan"] = ["n kecil" if x < PROD_MIN else "" for x in g_view.Ulasan]
        out_df = g_view.assign(Kategori=g_view.c.map(lambda i: kat[i]))
        cols = ["nama", "Kategori", "harga", "Ulasan", "Rata-rata", "Bintang 1-2", "% bintang 1-2", "Catatan"]
        out = out_df[cols].sort_values(["Bintang 1-2", "Ulasan"], ascending=False).head(200)
        idx = list(out.index)
        out = out.rename(columns={"nama": "Produk", "harga": "Harga (Rp)"})
        ev = st.dataframe(out, hide_index=True, use_container_width=True, height=420, on_select="rerun",
                          selection_mode="single-row", key=f"df_{st.session_state.df_ver}",
                          column_config={
                              "Harga (Rp)": st.column_config.NumberColumn(format="%d"),
                              "Rata-rata": st.column_config.NumberColumn(format="%.2f"),
                              "% bintang 1-2": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)})
        rows_sel = ev.selection.rows if ev and ev.selection else []
        if rows_sel:
            pilih = idx[rows_sel[0]]
            if pilih != st.session_state.pilih_pi:
                st.session_state.pilih_pi = pilih
                st.rerun()


# --- BUKTI KONSISTENSI ANGKA ---
def jalur_hitung():
    mm = f[[1, 2, 3, 4, 5]]
    kartu = n
    tren = int(f.groupby("m")[[1, 2, 3, 4, 5]].sum().sum().sum())
    donat = int(sum(f[i].sum() for i in range(1, 6)))
    kategori = int(sum(ringkas(f[f.c == i])[0] for i in ic))
    peta = int(f.groupby(["c", "tahun"])[[1, 2, 3, 4, 5]].sum().sum().sum())
    gp = pt[pt.tahun.between(y0, y1)].groupby("pi")[[1, 2, 3, 4, 5]].sum().join(prod[["c", "q"]])
    gp = gp[gp.c.isin(ic) & gp.q.isin(iq)]
    produk = int(gp[[1, 2, 3, 4, 5]].sum().sum())
    return {"Kartu ringkasan": kartu, "Grafik tren (jumlah semua bulan)": tren,
            "Donat (jumlah semua bintang)": donat, "Batang kategori (jumlah semua kategori)": kategori,
            "Heatmap (jumlah semua sel)": peta, "Tabel produk (jumlah semua produk)": produk}


_j = jalur_hitung()
_ok = len(set(_j.values())) == 1
with st.expander("Bukti konsistensi angka (filter yang sama, enam jalur hitung berbeda) " + ("- konsisten" if _ok else "- TIDAK konsisten")):
    st.dataframe(pd.DataFrame({"Visual": list(_j.keys()), "Total ulasan": list(_j.values())}),
                 hide_index=True, use_container_width=True,
                 column_config={"Total ulasan": st.column_config.NumberColumn(format="%d")})
    if _ok:
        st.success("Semua jalur menghasilkan angka sama.")
    else:
        st.error("Ada selisih antar visual, periksa data.")

# --- KAMUS METRIK ---
with st.expander("Kamus metrik"):
    st.markdown(
        """<div class="kamus-grid">
<div class="kamus-term">Jumlah ulasan</div>
<div>Banyak baris ulasan yang lolos filter (sumber: <code>review_id</code>).</div>
<div class="kamus-term">Rata-rata rating</div>
<div>Jumlah bintang dibagi jumlah ulasan. Tanpa ulasan ditampilkan "-", bukan 0 (sumber: <code>rating</code>).</div>
<div class="kamus-term">% negatif</div>
<div>Ulasan bintang 1 dan 2 dibagi jumlah ulasan &times; 100 (sumber: <code>rating</code>).</div>
<div class="kamus-term">% netral</div>
<div>Ulasan bintang 3 dibagi jumlah ulasan &times; 100 (sumber: <code>rating</code>).</div>
<div class="kamus-term">% positif</div>
<div>Ulasan bintang 4 dan 5 dibagi jumlah ulasan &times; 100 (sumber: <code>rating</code>).</div>
<div class="kamus-term">Interval 95% (Wilson)</div>
<div>Interval kepercayaan proporsi negatif: (p + z&sup2;/2n &plusmn; z&radic;(p(1&minus;p)/n + z&sup2;/4n&sup2;)) / (1 + z&sup2;/n), dengan z = 1,96 (sumber: <code>rating</code>).</div>
<div class="kamus-term">Sampel kecil</div>
<div>Kurang dari 30 ulasan (bulan pada grafik tren atau sel Heatmap) atau kurang dari 10 ulasan (produk).</div>
<div class="kamus-term">Rentang harga</div>
<div>Lima kelompok (kuintil) dengan jumlah ulasan hampir sama. Batas: Rp25.700, Rp60.000, Rp125.700, Rp288.108 (sumber: <code>product_price</code>).</div>
<div class="kamus-term">Bulan parsial</div>
<div>Bulan terakhir yang datanya belum penuh (data berakhir 12 Desember 2025; sumber: <code>review_date</code>).</div>
</div>""",
        unsafe_allow_html=True,
    )
