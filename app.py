"""Dasbor Ulasan Tokopedia di Streamlit.
Menampilkan dasbor HTML/Chart.js yang sama persis dengan versi web (tata letak, filter, drill-down),
dengan data.json dan produk.json disisipkan langsung ke halaman. Versi native Streamlit: app_native.py."""
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Dasbor Ulasan Tokopedia", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
header[data-testid="stHeader"],footer{display:none}
.block-container{padding:0!important;max-width:100%!important}
iframe{border:0}
</style>""", unsafe_allow_html=True)

DATA = Path(__file__).parent / "data"


@st.cache_data
def halaman() -> str:
    html = (DATA / "index.html").read_text(encoding="utf-8")
    inline = {n: json.loads((DATA / n).read_text(encoding="utf-8")) for n in ("data.json", "produk.json")}
    shim = ("<script>const __INL=" + json.dumps(inline, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            + ";const __f=window.fetch.bind(window);window.fetch=function(u){const k=String(u);"
            "if(__INL[k])return Promise.resolve({ok:true,status:200,json:()=>Promise.resolve(__INL[k])});"
            "return __f(u)};"
            "document.addEventListener('click',function(e){const a=e.target.closest&&e.target.closest('a[href^=\"#\"]');"
            "if(a){e.preventDefault();location.hash=a.getAttribute('href')}},true);</script>")
    return html.replace("<script>", shim + "<script>", 1) if False else html.replace(
        '<script src="https://cdnjs', shim + '<script src="https://cdnjs', 1)


components.html(halaman(), height=2400, scrolling=True)
