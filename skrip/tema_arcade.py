"""
Tema tampilan "Arcade" untuk 05_dashboard.py.

Ini hanya mengubah TAMPILAN dashboard (warna, huruf, animasi, efek klik). Isi grafik dan
data Excel tidak berubah: grafik tetap putih bergaya Wilke/Knaflic, dibingkai seperti layar.

Isi modul:
  - TEMA            : 3 palet bertema game (neon arcade, synthwave, pixel siang)
  - pasang_tema()   : menyuntikkan CSS + sprite piksel melayang di latar
  - hero()          : kartu pembuka dengan sprite piksel yang bisa diklik
  - pasang_efek()   : efek klik (ledakan piksel, pencapaian)

Semua sprite digambar sendiri dari kisi piksel di bawah (tanpa gambar dari internet),
jadi dashboard tetap jalan offline dan tidak memakai aset game milik pihak lain.
"""
import base64
import json
from string import Template

import streamlit as st
import streamlit.components.v1 as components

# ──────────────────────────────────────────────────────────────────────────────
# Palet tema
# ──────────────────────────────────────────────────────────────────────────────
TEMA = {
    "Neon Arcade": dict(
        bg1="#0B0A1C", bg2="#140E30", bg3="#0A1426",
        blob1="rgba(255,61,203,0.22)", blob2="rgba(45,226,230,0.18)", blob3="rgba(124,77,255,0.20)",
        aksen="#FF3DCB", aksen2="#2DE2E6", teks="#EEEAFF", teks2="#ABA5CC", teks_aksen="#0B0A1C",
        kaca="rgba(20,14,48,0.55)", kaca_kuat="rgba(255,255,255,0.10)", garis="rgba(45,226,230,0.35)",
        menu="rgba(20,14,48,0.97)", bayangan="rgba(0,0,0,0.45)", keras="#05040E",
        glow="rgba(255,61,203,0.45)", grid="rgba(255,61,203,0.35)", crt="rgba(0,0,0,0.22)",
        bintang="#FFFFFF"),
    "Synthwave Senja": dict(
        bg1="#1A0A2E", bg2="#2C0F3D", bg3="#120722",
        blob1="rgba(255,138,61,0.24)", blob2="rgba(255,61,127,0.20)", blob3="rgba(150,80,255,0.18)",
        aksen="#FF8A3D", aksen2="#FF3D7F", teks="#FFEFE6", teks2="#C9A9BE", teks_aksen="#1A0A2E",
        kaca="rgba(44,15,61,0.55)", kaca_kuat="rgba(255,255,255,0.10)", garis="rgba(255,138,61,0.35)",
        menu="rgba(44,15,61,0.97)", bayangan="rgba(0,0,0,0.45)", keras="#0A0314",
        glow="rgba(255,90,90,0.45)", grid="rgba(255,61,127,0.38)", crt="rgba(0,0,0,0.22)",
        bintang="#FFE3C4"),
    "Pixel Siang": dict(
        bg1="#FFF4E2", bg2="#FDEAD6", bg3="#E7F1FF",
        blob1="rgba(91,63,217,0.16)", blob2="rgba(232,67,111,0.14)", blob3="rgba(45,180,230,0.16)",
        aksen="#5B3FD9", aksen2="#E8436F", teks="#1E1838", teks2="#5A5478", teks_aksen="#FFFFFF",
        kaca="rgba(255,255,255,0.70)", kaca_kuat="rgba(91,63,217,0.08)", garis="rgba(30,24,56,0.85)",
        menu="rgba(255,255,255,0.98)", bayangan="rgba(30,24,56,0.15)", keras="#1E1838",
        glow="rgba(91,63,217,0.20)", grid="rgba(91,63,217,0.22)", crt="rgba(0,0,0,0.035)",
        bintang="rgba(91,63,217,0.35)"),
}

# ──────────────────────────────────────────────────────────────────────────────
# Sprite piksel (gambar sendiri). Huruf = warna, titik = transparan.
# ──────────────────────────────────────────────────────────────────────────────
STIK = [
    "..kkkkkkkkkkkk..",
    ".kaaaaaaaaaaaak.",
    "kaawaaaaaaaayaak",
    "kawwwaakkaabarak",
    "kaawaaaaaaaagaak",
    "kaaaaaaaaaaaaaak",
    "kaaaakkkkkkaaaak",
    ".kaak......kaak.",
    "..kk........kk..",
]
KOIN = [
    "..kkkk..",
    ".kYYYYk.",
    "kYwYYoYk",
    "kYwYYoYk",
    "kYYYYoYk",
    "kYYYYoYk",
    ".kYYYYk.",
    "..kkkk..",
]
HATI = [
    ".rr...rr.",
    "rwrr.rrrr",
    "rwrrrrrrr",
    "rrrrrrrrr",
    ".rrrrrrr.",
    "..rrrrr..",
    "...rrr...",
    "....r....",
]
BINTANG = [
    "....Y....",
    "...YYY...",
    "...YwY...",
    "YYYYwYYYY",
    ".YYYYYYY.",
    "..YYYYY..",
    "..YY.YY..",
    ".YY...YY.",
    "YY.....YY",
]
KASET = [                       # cartridge game generik
    "kkkkkkkkkk",
    "kbbbbbbbbk",
    "kbwwwwwwbk",
    "kbwaaaawbk",
    "kbwaaaawbk",
    "kbwwwwwwbk",
    "kbbbbbbbbk",
    "kbkbkbkbbk",
    "kkkkkkkkkk",
]


def _sprite(kisi, t, px=4):
    """Kisi huruf → data URI SVG piksel tajam."""
    warna = {"k": t["keras"], "a": t["aksen"], "b": t["aksen2"], "w": "#FFFFFF",
             "Y": "#FFD23F", "o": "#D99A00", "r": "#FF4D6D", "g": "#3DDC84", "y": "#FFD23F"}
    tinggi, lebar = len(kisi), max(len(r) for r in kisi)
    kotak = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{warna[c]}"/>'
                    for y, baris in enumerate(kisi) for x, c in enumerate(baris) if c in warna)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" '
           f'width="{lebar * px}" height="{tinggi * px}" shape-rendering="crispEdges">{kotak}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# ──────────────────────────────────────────────────────────────────────────────
# CSS
# ──────────────────────────────────────────────────────────────────────────────
CSS = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Chakra+Petch:wght@400;500;600;700&display=swap');

:root { --aksen: $aksen; --aksen2: $aksen2; --glow: $glow; }

/* ── Latar: bintang + cahaya neon + lantai grid synthwave ── */
.stApp {
    background: linear-gradient(180deg, $bg1 0%, $bg2 55%, $bg3 100%) fixed;
    color: $teks;
}
.stApp::before {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
        radial-gradient(1.5px 1.5px at 20px 30px, $bintang 50%, transparent 51%) 0 0 / 180px 180px,
        radial-gradient(1px 1px at 90px 120px, $bintang 50%, transparent 51%) 0 0 / 220px 220px,
        radial-gradient(2px 2px at 150px 60px, $bintang 50%, transparent 51%) 0 0 / 310px 310px,
        radial-gradient(circle at 12% 18%, $blob1 0, transparent 32%),
        radial-gradient(circle at 88% 12%, $blob2 0, transparent 34%),
        radial-gradient(circle at 60% 70%, $blob3 0, transparent 36%);
    animation: kelip 4s steps(2) infinite;
}
@keyframes kelip { 50% { opacity: .82; } }
.stApp::after {
    content: ""; position: fixed; left: -50%; right: -50%; bottom: -8vh; height: 48vh;
    z-index: 0; pointer-events: none;
    background-image: linear-gradient($grid 2px, transparent 2px),
                      linear-gradient(90deg, $grid 2px, transparent 2px);
    background-size: 64px 64px;
    transform: perspective(320px) rotateX(62deg); transform-origin: bottom center;
    -webkit-mask-image: linear-gradient(to top, #000 0%, transparent 85%);
            mask-image: linear-gradient(to top, #000 0%, transparent 85%);
    animation: lantai 2.2s linear infinite;
}
@keyframes lantai { to { background-position: 0 64px; } }
[data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"], .main {
    background: transparent !important; position: relative; z-index: 1;
}
[data-testid="stHeader"] { backdrop-filter: blur(8px); }
.block-container { padding-top: 2.2rem; }

/* sprite yang melayang pelan di latar */
.vg-latar img {
    position: fixed; bottom: -60px; z-index: -1; pointer-events: none; opacity: .22;
    image-rendering: pixelated; animation: naik linear infinite;
}
@keyframes naik {
    from { transform: translateY(0) rotate(0deg); }
    to   { transform: translateY(-120vh) rotate(360deg); }
}

/* ── Tipografi ── */
.stApp, .stApp p, .stApp label, .stApp li, .stApp h2, .stApp h3, .stTabs button,
[data-testid="stMetricLabel"] { font-family: 'Chakra Petch', 'Segoe UI', sans-serif; }
.stApp p, .stApp label, .stApp li, .stApp h2, .stApp h3 { color: $teks; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p,
.stApp small { color: $teks2 !important; }
.stApp code { background: $kaca_kuat; color: $aksen2; border-radius: 0; padding: 1px 6px; }
.stApp strong { color: $teks; }

/* ── Hero ── */
.hero {
    display: flex; flex-wrap: wrap; align-items: center; gap: 22px;
    background: $kaca; border: 3px solid $aksen; border-radius: 6px;
    padding: 26px 30px; margin-bottom: 26px;
    backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    box-shadow: 8px 8px 0 $keras, 0 0 34px $glow, inset 0 0 40px $glow;
}
.hero .isi { flex: 1 1 440px; }
.hero h1 {
    margin: 0 0 12px 0; padding: 0; font-family: 'Press Start 2P', monospace;
    font-size: clamp(1rem, 2.1vw, 1.5rem); line-height: 1.65; color: $teks;
    text-shadow: 3px 3px 0 $keras, 0 0 18px $glow;
}
.hero p { color: $teks2; font-size: 1.08rem; margin: 0; }
.hero p b { color: $aksen2; }
.panggung {
    flex: 0 1 300px; display: flex; align-items: flex-end; justify-content: center; gap: 14px;
    padding: 18px 10px 10px; min-height: 120px;
    border-bottom: 4px solid $aksen2; background: linear-gradient(0deg, $kaca_kuat, transparent);
}
.sprite {
    image-rendering: pixelated; cursor: pointer; user-select: none;
    filter: drop-shadow(3px 3px 0 $keras) drop-shadow(0 0 8px $glow);
    animation: melompat 2.4s ease-in-out infinite;
}
.sprite.koin { animation: putar 1.1s steps(6) infinite; }
.sprite:hover { filter: drop-shadow(3px 3px 0 $keras) drop-shadow(0 0 16px $aksen); }
.sprite.lompat { animation: lompatbesar .6s cubic-bezier(.3,1.6,.5,1); }
@keyframes melompat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }
@keyframes putar { 0%,100% { transform: scaleX(1); } 50% { transform: scaleX(.15); } }
@keyframes lompatbesar {
    0%   { transform: translateY(0) rotate(0) scale(1); }
    40%  { transform: translateY(-46px) rotate(-14deg) scale(1.25); }
    100% { transform: translateY(0) rotate(0) scale(1); }
}

/* ── Kartu piksel: sudut tajam, bayangan keras, terasa "ditekan" saat diklik ── */
[data-testid="stMetric"], [data-testid="stExpander"] details, [data-testid="stAlert"],
[data-testid="stDataFrame"], [data-testid="stImage"] {
    background: $kaca !important; border: 2px solid $garis !important; border-radius: 4px !important;
    backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    box-shadow: 5px 5px 0 $keras;
}
[data-testid="stMetric"] {
    padding: 16px 18px; cursor: pointer; position: relative; overflow: hidden;
    transition: transform .12s steps(2), box-shadow .12s steps(2), border-color .2s;
}
[data-testid="stMetric"]::after {                     /* kilatan cahaya lewat saat hover */
    content: ""; position: absolute; top: 0; left: -60%; width: 40%; height: 100%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.22), transparent);
    transform: skewX(-20deg); pointer-events: none;
}
[data-testid="stMetric"]:hover::after { animation: kilat .7s ease; }
@keyframes kilat { to { left: 130%; } }
[data-testid="stMetric"]:hover {
    transform: translate(-3px, -3px); border-color: $aksen !important;
    box-shadow: 8px 8px 0 $keras, 0 0 24px $glow;
}
[data-testid="stMetric"]:active { transform: translate(4px, 4px); box-shadow: 1px 1px 0 $keras; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
    color: $teks2 !important; font-weight: 600;
}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] div {
    font-family: 'Press Start 2P', monospace !important; font-size: clamp(.8rem, 1.25vw, 1.12rem) !important;
    line-height: 1.6; background: linear-gradient(90deg, $aksen, $aksen2);
    -webkit-background-clip: text; background-clip: text; color: transparent !important;
}

/* Grafik = "layar" game: bingkai neon, gambar grafik sendiri tidak diubah */
[data-testid="stImage"] { padding: 12px; border: 3px solid $aksen2 !important;
    box-shadow: 6px 6px 0 $keras, 0 0 26px $glow; transition: box-shadow .3s; }
[data-testid="stImage"]:hover { box-shadow: 6px 6px 0 $keras, 0 0 40px $aksen; }
[data-testid="stImage"] img { border-radius: 2px; }

[data-testid="stExpander"] details summary p { font-weight: 700; }
[data-testid="stExpander"] details { overflow: hidden; }
[data-testid="stDataFrame"] { padding: 6px; }

/* ── Sidebar = menu pause ── */
[data-testid="stSidebar"] {
    background: $menu !important; border-right: 3px solid $aksen;
    box-shadow: 0 0 30px $glow;
}
[data-testid="stSidebar"] > div:first-child { background: transparent !important; }
[data-testid="stSidebar"] h2 {
    font-family: 'Press Start 2P', monospace !important; font-size: .85rem !important;
    color: $aksen2 !important; text-shadow: 2px 2px 0 $keras;
}

/* ── Tab = tombol pilih level ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px; padding: 8px; border-radius: 4px; flex-wrap: wrap;
    background: $kaca; border: 2px solid $garis; box-shadow: 5px 5px 0 $keras;
}
.stTabs [data-baseweb="tab"] {
    height: auto; padding: 8px 14px; border-radius: 2px; background: transparent;
    border: 2px solid transparent; transition: transform .1s steps(2);
}
.stTabs [data-baseweb="tab"] p { color: $teks2; font-weight: 700; }
.stTabs [data-baseweb="tab"]:hover { background: $kaca_kuat; border-color: $garis; transform: translateY(-2px); }
.stTabs [data-baseweb="tab"]:active { transform: translateY(2px); }
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, $aksen, $aksen2) !important;
    box-shadow: 4px 4px 0 $keras, 0 0 18px $glow;
}
.stTabs [aria-selected="true"] p { color: $teks_aksen !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stTabs [data-baseweb="tab-panel"] { animation: muncul .35s steps(5); }
@keyframes muncul { from { opacity: 0; transform: translateY(10px); } }

/* ── Input ── */
[data-baseweb="select"] > div {
    background: $kaca_kuat !important; border: 2px solid $garis !important; border-radius: 2px !important;
    color: $teks !important;
}
[data-baseweb="select"] svg { fill: $teks2; }
[data-baseweb="popover"] ul, [data-baseweb="menu"] { background: $menu !important; border-radius: 2px; }
[data-baseweb="popover"] li, [data-baseweb="popover"] li div { color: $teks !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {
    background: $kaca_kuat !important;
}
[data-testid="stSlider"] [role="slider"] {
    background: $aksen !important; border-radius: 0 !important; box-shadow: 3px 3px 0 $keras, 0 0 12px $glow !important;
}
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"],
[data-testid="stSliderTickBarMax"] { color: $teks2 !important; font-family: 'Press Start 2P', monospace; font-size: .6rem; }

/* ── Tombol ── */
.stDownloadButton button, .stButton button {
    background: linear-gradient(90deg, $aksen, $aksen2) !important; color: $teks_aksen !important;
    border: 2px solid $keras !important; border-radius: 2px !important;
    box-shadow: 4px 4px 0 $keras; transition: transform .08s steps(2), box-shadow .08s steps(2);
}
.stDownloadButton button p, .stButton button p {
    color: $teks_aksen !important; font-family: 'Press Start 2P', monospace; font-size: .62rem;
}
.stDownloadButton button:hover, .stButton button:hover { transform: translate(-2px,-2px); box-shadow: 6px 6px 0 $keras, 0 0 16px $glow; }
.stDownloadButton button:active, .stButton button:active { transform: translate(3px,3px); box-shadow: 1px 1px 0 $keras; }

hr { border-color: $garis !important; }

/* ── Efek klik (dibuat oleh JavaScript) ── */
.vg-partikel {
    position: fixed; z-index: 99999; pointer-events: none; transform: translate(-50%, -50%);
    animation: pecah .7s steps(8) forwards;
}
@keyframes pecah { to { transform: translate(calc(-50% + var(--dx)), calc(-50% + var(--dy))); opacity: 0; } }
.vg-teks {
    position: fixed; z-index: 99999; pointer-events: none; transform: translate(-50%, -110%);
    font-family: 'Press Start 2P', monospace; font-size: 12px; text-shadow: 2px 2px 0 $keras;
    animation: naikteks .9s ease-out forwards; white-space: nowrap;
}
@keyframes naikteks { to { transform: translate(-50%, -280%); opacity: 0; } }
.vg-toast {
    position: fixed; bottom: 24px; right: 24px; z-index: 99995; display: flex; gap: 12px;
    align-items: center; padding: 12px 16px; max-width: 340px;
    background: $menu; color: $teks; border: 2px solid $aksen2;
    box-shadow: 5px 5px 0 $keras, 0 0 24px $glow; font-family: 'Chakra Petch', sans-serif;
    animation: masuk .35s steps(5);
}
.vg-toast small {
    display: block; font-family: 'Press Start 2P', monospace; font-size: 8px; color: $aksen2; margin-bottom: 6px;
}
.vg-toast .ikon { font-size: 28px; }
.vg-toast.keluar { animation: keluar .5s steps(5) forwards; }
@keyframes masuk { from { transform: translateX(130%); } }
@keyframes keluar { to { transform: translateX(130%); opacity: 0; } }

@media (prefers-reduced-motion: reduce) {
    .stApp::before, .stApp::after, .vg-latar img, .sprite,
    .stTabs [data-baseweb="tab-panel"] { animation: none !important; }
}
</style>
""")


def pasang_tema(nama):
    """CSS tema + sprite piksel melayang di latar belakang."""
    t = TEMA[nama]
    latar = [(_sprite(STIK, t, 3), 6, 0, 38), (_sprite(KOIN, t, 4), 18, 9, 30),
             (_sprite(HATI, t, 4), 31, 4, 44), (_sprite(BINTANG, t, 4), 47, 14, 34),
             (_sprite(KASET, t, 4), 62, 2, 40), (_sprite(KOIN, t, 3), 74, 20, 28),
             (_sprite(BINTANG, t, 3), 86, 7, 36), (_sprite(HATI, t, 3), 94, 16, 42)]
    img = "".join(f'<img src="{src}" style="left:{kiri}%;animation-duration:{durasi}s;'
                  f'animation-delay:-{tunda}s" alt="">' for src, kiri, tunda, durasi in latar)
    st.markdown(CSS.substitute(t) + f'<div class="vg-latar">{img}</div>', unsafe_allow_html=True)


def hero(nama, judul, isi):
    """Kartu pembuka; sprite di kanan bisa diklik (melompat)."""
    t = TEMA[nama]
    sprite = [(_sprite(HATI, t, 5), "", 0), (_sprite(STIK, t, 7), "", .3),
              (_sprite(KOIN, t, 6), "koin", 0), (_sprite(BINTANG, t, 5), "", .6)]
    gambar = "".join(f'<img class="sprite {kelas}" src="{src}" style="animation-delay:{tunda}s" '
                     f'alt="sprite piksel" title="Klik aku!">' for src, kelas, tunda in sprite)
    st.markdown(
        f'<div class="hero"><div class="isi">'
        f"<h1>{judul}</h1><p>{isi}</p></div>"
        f'<div class="panggung">{gambar}</div></div>',
        unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Efek klik. JavaScript ini dipasang SEKALI ke halaman utama Streamlit (bukan ke
# iframe komponen), jadi tetap hidup walau Streamlit menjalankan ulang skrip.
# ──────────────────────────────────────────────────────────────────────────────
_JS_INTI = r"""
(function () {
  if (window.__vgArcade2) return; window.__vgArcade2 = true;
  var D = document;
  var hemat = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function simpan(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function ambil(k, b) { try { var v = sessionStorage.getItem(k); return v === null ? b : v; } catch (e) { return b; } }
  function warna() {
    var cs = getComputedStyle(D.documentElement);
    return [cs.getPropertyValue('--aksen').trim() || '#ff3dcb',
            cs.getPropertyValue('--aksen2').trim() || '#2de2e6', '#FFD23F', '#FFFFFF'];
  }

  /* ledakan piksel + teks melayang */
  var KATA = ['+10', 'NICE!', 'COMBO!', '+1 UP', 'GG!', 'CRIT!', 'WOW!'];
  function ledak(x, y, teks) {
    if (!window.__vgEfek) return;
    var w = warna(), n = hemat ? 0 : 14;
    for (var i = 0; i < n; i++) {
      var p = D.createElement('div'); p.className = 'vg-partikel';
      var s = 4 + 2 * Math.floor(Math.random() * 3);
      p.style.width = s + 'px'; p.style.height = s + 'px';
      p.style.left = x + 'px'; p.style.top = y + 'px'; p.style.background = w[i % w.length];
      var a = Math.random() * Math.PI * 2, r = 36 + Math.random() * 64;
      p.style.setProperty('--dx', (Math.cos(a) * r) + 'px');
      p.style.setProperty('--dy', (Math.sin(a) * r) + 'px');
      D.body.appendChild(p);
      setTimeout(function (el) { return function () { el.remove(); }; }(p), 750);
    }
    var t = D.createElement('div'); t.className = 'vg-teks';
    t.textContent = teks || KATA[Math.floor(Math.random() * KATA.length)];
    t.style.left = x + 'px'; t.style.top = y + 'px'; t.style.color = w[Math.floor(Math.random() * 2)];
    D.body.appendChild(t); setTimeout(function () { t.remove(); }, 950);
  }

  /* toast "pencapaian terbuka" */
  var sudah = {}; try { sudah = JSON.parse(ambil('vgCapai', '{}')); } catch (e) {}
  function capai(judul, selalu) {
    if (!window.__vgEfek) return false;
    if (!selalu) { if (sudah[judul]) return false; sudah[judul] = 1; simpan('vgCapai', JSON.stringify(sudah)); }
    var el = D.createElement('div'); el.className = 'vg-toast';
    el.innerHTML = '<div class="ikon">&#127942;</div><div><small>PENCAPAIAN TERBUKA</small><b></b></div>';
    el.querySelector('b').textContent = judul;
    D.body.appendChild(el);
    setTimeout(function () { el.classList.add('keluar'); }, 2600);
    setTimeout(function () { el.remove(); }, 3200);
    return true;
  }

  D.addEventListener('click', function (e) {
    if (!e.target || !e.target.closest) return;
    var x = e.clientX, y = e.clientY;
    var sp = e.target.closest('.sprite');
    if (sp) {
      sp.classList.remove('lompat'); void sp.offsetWidth; sp.classList.add('lompat');
      sp.addEventListener('animationend', function () { sp.classList.remove('lompat'); }, { once: true });
      ledak(x, y, '+50');
      capai('Pemain iseng: menemukan sprite yang bisa diklik');
      return;
    }
    var tab = e.target.closest('[data-baseweb="tab"]');
    if (tab) {
      var nama = (tab.innerText || '').trim();
      ledak(x, y);
      capai('Penjelajah: membuka ' + nama);
      return;
    }
    if (e.target.closest('[data-testid="stMetric"]')) { ledak(x, y, '+25'); return; }
    if (e.target.closest('[data-testid="stImage"]')) { ledak(x, y, 'ZOOM!'); return; }
    ledak(x, y);
  }, true);

  /* rahasia: tekan tombol panah atas-atas-bawah-bawah-kiri-kanan-kiri-kanan lalu B A */
  var urutan = ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a'], pos = 0;
  D.addEventListener('keydown', function (e) {
    var k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    pos = (k === urutan[pos]) ? pos + 1 : (k === urutan[0] ? 1 : 0);
    if (pos === urutan.length) {
      pos = 0;
      for (var i = 0; i < 12; i++) {
        (function (j) { setTimeout(function () {
          ledak(Math.random() * innerWidth, Math.random() * innerHeight * 0.8, j % 3 ? null : '+1000');
        }, j * 90); })(i);
      }
      capai('Kode rahasia ditemukan! +1000', true);
    }
  });
})();
"""


def pasang_efek(efek=True):
    """Pasang efek klik ke halaman utama lewat iframe komponen berukuran 0."""
    kode = f"""
<script>
(function () {{
  var P = window.parent;
  P.__vgSuara = false;                                   /* matikan suara versi lama */
  P.__vgEfek = {str(efek).lower()};
  var hud = P.document.getElementById('vg-hud');         /* hapus kotak skor versi lama */
  if (hud) hud.remove();
  if (!P.document.getElementById('vg-inti-2')) {{
    var s = P.document.createElement('script');
    s.id = 'vg-inti-2';
    s.textContent = {json.dumps(_JS_INTI)};
    P.document.head.appendChild(s);
  }}
}})();
</script>"""
    components.html(kode, height=0)
