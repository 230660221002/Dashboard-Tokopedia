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
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:12px}
button[data-baseweb="tab"]{font-weight:600}
.cap{color:#5B6B7F;font-size:.85rem;margin:-6px 0 6px 0}
.note{border-left:4px solid #C2452D;background:#FDF3F0;padding:10px 14px;border-radius:6px;color:#4a2a22;font-size:.9rem}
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


d, cube, prod, pt = muat()
import re
def _rp(m):
    v = float(m.group(1).replace(",", "."))
    return "Rp" + (f"{v:,.0f}".replace(",", ".")) + " rb"
kat = d["kategori"]
kuin = [re.sub(r"Rp([\d,.]+) rb", _rp, x) for x in d["kuintil_harga"]]
meta = d["meta"]

st.markdown(f"""<div class="hero"><h1>Dasbor Ulasan Tokopedia</h1>
<p>{meta['baris']:,} ulasan pembeli &middot; {meta['tanggal_min']} s.d. {meta['tanggal_maks']} &middot;
Sumber: {meta['sumber']} (sudah dibersihkan)</p></div>""", unsafe_allow_html=True)

with st.container(border=True):
    pilih_kat = st.pills("Kategori produk", kat, selection_mode="multi", default=kat) or kat
    c1, c2 = st.columns([1, 2])
    with c1:
        y0, y1 = st.slider("Periode ulasan (tahun)", int(cube.tahun.min()), int(cube.tahun.max()),
                           (int(cube.tahun.min()), int(cube.tahun.max())))
    with c2:
        pilih_q = st.pills("Rentang harga produk", kuin, selection_mode="multi", default=kuin) or kuin

ic = [kat.index(k) for k in pilih_kat]
iq = [kuin.index(k) for k in pilih_q]
f = cube[cube.c.isin(ic) & cube.q.isin(iq) & cube.tahun.between(y0, y1)]
n, neg, avg = ringkas(f)
st.caption(f"{n:,} ulasan sesuai filter")

tab1, tab2, tab3 = st.tabs(["Ringkasan", "Kategori", "Produk"])

with tab1:
    if n == 0:
        st.info("Tidak ada ulasan untuk kombinasi filter ini. Longgarkan filter di atas.")
    else:
        neu = int(f[3].sum()); pos = int(f[4].sum() + f[5].sum())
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
            fig.add_scatter(x=bln.tanggal, y=bln.neg, name="% negatif", mode="lines+markers",
                            line=dict(color=RED, width=2), marker=dict(size=5))
            fig.add_scatter(x=bln.tanggal, y=bln.rata, name="Rata-rata bergerak 6 bulan", mode="lines",
                            line=dict(color=NAVY, width=3, dash="dot"))
            fig.update_layout(yaxis=dict(title="% negatif", ticksuffix="%"),
                              yaxis2=dict(overlaying="y", side="right", showgrid=False, title="ulasan"))
            st.plotly_chart(tata(fig, 400), width="stretch")
        with b.container(border=True):
            st.markdown("**Sebaran bintang**")
            st.markdown('<div class="cap">Jumlah ulasan per bintang.</div>', unsafe_allow_html=True)
            dist = pd.DataFrame({"Bintang": [f"{i} bintang" for i in range(1, 6)],
                                 "Ulasan": [int(f[i].sum()) for i in range(1, 6)]})
            fig = go.Figure(go.Pie(labels=dist.Bintang, values=dist.Ulasan, hole=0.58, sort=False,
                                   marker=dict(colors=[STAR[i] for i in range(1, 6)]),
                                   textinfo="percent", textposition="outside"))
            st.plotly_chart(tata(fig, 400), width="stretch")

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
            st.markdown('<div class="cap">Warna menunjukkan tingkat keluhan (biru rendah, merah tinggi). Garis tipis = interval kepercayaan 95% (Wilson).</div>', unsafe_allow_html=True)
            fig = go.Figure(go.Bar(
                x=t.neg, y=[f"{k}  ({v:.2f}%)" for k, v in zip(t.Kategori, t.neg)], orientation="h",
                marker=dict(color=t.neg, colorscale=SEV, cmin=0, cmax=max(t.neg.max(), 0.01), showscale=False),
                error_x=dict(type="data", symmetric=False, array=t.hi - t.neg, arrayminus=t.neg - t.lo, color="#4A5568", thickness=1.2),
                ))
            fig.update_xaxes(ticksuffix="%")
            st.plotly_chart(tata(fig, 380), width="stretch")
        with b.container(border=True):
            st.markdown("**Porsi ulasan per kategori**")
            st.markdown('<div class="cap">Seberapa besar tiap kategori dalam data terfilter.</div>', unsafe_allow_html=True)
            fig = px.pie(t, names="Kategori", values="Ulasan", hole=0.55,
                         color_discrete_sequence=["#2F4B6E", "#41689A", "#7F9CC3", "#C2452D", "#E8896F", "#B8C2CF"])
            fig.update_traces(textinfo="percent", textposition="outside")
            st.plotly_chart(tata(fig, 380), width="stretch")

        with st.container(border=True):
            st.markdown("**Peta panas: kategori x tahun (% bintang 1-2)**")
            st.markdown(f'<div class="cap">Sel dengan kurang dari {MIN_N} ulasan dikosongkan.</div>', unsafe_allow_html=True)
            h = f.groupby(["c", "tahun"])[[1, 2, 3, 4, 5]].sum()
            h["n"] = h.sum(axis=1); h["neg"] = (h[1] + h[2]) / h.n * 100
            h.loc[h.n < MIN_N, "neg"] = None
            piv = h["neg"].unstack("tahun")
            piv.index = [kat[i] for i in piv.index]
            fig = px.imshow(piv, aspect="auto", color_continuous_scale=SEV, text_auto=".1f",
                            labels=dict(color="% negatif"))
            fig.update_xaxes(side="top")
            st.plotly_chart(tata(fig, 330), width="stretch")

        t2 = t.sort_values("neg", ascending=False).rename(columns={"neg": "% bintang 1-2", "lo": "CI bawah", "hi": "CI atas"})
        st.dataframe(t2, hide_index=True, width="stretch", column_config={
            "Ulasan": st.column_config.NumberColumn(format="%d"),
            "Rata-rata": st.column_config.NumberColumn(format="%.2f"),
            "% bintang 1-2": st.column_config.ProgressColumn(format="%.2f%%", min_value=0, max_value=float(max(t2["% bintang 1-2"].max(), 1))),
            "CI bawah": st.column_config.NumberColumn(format="%.2f%%"),
            "CI atas": st.column_config.NumberColumn(format="%.2f%%")})

with tab3:
    cari = st.text_input("Cari nama produk", placeholder="ketik sebagian nama produk")
    g = pt[pt.tahun.between(y0, y1)].groupby("pi")[[1, 2, 3, 4, 5]].sum()
    g = g.join(prod[["nama", "c", "q", "harga"]])
    g = g[g.c.isin(ic) & g.q.isin(iq)]
    g["Ulasan"] = g[[1, 2, 3, 4, 5]].sum(axis=1)
    g = g[g.Ulasan > 0].copy()
    g["Rata-rata"] = sum(g[k] * k for k in range(1, 6)) / g.Ulasan
    g["Bintang 1-2"] = g[1] + g[2]
    g["% bintang 1-2"] = g["Bintang 1-2"] / g.Ulasan * 100
    if cari:
        g = g[g.nama.str.lower().str.contains(cari.lower(), regex=False)]
    g["Catatan"] = ["n kecil" if x < PROD_MIN else "" for x in g.Ulasan]
    out = g.assign(Kategori=g.c.map(lambda i: kat[i]))[
        ["nama", "Kategori", "harga", "Ulasan", "Rata-rata", "Bintang 1-2", "% bintang 1-2", "Catatan"]
    ].sort_values(["Bintang 1-2", "Ulasan"], ascending=False).rename(columns={"nama": "Produk", "harga": "Harga (Rp)"})
    st.markdown(f'<div class="note">{len(out):,} produk. Diurutkan dari keluhan terbanyak. Produk dengan kurang dari {PROD_MIN} ulasan diberi catatan "n kecil" karena persentasenya tidak stabil.</div>', unsafe_allow_html=True)
    st.write("")
    st.dataframe(out.head(200), hide_index=True, width="stretch", height=520, column_config={
        "Harga (Rp)": st.column_config.NumberColumn(format="%d"),
        "Rata-rata": st.column_config.NumberColumn(format="%.2f"),
        "% bintang 1-2": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)})

with st.expander("Kamus metrik"):
    st.markdown("- **Negatif (1-2)**: persentase ulasan bintang 1 dan 2 dari seluruh ulasan terfilter.\n"
                "- **CI 95% Wilson**: rentang kepercayaan proporsi, lebih stabil untuk sampel kecil.\n"
                f"- Bulan dengan n < {MIN_N} tidak digambar; produk dengan n < {PROD_MIN} diberi catatan.\n"
                "- Kuintil harga: lima kelompok harga produk dengan jumlah produk seimbang.")
