"""
05 · Dashboard Interaktif (Streamlit) — Video Game Sales

Sumber data dashboard:
  - eksplorasi/tabel_ringkasan_eksplorasi.xlsx  (hasil 02_eksplorasi.py)
  - grafik/*.png                                 (hasil 03_grafik_final.py dan 04_panel_ringkasan.py)
  - eksplorasi/grafik_kasar/*.png                (hasil 02_eksplorasi.py)

Cara menjalankan di VS Code (terminal, dari folder proyek):
    python -m streamlit run skrip/05_dashboard.py
atau cukup klik ▶ Run Python File: skrip ini akan menyalakan Streamlit sendiri.
Dashboard terbuka di browser (http://localhost:8501). Hentikan dengan Ctrl+C di terminal.

Grafik interaktif di sini memakai gaya yang sama dengan grafik final (REF1 = Wilke, 2019;
REF2 = Knaflic, 2015): warna hemat (satu sorotan, sisanya abu-abu), label langsung
pengganti legenda, sumbu-y garis dimulai dari nol, batang diurutkan, dan judul berupa pesan.
"""
import sys
from pathlib import Path

try:
    import streamlit as st
except ImportError:
    sys.exit("Streamlit belum terpasang. Jalankan di terminal:\n"
             "    python -m pip install streamlit\nlalu ulangi perintah ini.")


def _di_dalam_streamlit():
    try:
        from streamlit import runtime
        return runtime.exists()
    except Exception:
        return False


# Klik ▶ Run Python File di VS Code → nyalakan server Streamlit otomatis.
# Streamlit dijalankan di proses yang sama (bukan subprocess), karena tombol ▶ Run VS Code
# membungkus subprocess dengan debugger sehingga muncul "No module named streamlit".
if __name__ == "__main__" and not _di_dalam_streamlit():
    from streamlit.web import cli as stcli
    # headless=false → Streamlit otomatis membuka dashboard di browser begitu server siap
    sys.argv = ["streamlit", "run", str(Path(__file__).resolve()),
                "--server.headless", "false", "--browser.gatherUsageStats", "false"]
    sys.exit(stcli.main())

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# ──────────────────────────────────────────────────────────────────────────────
# Lokasi berkas
# ──────────────────────────────────────────────────────────────────────────────
def cari_akar():
    """Folder proyek = folder yang berisi data_mentah/, dicari dari lokasi skrip ke atas."""
    awal = Path(__file__).resolve().parent
    for p in [awal, *awal.parents, Path.cwd(), *Path.cwd().parents]:
        if (p / "data_mentah").exists():
            return p
    return None


AKAR = cari_akar()
EXCEL = AKAR / "eksplorasi" / "tabel_ringkasan_eksplorasi.xlsx" if AKAR else None
FOLDER_GRAFIK = AKAR / "grafik" if AKAR else None
FOLDER_KASAR = AKAR / "eksplorasi" / "grafik_kasar" if AKAR else None

# ──────────────────────────────────────────────────────────────────────────────
# Gaya grafik — sama dengan 03_grafik_final.py
# ──────────────────────────────────────────────────────────────────────────────
BIRU, MERAH, ABU, ABU_MUDA = "#1F5FA8", "#C4462E", "#8C8C8C", "#D4D4D4"
TEKS, TEKS_2 = "#222222", "#5A5A5A"
WILAYAH = ["Amerika Utara", "Eropa", "Jepang", "Wilayah lain"]
WARNA_WILAYAH = {"Amerika Utara": BIRU, "Eropa": ABU_MUDA, "Jepang": MERAH, "Wilayah lain": ABU}
WARNA_LABEL = {"Amerika Utara": BIRU, "Eropa": TEKS_2, "Jepang": MERAH, "Wilayah lain": TEKS_2}
SUMBER = "Sumber: diolah penulis dari Video Game Sales (Smith, 2016; Kaggle, data VGChartz)"
LEBAR = 7.6

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10.5,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.labelsize": 10, "axes.labelcolor": TEKS_2, "axes.edgecolor": ABU,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "grid.color": "#E9E9E9", "grid.linewidth": 0.8,
    "xtick.color": TEKS_2, "ytick.color": TEKS_2, "text.color": TEKS,
    "figure.dpi": 110, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def angka_id(x, desimal=0):
    """Format angka gaya Indonesia: 1.234,5"""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def judul(ax, utama, sub=None):
    """Judul = kalimat pesan (REF2 Bab 4); subjudul = apa yang diukur dan satuannya."""
    ax.set_title(utama, loc="left", pad=24 if sub else 10, fontsize=13, fontweight="bold", color=TEKS)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9.5, color=TEKS_2, va="bottom", ha="left")


def tanpa_sumbu_x(ax):
    """Batang sudah berlabel angka → sumbu-x dan kisi dihapus (REF2 Bab 3)."""
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def sumber(fig, tambahan=""):
    fig.text(0.01, -0.02, SUMBER + tambahan, fontsize=8, color=TEKS_2, ha="left", va="top", wrap=True)


def tampilkan(fig):
    st.pyplot(fig)                       # grafik otomatis selebar kolom
    plt.close(fig)


# Streamlit ≥ 1.50 memakai width="stretch"; versi lama memakai use_container_width=True.
try:
    _VERSI = tuple(int(x) for x in st.__version__.split(".")[:2])
except Exception:
    _VERSI = (1, 0)
PENUH = {"width": "stretch"} if _VERSI >= (1, 50) else {"use_container_width": True}


# ──────────────────────────────────────────────────────────────────────────────
# Baca Excel (kolom nilai saja; porsi dihitung ulang di sini karena kolom rumus
# dari openpyxl baru berisi angka setelah berkas dibuka dan disimpan di Excel)
# ──────────────────────────────────────────────────────────────────────────────
def _baris_data(tabel, kolom_angka):
    """Ambil baris isi tabel saja: buang baris Total dan catatan di bawah tabel."""
    angka = pd.to_numeric(tabel[kolom_angka], errors="coerce")
    return tabel[angka.notna()].copy()


@st.cache_data(show_spinner="Membaca tabel Excel…")
def baca_excel(jalur, waktu_ubah):           # waktu_ubah → cache diperbarui bila Excel berubah
    s = pd.read_excel(jalur, sheet_name=None, header=4)
    data = {}

    w = s["Wilayah"]
    w = w[w["Kode kolom"].isin(["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"])].copy()
    w["Porsi (%)"] = w["Penjualan (juta copy)"] / w["Penjualan (juta copy)"].sum() * 100
    data["wilayah"] = w[["Wilayah", "Penjualan (juta copy)", "Porsi (%)"]].reset_index(drop=True)

    g = _baris_data(s["Genre"], "Peringkat")
    g["Rata-rata per judul (juta copy)"] = g["Total penjualan (juta copy)"] / g["Jumlah judul"]
    g["Porsi penjualan (%)"] = g["Total penjualan (juta copy)"] / g["Total penjualan (juta copy)"].sum() * 100
    data["genre"] = g.reset_index(drop=True)
    total_baris = s["Genre"][s["Genre"]["Genre (Indonesia)"] == "Total"]
    data["median_semua"] = float(total_baris["Median per judul (juta copy)"].iloc[0])

    p = _baris_data(s["Platform"], "Peringkat")
    p = p.drop(columns=[c for c in p.columns if c.startswith("Porsi")])     # kolom rumus → dihitung ulang
    kol = [f"{nama} (juta copy)" for nama in WILAYAH]
    for nama, k in zip(WILAYAH, kol):
        p[f"Porsi {nama} (%)"] = p[k] / p[kol].sum(axis=1).replace(0, np.nan) * 100
    data["platform"] = p.fillna({f"Porsi {nama} (%)": 0 for nama in WILAYAH}).reset_index(drop=True)

    t = _baris_data(s["Tahun"], "Tahun")
    t["Tahun"] = t["Tahun"].astype(int)
    t["Perubahan dari tahun sebelumnya (%)"] = t["Total penjualan (juta copy)"].pct_change() * 100
    data["tahun"] = t.reset_index(drop=True)

    gw = _baris_data(s["Genre x Wilayah"], "Amerika Utara (juta copy)")
    gw = gw.drop(columns=[c for c in gw.columns if c.startswith("Porsi")])
    for nama in WILAYAH:
        gw[f"Porsi {nama} (%)"] = gw[f"{nama} (juta copy)"] / gw[f"{nama} (juta copy)"].sum() * 100
    data["genre_wilayah"] = gw.reset_index(drop=True)

    ci = _baris_data(s["Median CI95 Genre"], "Jumlah judul (n)")
    ci["Lebar interval"] = ci["Batas atas 95%"] - ci["Batas bawah 95%"]
    data["ci"] = ci.reset_index(drop=True)

    data["mentah"] = {k: v.dropna(how="all") for k, v in s.items()}
    return data


# ──────────────────────────────────────────────────────────────────────────────
# Grafik interaktif (gaya sama dengan grafik final)
# ──────────────────────────────────────────────────────────────────────────────
def grafik_tren(t, awal, akhir):
    d = t[(t["Tahun"] >= awal) & (t["Tahun"] <= akhir)]
    x, y = d["Tahun"].to_numpy(), d["Total penjualan (juta copy)"].to_numpy()
    lengkap = x <= 2015
    fig, ax = plt.subplots(figsize=(LEBAR, 4.2))
    ax.plot(x[lengkap], y[lengkap], color=BIRU, lw=2.4, solid_capstyle="round")
    if akhir == 2016 and awal < 2016:                       # 2016 belum lengkap → putus-putus abu-abu
        ax.plot(x[-2:], y[-2:], color=ABU, lw=2, ls=(0, (3, 2)))
        ax.text(2016.3, y[-1], "2016:\nbelum\nlengkap", fontsize=8.5, color=ABU, va="bottom")
    i = int(np.argmax(np.where(lengkap, y, -1))) if lengkap.any() else int(np.argmax(y))
    ax.scatter([x[i]], [y[i]], s=46, color=BIRU, zorder=5, edgecolor="white", lw=1.5)
    ax.annotate(f"Puncak {x[i]}\n{angka_id(y[i], 1)} juta copy", xy=(x[i], y[i]),
                xytext=(0.04, 0.9), textcoords="axes fraction", fontsize=10, fontweight="bold",
                va="top", arrowprops=dict(arrowstyle="-", color=TEKS_2, lw=0.8))
    ax.set_ylim(0, max(y.max() * 1.15, 10))                 # selalu mulai dari nol (REF1 Bab 17)
    ax.set_xlim(awal - 0.5, akhir + (3 if akhir == 2016 else 0.5))
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Tahun rilis", loc="left")
    ax.set_ylabel("Juta copy terjual", loc="top")
    akhir_lengkap = min(akhir, 2015)
    if akhir_lengkap > x[i]:
        nilai_akhir = d.loc[d["Tahun"] == akhir_lengkap, "Total penjualan (juta copy)"].iloc[0]
        pesan = f"Penjualan game memuncak pada {x[i]}, lalu turun {angka_id((1 - nilai_akhir / y[i]) * 100)}% sampai {akhir_lengkap}"
    else:
        pesan = f"Penjualan game cenderung naik hingga {x[i]}"
    judul(ax, pesan, f"Total penjualan global per tahun rilis (juta copy), {awal}–{akhir}")
    sumber(fig, ". Penjualan fisik saja; data 2016 belum lengkap.")
    return fig


def grafik_genre(g, gw, wilayah, sorot):
    if wilayah == "Global":
        d = g[["Genre (Indonesia)", "Total penjualan (juta copy)"]].rename(
            columns={"Total penjualan (juta copy)": "nilai"})
    else:
        d = gw[["Genre (Indonesia)", f"{wilayah} (juta copy)"]].rename(columns={f"{wilayah} (juta copy)": "nilai"})
    d = d.sort_values("nilai").reset_index(drop=True)
    d["persen"] = d["nilai"] / d["nilai"].sum() * 100
    warna_sorot = MERAH if wilayah == "Jepang" else BIRU
    fig, ax = plt.subplots(figsize=(LEBAR, 4.6))
    warna = [warna_sorot if gen == sorot else ABU_MUDA for gen in d["Genre (Indonesia)"]]
    ax.barh(range(len(d)), d["nilai"], color=warna, height=0.72)
    for i, r in d.iterrows():
        tebal = r["Genre (Indonesia)"] == sorot
        teks = f"{angka_id(r.nilai)} juta ({angka_id(r.persen, 1)}%)" if tebal else angka_id(r.nilai)
        ax.text(r.nilai + d["nilai"].max() * 0.012, i, teks, va="center", fontsize=9.5,
                color=TEKS if tebal else TEKS_2, fontweight="bold" if tebal else "normal")
    ax.set_yticks(range(len(d)), d["Genre (Indonesia)"])
    for lbl in ax.get_yticklabels():
        if lbl.get_text() == sorot:
            lbl.set_fontweight("bold"); lbl.set_color(TEKS)
    ax.set_xlim(0, d["nilai"].max() * 1.38)
    tanpa_sumbu_x(ax)
    teratas = d.iloc[-1]
    tempat = "dunia" if wilayah == "Global" else f"di {wilayah}"
    if sorot == teratas["Genre (Indonesia)"]:
        pesan = f"{sorot} adalah genre terlaris {tempat} ({angka_id(teratas.persen)}% penjualan)"
    else:
        r = d[d["Genre (Indonesia)"] == sorot].iloc[0]
        peringkat = len(d) - int(d.index[d["Genre (Indonesia)"] == sorot][0])
        pesan = f"{sorot} berada di peringkat {peringkat} {tempat} ({angka_id(r.persen, 1)}% penjualan)"
    judul(ax, pesan, f"Total penjualan per genre, {'global' if wilayah == 'Global' else wilayah} (juta copy)")
    sumber(fig)
    return fig


def grafik_platform(p, n, urut):
    """Batang bertumpuk n platform terlaris; bisa diurutkan ulang menurut porsi satu wilayah."""
    d = p.head(n)                                            # selalu n platform dengan penjualan terbesar
    if urut != "Total penjualan":
        d = d.sort_values(f"Porsi {urut} (%)", ascending=False)
    d = d.iloc[::-1].reset_index(drop=True)
    kol = [f"{nama} (juta copy)" for nama in WILAYAH]
    fig, ax = plt.subplots(figsize=(LEBAR, 0.62 * n + 1.8))
    kiri = np.zeros(len(d))
    batas_label = d["Total global (juta copy)"].max() * 0.055
    for nama, k in zip(WILAYAH, kol):
        ax.barh(range(len(d)), d[k], left=kiri, color=WARNA_WILAYAH[nama], height=0.66, edgecolor="white", lw=2)
        for i, (v, pr) in enumerate(zip(d[k], d[f"Porsi {nama} (%)"])):
            if v >= batas_label:
                ax.text(kiri[i] + v / 2, i, f"{pr:.0f}%", ha="center", va="center", fontsize=8.8, fontweight="bold",
                        color="white" if nama in ("Amerika Utara", "Jepang") else TEKS)
        kiri += d[k].to_numpy()
    # keterangan wilayah satu baris di atas batang, urutannya sama dengan urutan segmen (REF1 Bab 20)
    x = 0.0
    for nama in WILAYAH:
        ax.annotate("■", (x, 1), xycoords="axes fraction", xytext=(0, 2), textcoords="offset points",
                    color=WARNA_WILAYAH[nama], fontsize=11, va="bottom")
        ax.annotate(nama, (x + 0.03, 1), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points",
                    color=WARNA_LABEL[nama], fontsize=9, fontweight="bold", va="bottom")
        x += 0.05 + len(nama) * 0.0125
    for i, t in enumerate(d["Total global (juta copy)"]):
        ax.text(t + d["Total global (juta copy)"].max() * 0.012, i, f"{angka_id(t)} juta", va="center",
                fontsize=9.5, color=TEKS)
    ax.set_yticks(range(len(d)), d["Nama platform"])
    ax.set_xlim(0, d["Total global (juta copy)"].max() * 1.18)
    ax.set_ylim(-0.55, len(d) - 0.2)
    tanpa_sumbu_x(ax)
    if urut == "Total penjualan":
        jumlah_au = int((d["Porsi Amerika Utara (%)"] >= d[[f"Porsi {w} (%)" for w in WILAYAH]].max(axis=1)).sum())
        pesan = f"Amerika Utara pasar terbesar di {jumlah_au} dari {n} platform terlaris"
    else:
        r = d.iloc[-1]
        pesan = (f"Dari {n} platform terlaris, porsi {urut} terbesar ada di {r['Nama platform']} "
                 f"({angka_id(r[f'Porsi {urut} (%)'])}%)")
    ax.set_title(pesan, loc="left", pad=42, fontsize=13, fontweight="bold", color=TEKS)
    ax.annotate("Penjualan per wilayah (juta copy) · persen = porsi wilayah per platform", (0, 1),
                xycoords="axes fraction", xytext=(0, 22), textcoords="offset points",
                fontsize=9.5, color=TEKS_2, va="bottom")
    sumber(fig, ". Segmen yang terlalu sempit tidak diberi label persen.")
    return fig


def grafik_dumbbell(gw, kiri_wil, kanan_wil):
    a, b = f"Porsi {kiri_wil} (%)", f"Porsi {kanan_wil} (%)"
    d = gw[["Genre (Indonesia)", a, b]].copy()
    d["selisih"] = d[b] - d[a]
    d = d.sort_values("selisih").reset_index(drop=True)
    # warna titik mengikuti arti warna di semua grafik: biru = Amerika Utara, merah = Jepang,
    # abu-abu gelap/sedang = Eropa/wilayah lain; bentuk (bulat vs kotak) membedakan keduanya
    WARNA_TITIK = {"Amerika Utara": BIRU, "Jepang": MERAH, "Eropa": TEKS_2, "Wilayah lain": ABU}
    wa, wb = WARNA_TITIK[kiri_wil], WARNA_TITIK[kanan_wil]
    fig, ax = plt.subplots(figsize=(LEBAR, 5.0))
    for i, r in d.iterrows():
        ax.plot([r[a], r[b]], [i, i], color=ABU_MUDA, lw=3.2, solid_capstyle="round", zorder=1)
    ax.scatter(d[a], range(len(d)), s=95, color=wa, zorder=3, edgecolor="white", lw=1.5, marker="o")
    ax.scatter(d[b], range(len(d)), s=44, color=wb, zorder=4, edgecolor="white", lw=1.5, marker="s")
    for i in (0, len(d) - 1):                                   # label angka hanya di dua ujung pesan
        r = d.loc[i]
        b_kanan = r[b] > r[a]
        ax.text(r[b] + (0.6 if b_kanan else -0.6), i, f"{angka_id(r[b], 1)}%", va="center", color=wb,
                fontsize=9, fontweight="bold", ha="left" if b_kanan else "right")
        ax.text(r[a] + (-0.6 if b_kanan else 0.6), i, f"{angka_id(r[a], 1)}%", va="center", color=wa,
                fontsize=9, fontweight="bold", ha="right" if b_kanan else "left")
    r = d.iloc[-1]
    ax.text(r[a], len(d) - 0.55, kiri_wil, ha="center", va="bottom", color=wa, fontsize=9, fontweight="bold")
    ax.text(r[b], len(d) - 0.55, kanan_wil, ha="center", va="bottom", color=wb, fontsize=9, fontweight="bold")
    ax.set_yticks(range(len(d)), d["Genre (Indonesia)"])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, max(d[a].max(), d[b].max()) * 1.15)
    ax.set_ylim(-0.7, len(d) + 0.25)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("Porsi dari total penjualan wilayahnya (%)", loc="left")
    beda = d.iloc[-1]
    judul(ax, f"Beda terbesar: {beda['Genre (Indonesia)']} {angka_id(beda[b], 1)}% di {kanan_wil}, "
              f"{angka_id(beda[a], 1)}% di {kiri_wil}",
          f"Porsi tiap genre dari total penjualan wilayahnya (%) · bulat = {kiri_wil}, kotak = {kanan_wil}")
    sumber(fig)
    return fig


def grafik_ci(ci, median_semua, sorot):
    d = ci.sort_values(["Median (juta copy)", "Batas bawah 95%"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(LEBAR, 5.2))
    for i, r in d.iterrows():
        on = r["Genre (Indonesia)"] == sorot
        w = BIRU if on else ABU
        ax.plot([r["Batas bawah 95%"], r["Batas atas 95%"]], [i, i], color=w, lw=2.4 if on else 1.6,
                solid_capstyle="butt", zorder=2)
        ax.scatter(r["Median (juta copy)"], i, s=46, color="white", zorder=4, edgecolor=w, lw=1.8)
        ax.text(r["Batas atas 95%"] + 0.006, i, angka_id(r["Median (juta copy)"], 2), va="center", fontsize=9,
                color=TEKS if on else TEKS_2, fontweight="bold" if on else "normal")
    ax.axvline(median_semua, color=TEKS_2, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(median_semua + 0.004, -0.75, f"median semua judul: {angka_id(median_semua, 2)}", fontsize=8.5,
            color=TEKS_2, va="center")
    ax.set_yticks(range(len(d)), [f"{g} · n={angka_id(n)}" for g, n in zip(d["Genre (Indonesia)"], d["Jumlah judul (n)"])])
    for lbl in ax.get_yticklabels():
        if lbl.get_text().startswith(sorot + " ·"):
            lbl.set_fontweight("bold"); lbl.set_color(TEKS)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-1.2, len(d) - 0.4)
    ax.set_xlim(0, d["Batas atas 95%"].max() * 1.15)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("Median penjualan per judul (juta copy)", loc="left")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: angka_id(v, 2)))
    r = d[d["Genre (Indonesia)"] == sorot].iloc[0]
    tumpang = d[(d["Genre (Indonesia)"] != sorot) & (d["Batas atas 95%"] >= r["Batas bawah 95%"])
                & (d["Batas bawah 95%"] <= r["Batas atas 95%"])]
    pesan = (f"Per judul, {sorot}: median {angka_id(r['Median (juta copy)'], 2)} juta copy; "
             + (f"intervalnya bersinggungan dengan {len(tumpang)} genre lain" if len(tumpang)
                else "intervalnya terpisah dari genre lain"))
    judul(ax, pesan, "Bulatan = median satu judul · garis = interval kepercayaan 95% (bootstrap 5.000×)")
    sumber(fig, ". Median dipakai karena sebaran penjualan per judul sangat miring.")
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# Tema tampilan "Arcade" (skrip/tema_arcade.py) — hanya mengubah tampilan dashboard,
# BUKAN isi/warna grafik maupun data Excel. Grafik tetap putih di dalam bingkai "layar".
# ──────────────────────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
import tema_arcade
importlib.reload(tema_arcade)       # selalu pakai versi terbaru tema_arcade.py (Streamlit menyimpan modul lama di memori)
from tema_arcade import TEMA, pasang_tema, hero, pasang_efek

# ──────────────────────────────────────────────────────────────────────────────
# Halaman
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Dashboard Penjualan Video Game", page_icon="🎮", layout="wide")

with st.sidebar:
    st.header("🕹️ Menu")
    nama_tema = st.selectbox("🎨 Tema arcade", list(TEMA), index=0,
                             help="Hanya mengubah warna dashboard; grafik dan data tetap sama.")
    # st.toggle baru ada di Streamlit ≥ 1.23; versi lama pakai checkbox
    efek_on = getattr(st, "toggle", st.checkbox)(
        "✨ Efek klik", value=True, help="Ledakan piksel dan pencapaian saat mengeklik.")
pasang_tema(nama_tema)

if AKAR is None or not EXCEL.exists():
    st.error("Berkas Excel ringkasan belum ada. Jalankan dulu di terminal:\n\n"
             "`python skrip/jalankan_semua.py`")
    st.stop()

data = baca_excel(str(EXCEL), EXCEL.stat().st_mtime)
G, GW, P, T, CI = data["genre"], data["genre_wilayah"], data["platform"], data["tahun"], data["ci"]

hero(nama_tema,
     "Siapa yang menguasai penjualan video game dunia?",
     "Hampir separuh penjualan <b>game fisik</b> terjadi di <b>Amerika Utara</b>, dengan genre <b>Aksi</b> dan "
     "<b>PlayStation 2</b> sebagai penyumbang terbesar, sementara <b>Jepang</b> lebih menyukai <b>RPG</b>.")

# Angka kunci — dihitung dari Excel
total = G["Total penjualan (juta copy)"].sum()
porsi_au = data["wilayah"].set_index("Wilayah").loc["Amerika Utara", "Porsi (%)"]
aksi = G.set_index("Genre (asli)").loc["Action"]
ps2 = P.iloc[0]
rpg_jp = GW.set_index("Genre (Indonesia)")["Porsi Jepang (%)"].filter(like="RPG").iloc[0]
k = st.columns(5)
k[0].metric("🪙 Copy game terjual, 1980–2016", f"{angka_id(total / 1000, 1)} miliar")
k[1].metric("🌎 Penjualan di Amerika Utara", f"{angka_id(porsi_au)}%")
k[2].metric("⚔️ Porsi genre Aksi", f"{angka_id(aksi['Porsi penjualan (%)'])}%")
k[3].metric(f"🎮 Copy terjual di {ps2['Nama platform']}", f"{angka_id(ps2['Total global (juta copy)'] / 1000, 2)} miliar")
k[4].metric("🗾 Penjualan Jepang dari RPG", f"{angka_id(rpg_jp)}%")

with st.sidebar:
    st.header("⚙️ Pengaturan")
    daftar_genre = list(G["Genre (Indonesia)"])
    sorot = st.selectbox("Genre yang disorot", daftar_genre, index=0,
                         help="Dipakai di tab Genre dan Per judul. Genre lain tampil abu-abu.")
    st.divider()
    st.caption(f"Data: `{EXCEL.relative_to(AKAR)}`")
    st.caption("Smith, G. (2016). *Video game sales* [Data set]. Kaggle. Penjualan fisik saja, "
               "dalam juta copy; data 2016 belum lengkap.")
    st.caption("Gaya grafik: Wilke (2019) dan Knaflic (2015).")
    st.divider()
    st.caption("💡 Klik sprite di atas, tab, dan kartu angka untuk memunculkan efek. "
               "Ada juga kode rahasia: ↑ ↑ ↓ ↓ ← → ← → B A")
    pasang_efek(efek=efek_on)   # iframe 0 px; disimpan di sidebar agar tidak memberi celah

tab = st.tabs(["🏆 Ringkasan", "📈 Tren tahunan", "⚔️ Genre", "🎮 Platform", "🌍 Perbandingan wilayah",
               "🎲 Per judul (ketidakpastian)", "🖼️ Grafik final", "📜 Tabel Excel"])

with tab[0]:
    panel = FOLDER_GRAFIK / "panel_ringkasan.png"
    if panel.exists():
        st.image(str(panel), **PENUH)
        pdf = FOLDER_GRAFIK / "panel_ringkasan.pdf"
        if pdf.exists():
            st.download_button("Unduh panel ringkasan (PDF)", pdf.read_bytes(), "panel_ringkasan.pdf",
                               "application/pdf")
    else:
        st.warning("Panel belum ada. Jalankan `python skrip/04_panel_ringkasan.py`.")

with tab[1]:
    awal, akhir = st.slider("Rentang tahun rilis", 1980, 2016, (1980, 2016))
    if akhir - awal < 2:
        st.info("Pilih rentang minimal 3 tahun.")
    else:
        tampilkan(grafik_tren(T, awal, akhir))
        with st.expander("Lihat angkanya"):
            st.dataframe(T[(T["Tahun"] >= awal) & (T["Tahun"] <= akhir)].round(2), hide_index=True,
                         **PENUH)

with tab[2]:
    wil = st.radio("Wilayah", ["Global"] + WILAYAH, horizontal=True)
    tampilkan(grafik_genre(G, GW, wil, sorot))

with tab[3]:
    c1, c2 = st.columns(2)
    n = c1.slider("Jumlah platform", 3, 12, 5)
    urut = c2.selectbox("Urutkan menurut", ["Total penjualan"] + [w for w in WILAYAH])
    tampilkan(grafik_platform(P, n, urut))

with tab[4]:
    c1, c2 = st.columns(2)
    kiri_wil = c1.selectbox("Wilayah pertama (bulat)", WILAYAH, index=0)
    sisa = [w for w in WILAYAH if w != kiri_wil]
    kanan_wil = c2.selectbox("Wilayah kedua (kotak)", sisa, index=sisa.index("Jepang") if "Jepang" in sisa else 0)
    tampilkan(grafik_dumbbell(GW, kiri_wil, kanan_wil))

with tab[5]:
    tampilkan(grafik_ci(CI, data["median_semua"], sorot))
    st.caption("Total terbesar (tab Genre) belum tentu paling laris per judul: total ikut dipengaruhi jumlah judul. "
               "Bila dua interval bersinggungan, selisih keduanya belum pasti.")

with tab[6]:
    final = sorted(FOLDER_GRAFIK.glob("grafik_*.png"))
    if not final:
        st.warning("Grafik final belum ada. Jalankan `python skrip/03_grafik_final.py`.")
    else:
        nama = {f.name: f.stem.replace("grafik_", "Grafik ").replace("_", " ") for f in final}
        pilih = st.selectbox("Pilih grafik", list(nama), format_func=nama.get)
        st.image(str(FOLDER_GRAFIK / pilih), **PENUH)
        st.download_button("Unduh PNG (300 dpi)", (FOLDER_GRAFIK / pilih).read_bytes(), pilih, "image/png")
    kasar = sorted(FOLDER_KASAR.glob("*.png")) if FOLDER_KASAR.exists() else []
    with st.expander(f"Grafik kasar hasil eksplorasi ({len(kasar)})"):
        kolom = st.columns(2)
        for i, f in enumerate(kasar):
            kolom[i % 2].image(str(f), caption=f.name, **PENUH)

with tab[7]:
    nama_sheet = st.selectbox("Sheet", list(data["mentah"]))
    bersih = {"Wilayah": data["wilayah"], "Genre": G, "Platform": P, "Tahun": T,
              "Genre x Wilayah": GW, "Median CI95 Genre": CI}
    st.dataframe(bersih.get(nama_sheet, data["mentah"][nama_sheet]).round(3), hide_index=True,
                 **PENUH)
    st.download_button("Unduh Excel lengkap", EXCEL.read_bytes(), EXCEL.name,
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.caption(SUMBER + ". Dashboard: skrip/05_dashboard.py.")
