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

TEMA = """<style>
#tema{position:fixed;top:10px;right:14px;z-index:99;border:1px solid var(--line);background:var(--panel);color:var(--ink);
border-radius:999px;padding:6px 14px;font:600 13px system-ui,sans-serif;cursor:pointer;box-shadow:0 1px 3px rgba(0,0,0,.12)}
#tema:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
</style>
<script>
(function(){var r=document.documentElement,k='tema-dasbor',t='light';
try{t=localStorage.getItem(k)||'light'}catch(e){}
function set(v){t=v;r.setAttribute('data-theme',v);try{localStorage.setItem(k,v)}catch(e){}
var b=document.getElementById('tema');if(b){b.textContent=v==='dark'?'\u2600 Mode terang':'\u263E Mode gelap';b.setAttribute('aria-pressed',v==='dark')}}
r.setAttribute('data-theme',t);
document.addEventListener('DOMContentLoaded',function(){var b=document.createElement('button');b.id='tema';b.type='button';
b.onclick=function(){set(t==='dark'?'light':'dark')};document.body.appendChild(b);set(t)});
})();
</script>"""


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
    return html.replace('<script src="https://cdnjs', TEMA + shim + '<script src="https://cdnjs', 1)


components.html(halaman(), height=2400, scrolling=True)
