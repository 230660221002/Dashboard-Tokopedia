"""Dasbor Ulasan Tokopedia (versi Streamlit). Data: data/data.json dan data/produk.json,
dibangun oleh bangun_data_dasbor.py dari tokopedia_product_reviews_2025.csv."""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dasbor Ulasan Tokopedia", layout="wide")
DATA = Path(__file__).parent / "data"
MIN_N, PROD_MIN = 30, 10
BASE, ALERT = "#2F4B6E", "#C2452D"


@st.cache_data
def muat():
    d = json.loads((DATA / "data.json").read_text(encoding="utf-8"))
    p = json.loads((DATA / "produk.json").read_text(encoding="utf-8"))
    cube = pd.DataFrame(d["cube"], columns=["c", "m", "q", 1, 2, 3, 4, 5])
    cube["tahun"] = cube["m"] // 12
    cube["bulan"] = cube["m"] % 12 + 1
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


d, cube, prod, pt = muat()
kat, kuin = d["kategori"], d["kuintil_harga"]

st.title("Dasbor Ulasan Tokopedia")
st.caption(f"{d['meta']['baris']:,} ulasan, {d['meta']['tanggal_min']} s.d. {d['meta']['tanggal_maks']}")

st.markdown("""<style>
.block-container{padding-top:3.5rem;max-width:1200px}
h1{font-size:1.7rem!important;color:#1E2A38}
[data-testid="stMetric"]{background:#fff;border:1px solid #E1E7EF;border-radius:10px;padding:12px 16px}
[data-testid="stMetricValue"]{color:#2F4B6E}
</style>""", unsafe_allow_html=True)
with st.container(border=True):
    pilih_kat = st.pills("Kategori produk", kat, selection_mode="multi", default=kat) or kat
    c1, c2 = st.columns([1, 2])
    with c1:
        y0, y1 = st.slider("Periode (tahun)", int(cube.tahun.min()), int(cube.tahun.max()),
                           (int(cube.tahun.min()), int(cube.tahun.max())))
    with c2:
        pilih_q = st.pills("Rentang harga produk", kuin, selection_mode="multi", default=kuin) or kuin

ic = [kat.index(k) for k in pilih_kat]
iq = [kuin.index(k) for k in pilih_q]
f = cube[cube.c.isin(ic) & cube.q.isin(iq) & cube.tahun.between(y0, y1)]
n, neg, avg = ringkas(f)

hal = st.tabs(["1. Ringkasan", "2. Kategori", "3. Produk"])

with hal[0]:
    if n == 0:
        st.info("Tidak ada ulasan untuk kombinasi filter ini.")
    else:
        a, b, c = st.columns(3)
        a.metric("Jumlah ulasan", f"{n:,}")
        b.metric("Rata-rata rating", f"{avg:.3f}")
        lo, hi = wilson(neg, n)
        c.metric("Ulasan bintang 1-2", f"{neg / n * 100:.2f}%", help=f"CI 95% Wilson: {lo:.2f}% sampai {hi:.2f}%")
        dist = pd.DataFrame({"bintang": [1, 2, 3, 4, 5], "ulasan": [int(f[k].sum()) for k in range(1, 6)]})
        st.plotly_chart(px.bar(dist, x="bintang", y="ulasan", title="Sebaran bintang", color_discrete_sequence=[BASE]), width='stretch')
        bln = f.groupby("m")[[1, 2, 3, 4, 5]].sum()
        bln["n"] = bln.sum(axis=1)
        bln = bln[bln.n >= MIN_N]
        bln["neg%"] = (bln[1] + bln[2]) / bln.n * 100
        bln["tanggal"] = pd.to_datetime([f"{m // 12}-{m % 12 + 1:02d}-01" for m in bln.index])
        st.plotly_chart(px.line(bln, x="tanggal", y="neg%", color_discrete_sequence=[ALERT], title=f"% bintang 1-2 per bulan (bulan dengan n < {MIN_N} tidak digambar)"),
                        width='stretch')

with hal[1]:
    rows = []
    for i, nama in enumerate(kat):
        if i not in ic:
            continue
        nn, ng, av = ringkas(f[f.c == i])
        if nn:
            lo, hi = wilson(ng, nn)
            rows.append({"Kategori": nama, "Ulasan": nn, "Rata-rata": round(av, 3),
                         "% bintang 1-2": round(ng / nn * 100, 2), "CI bawah": round(lo, 2), "CI atas": round(hi, 2)})
    if rows:
        t = pd.DataFrame(rows).sort_values("% bintang 1-2", ascending=False)
        st.plotly_chart(px.bar(t, x="% bintang 1-2", y="Kategori", orientation="h", color_discrete_sequence=[BASE],
                               error_x=t["CI atas"] - t["% bintang 1-2"],
                               error_x_minus=t["% bintang 1-2"] - t["CI bawah"]), width='stretch')
        st.dataframe(t, hide_index=True, width='stretch')
    else:
        st.info("Tidak ada data.")

with hal[2]:
    cari = st.text_input("Cari nama produk")
    g = pt[pt.tahun.between(y0, y1)].groupby("pi")[[1, 2, 3, 4, 5]].sum()
    g = g.join(prod.set_index(prod.index)[["id", "nama", "c", "q", "harga"]])
    g = g[g.c.isin(ic) & g.q.isin(iq)]
    g["Ulasan"] = g[[1, 2, 3, 4, 5]].sum(axis=1)
    g = g[g.Ulasan > 0]
    g["Rata-rata"] = sum(g[k] * k for k in range(1, 6)) / g.Ulasan
    g["Bintang 1-2"] = g[1] + g[2]
    g["% bintang 1-2"] = g["Bintang 1-2"] / g.Ulasan * 100
    if cari:
        g = g[g.nama.str.lower().str.contains(cari.lower(), regex=False)]
    g["Catatan"] = ["n kecil" if x < PROD_MIN else "" for x in g.Ulasan]
    out = g.assign(Kategori=g.c.map(lambda i: kat[i]))[
        ["nama", "Kategori", "harga", "Ulasan", "Rata-rata", "Bintang 1-2", "% bintang 1-2", "Catatan"]
    ].sort_values(["Bintang 1-2", "Ulasan"], ascending=False).rename(columns={"nama": "Produk", "harga": "Harga (Rp)"})
    st.caption(f"{len(out):,} produk. Diurutkan dari keluhan terbanyak.")
    st.dataframe(out.head(200).round(2), hide_index=True, width='stretch')

with st.expander("Kamus metrik"):
    st.markdown("- **Ulasan bintang 1-2**: ulasan negatif. Persentase = bintang 1-2 / seluruh ulasan terfilter.\n"
                "- **CI 95% Wilson**: rentang kepercayaan proporsi, lebih stabil untuk sampel kecil.\n"
                f"- Bulan dengan n < {MIN_N} tidak digambar; produk dengan n < {PROD_MIN} diberi tanda.")
