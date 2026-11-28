# %% [markdown]
# # 03 · Grafik Final — Video Game Sales
# Pertanyaan utama: **Platform, genre, dan wilayah mana yang paling mendominasi
# penjualan video game dunia?**
#
# | Kode | Jenis | Pertanyaan turunan |
# |---|---|---|
# | G1 (wajib) | Garis | Bagaimana total penjualan global berubah dari tahun ke tahun? |
# | G2 (wajib) | Batang horizontal | Genre apa yang paling banyak terjual? |
# | G3 (wajib) | Batang bertumpuk | Dari wilayah mana penjualan 5 platform teratas berasal? |
# | G4 (pilihan, bonus ketidakpastian) | Titik + interval kepercayaan 80% & 95% | Genre apa yang paling laris *per judul*? |
# | G5 (pilihan) | Dumbbell (titik berpasangan) | Apakah selera genre Jepang berbeda dari Amerika Utara? |
#
# Setiap grafik otomatis diekspor ke `grafik/` sebagai PNG 300 dpi (REF1 Bab 27).
# Panel ringkasan dibuat oleh `04_panel_ringkasan.py`, yang memakai fungsi gambar di berkas ini.
#
# REF1 = Wilke (2019) *Fundamentals of Data Visualization*;
# REF2 = Knaflic (2015) *Storytelling with Data*.
#
# Cara menjalankan di VS Code: ▶ *Run Python File*, atau *Run Cell* per sel.
# Syarat: `01_pembersihan_data.ipynb` sudah dijalankan.

# %%
import sys
from pathlib import Path

import matplotlib as mpl
INTERAKTIF = "ipykernel" in sys.modules      # True bila dijalankan per sel (Interactive Window / Jupyter)
if not INTERAKTIF and "streamlit" not in sys.modules:
    mpl.use("Agg")                            # dijalankan sebagai berkas: grafik langsung disimpan, tanpa jendela
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

try:                                          # terminal Windows lama tidak bisa mencetak ✓ dan →
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def cari_akar():
    """Folder proyek = folder yang berisi data_mentah/, dicari dari lokasi skrip ke atas."""
    awal = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    for p in [awal, *awal.parents, Path.cwd(), *Path.cwd().parents]:
        if (p / "data_mentah").exists():
            return p
    raise FileNotFoundError("Folder proyek tidak ditemukan. Buka folder UAS_Visdat_VideoGameSales di VS Code.")


def tampilkan(tabel):
    """Tampilkan tabel: rapi di Interactive Window, teks biasa di terminal."""
    if INTERAKTIF:
        from IPython.display import display
        display(tabel)
    else:
        print(tabel.to_string() if hasattr(tabel, "to_string") else tabel, end="\n\n")


AKAR = cari_akar()
DATA_BERSIH = AKAR / "data_bersih" / "data_bersih_vgsales.csv"
FOLDER_GRAFIK = AKAR / "grafik"
if not DATA_BERSIH.exists():
    raise FileNotFoundError("Data bersih belum ada. Jalankan dulu skrip/01_pembersihan_data.ipynb.")
print("Folder proyek:", AKAR)

# %% [markdown]
# ## Palet dan gaya grafik (disesuaikan dengan REF1 dan REF2)
# - **Warna hemat dan strategis** (REF2 Bab 4; REF1 Bab 19): hanya dua warna penanda,
#   biru untuk Amerika Utara/sorotan dan merah bata untuk Jepang. Wilayah lain dan
#   batang yang tidak disorot memakai abu-abu agar "mundur ke latar".
# - **Label langsung, bukan legenda** (REF1 Bab 20; REF2 Bab 3).
# - **Teks cukup besar** saat grafik dikecilkan di laporan (REF1 Bab 24): kanvas 7,6 inci
#   sehingga label sumbu tetap ±8 pt ketika dicetak selebar halaman.
# - **Judul sumbu rata kiri-atas** agar pembaca tahu cara membaca sebelum melihat data (REF2 Bab 5).
# - Biru vs merah bata lolos simulasi buta warna (selisih ΔE 19,4; pasangan terlemah
#   dengan abu-abu ΔE 10,3; target ≥ 8).

# %%
import textwrap

BIRU = "#1F5FA8"      # Amerika Utara / sorotan utama
MERAH = "#C4462E"     # Jepang / sorotan kedua
ABU = "#8C8C8C"       # Wilayah lain / netral
ABU_MUDA = "#D4D4D4"  # Eropa / batang yang tidak disorot
TEKS = "#222222"
TEKS_2 = "#5A5A5A"

WARNA_WILAYAH = {"Amerika Utara": BIRU, "Eropa": ABU_MUDA, "Jepang": MERAH, "Wilayah lain": ABU}
KOLOM_WILAYAH = {"NA_Sales": "Amerika Utara", "EU_Sales": "Eropa", "JP_Sales": "Jepang", "Other_Sales": "Wilayah lain"}
SUMBER = "Sumber: diolah penulis dari Video Game Sales (Smith, 2016; Kaggle, data VGChartz)"
LEBAR = 7.6           # lebar kanvas (inci): teks tetap terbaca saat masuk laporan


def angka_id(x, desimal=0):
    """Format angka gaya Indonesia: 1.234,5"""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def format_sumbu(ax, sumbu="x", desimal=0):
    """Angka sumbu bergaya Indonesia (1.000 dan 0,05)."""
    f = FuncFormatter(lambda v, _: angka_id(v, desimal))
    (ax.xaxis if sumbu == "x" else ax.yaxis).set_major_formatter(f)


def pasang_gaya():
    """Gaya dasar: tanpa bingkai atas/kanan, kisi tipis, tanpa efek 3D (REF1 Bab 23, 26; REF2 Bab 3)."""
    mpl.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10.5,
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": 10, "axes.labelcolor": TEKS_2, "axes.edgecolor": ABU,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "grid.color": "#E9E9E9", "grid.linewidth": 0.8,
        "xtick.color": TEKS_2, "ytick.color": TEKS_2, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "text.color": TEKS, "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
        "savefig.facecolor": "white", "legend.frameon": False,
    })


def judul(ax, utama, sub=None):
    """Judul = kalimat pesan (REF2 Bab 4); subjudul = apa yang diukur dan satuannya."""
    ax.set_title(utama, loc="left", pad=24 if sub else 10, fontsize=13, fontweight="bold", color=TEKS)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9.5, color=TEKS_2, va="bottom", ha="left")


def label_sumbu(ax, x=None, y=None):
    """Judul sumbu rata kiri (sumbu-x) dan rata atas (sumbu-y) — REF2 Bab 5."""
    if x:
        ax.set_xlabel(x, loc="left")
    if y:
        ax.set_ylabel(y, loc="top")


def tanpa_sumbu_x(ax):
    """Bila setiap batang sudah diberi label angka, sumbu dan kisi menjadi kekacauan (REF2 Bab 3)."""
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)


def catatan_sumber(fig, teks=SUMBER, y=-0.02):
    fig.text(0.01, y, textwrap.fill(teks, 118), fontsize=8, color=TEKS_2, ha="left", va="top")


def simpan(fig, nama):
    """Ekspor setiap grafik final ke PNG 300 dpi (REF1 Bab 27)."""
    FOLDER_GRAFIK.mkdir(exist_ok=True)
    jalur = FOLDER_GRAFIK / f"{nama}.png"
    fig.savefig(jalur)
    if INTERAKTIF:
        plt.show()
    plt.close(fig)
    print("✓ tersimpan:", jalur.relative_to(AKAR))
    return jalur


# Tampilkan palet proyek (hanya saat berkas ini dijalankan langsung)
if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(7, 1.3))
    for i, (nama, warna) in enumerate(WARNA_WILAYAH.items()):
        ax.add_patch(plt.Rectangle((i, 0), 0.92, 1, color=warna))
        ax.text(i + 0.46, -0.15, f"{nama}\n{warna}", ha="center", va="top", fontsize=9)
    ax.set_xlim(0, 4)
    ax.set_ylim(-1, 1)
    ax.axis("off")
    if INTERAKTIF:
        plt.show()
    plt.close(fig)


# %%
pasang_gaya()
df = pd.read_csv(DATA_BERSIH, dtype={"Year": "Int64"})
WIL = list(KOLOM_WILAYAH)
GENRE_ID = dict(zip(df["Genre"], df["Genre_ID"]))   # label Indonesia dari data bersih
TOTAL = df["Global_Sales"].sum()
print(f"{len(df):,} judul · total {TOTAL:,.2f} juta copy")

# %% [markdown]
# ## G1 · Garis: total penjualan global per tahun (grafik wajib 1)
# **Alasan:** tahun adalah data waktu berurutan, sehingga garis paling tepat untuk tren
# (REF1 Bab 13). Sumbu-y dimulai dari nol agar penurunan tidak dilebih-lebihkan (REF1 Bab 17).
# Arsiran di bawah garis dihapus karena tidak menambah informasi (REF2 Bab 3). Tahun 2016
# digambar putus-putus abu-abu karena datanya belum lengkap.

# %%
per_tahun = (df.dropna(subset=["Year"]).groupby("Year")["Global_Sales"].sum()
             .reindex(range(1980, 2017), fill_value=0))
puncak_th, puncak = int(per_tahun.idxmax()), per_tahun.max()
turun = (per_tahun[2008] - per_tahun[2015]) / per_tahun[2008] * 100
n_tanpa_tahun = int(df["Year"].isna().sum())
print(f"Puncak {puncak_th}: {puncak:.1f} juta; turun {turun:.0f}% sampai 2015")


def gambar_g1(ax, ringkas=False):
    lengkap = per_tahun.loc[:2015]
    ax.plot(lengkap.index, lengkap.values, color=BIRU, lw=2.4, solid_capstyle="round")
    ax.plot([2015, 2016], per_tahun.loc[2015:2016].values, color=ABU, lw=2, ls=(0, (3, 2)))
    ax.scatter([puncak_th], [puncak], s=46, color=BIRU, zorder=5, edgecolor="white", lw=1.5)
    ax.annotate(f"Puncak {puncak_th}\n{angka_id(puncak, 1)} juta copy",
                xy=(puncak_th, puncak), xytext=(puncak_th - 14, puncak - 30),
                fontsize=9.5 if ringkas else 10, color=TEKS, fontweight="bold", va="center",
                arrowprops=dict(arrowstyle="-", color=TEKS_2, lw=0.8))
    ax.text(2010.5, 150 if ringkas else 165, f"Turun {angka_id(turun)}%\n(2008→2015)",
            fontsize=9 if ringkas else 9.5, color=TEKS_2, ha="center")
    ax.text(2016.4, per_tahun[2016] + 8, "2016:\nbelum\nlengkap", fontsize=8.5, color=ABU,
            va="bottom", ha="left")
    ax.set_xlim(1979, 2020)
    ax.set_ylim(0, 760)
    ax.set_xticks(range(1980, 2017, 5) if not ringkas else range(1980, 2017, 10))
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    label_sumbu(ax, x="Tahun rilis", y="Juta copy terjual")


if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(LEBAR, 4.4))
    gambar_g1(ax)
    judul(ax, f"Penjualan game fisik memuncak pada {puncak_th}, lalu turun {angka_id(turun)}%",
          "Total penjualan global per tahun rilis (juta copy), 1980–2016")
    catatan_sumber(fig, SUMBER + f". {n_tanpa_tahun} judul tanpa tahun tidak ditampilkan. "
                   "Data hanya mencatat penjualan fisik; penjualan digital tidak termasuk.")
    simpan(fig, "grafik_01_garis_penjualan_per_tahun")

# %% [markdown]
# ## G2 · Batang: total penjualan global per genre (grafik wajib 2)
# **Alasan:** membandingkan besaran 12 kategori → batang horizontal terurut dari terbesar
# (REF1 Bab 6). Satu warna sorotan, sisanya abu-abu (REF2 Bab 4). Karena setiap batang sudah
# diberi label angka, sumbu-x dan garis kisi dihapus (REF2 Bab 3).

# %%
g2 = (df.groupby("Genre").agg(total=("Global_Sales", "sum"), judul=("Name", "size"))
      .sort_values("total"))
g2["label"] = [f"{GENRE_ID[g]}" for g in g2.index]
g2["persen"] = g2["total"] / TOTAL * 100
if __name__ == "__main__":
    tampilkan(g2.round(2))


# %%
def gambar_g2(ax, ringkas=False):
    warna = [BIRU if g == "Action" else ABU_MUDA for g in g2.index]
    y = np.arange(len(g2))
    ax.barh(y, g2["total"], color=warna, height=0.72)
    for i, (g, r) in enumerate(g2.iterrows()):
        teks = (f"{angka_id(r.total)} juta ({angka_id(r.persen, 1)}%)" if g == "Action"
                else angka_id(r.total))
        ax.text(r.total + 20, i, teks, va="center", fontsize=9 if ringkas else 9.5,
                color=TEKS if g == "Action" else TEKS_2, fontweight="bold" if g == "Action" else "normal")
    lab = (list(g2["label"]) if ringkas
           else [f"{l} · {angka_id(n)} judul" for l, n in zip(g2["label"], g2["judul"])])
    ax.set_yticks(y, lab)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, g2["total"].max() * 1.38)
    ax.spines["left"].set_visible(False)
    tanpa_sumbu_x(ax)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.get_yticklabels()[-1].set_color(TEKS)


if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(LEBAR, 4.6))
    fig.subplots_adjust(bottom=0.03)          # ruang bekas sumbu-x tidak diperlukan lagi
    gambar_g2(ax)
    judul(ax, "Aksi adalah genre terlaris: 1 dari 5 copy game terjual",
          "Total penjualan global per genre (juta copy) · angka di samping genre = jumlah judul")
    catatan_sumber(fig)
    simpan(fig, "grafik_02_batang_penjualan_per_genre")

# %% [markdown]
# ## G3 · Batang bertumpuk: penjualan per wilayah untuk 5 platform teratas (grafik wajib 3)
# **Alasan:** setiap batang menunjukkan total platform sekaligus komposisi wilayahnya
# (REF1 Bab 10–11). Hanya wilayah yang menjadi pesan yang berwarna (Amerika Utara biru,
# Jepang merah bata); Eropa dan wilayah lain abu-abu (REF2 Bab 4). Legenda diganti **label
# langsung** di atas batang teratas, dan setiap segmen diberi persen sebagai pengkodean ganda
# (REF1 Bab 20). Total sudah tertulis di ujung batang, jadi sumbu-x dihapus (REF2 Bab 3).

# %%
top5 = (df.groupby(["Platform", "Platform_Nama"])[WIL + ["Global_Sales"]].sum()
        .sort_values("Global_Sales", ascending=False).head(5).reset_index())
top5_persen = top5[WIL].div(top5[WIL].sum(axis=1), axis=0) * 100
if __name__ == "__main__":
    tampilkan(top5.assign(**{f"%{KOLOM_WILAYAH[w]}": top5_persen[w].round(1) for w in WIL}))


# %%
def gambar_g3(ax, ringkas=False):
    data = top5.iloc[::-1].reset_index(drop=True)
    pers = top5_persen.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(data))
    kiri = np.zeros(len(data))
    atas = len(data) - 1                      # batang teratas (PlayStation 2)
    for w in WIL:
        nama = KOLOM_WILAYAH[w]
        ax.barh(y, data[w], left=kiri, color=WARNA_WILAYAH[nama], height=0.66,
                edgecolor="white", linewidth=2)
        for i, (v, p) in enumerate(zip(data[w], pers[w])):
            if v >= (95 if ringkas else 58):
                warna_teks = "white" if nama in ("Amerika Utara", "Jepang") else TEKS
                ax.text(kiri[i] + v / 2, i, f"{p:.0f}%", ha="center", va="center",
                        fontsize=8.5 if ringkas else 9, color=warna_teks, fontweight="bold")
        # label langsung nama wilayah di atas segmen batang teratas (pengganti legenda)
        ax.text(kiri[atas] + 6, atas + 0.42, nama, ha="left", va="bottom", fontsize=8.5 if ringkas else 9,
                color=MERAH if nama == "Jepang" else (BIRU if nama == "Amerika Utara" else TEKS_2),
                fontweight="bold")
        kiri += data[w].values
    for i, (p, t) in enumerate(zip(data["Platform"], data["Global_Sales"])):
        ax.text(t + 15, i, f"{angka_id(t)} juta", va="center", fontsize=9 if ringkas else 9.5, color=TEKS)
        if not ringkas and p in ("X360", "DS"):
            catatan = "Jepang hanya 1%" if p == "X360" else "porsi Jepang tertinggi (21%)"
            ax.text(t + 15, i - 0.28, catatan, va="center", fontsize=8.8, color=MERAH, fontweight="bold")
    ax.set_yticks(y, data["Platform_Nama"])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 1480)
    ax.set_ylim(-0.55, len(data) - 0.05)
    ax.spines["left"].set_visible(False)
    tanpa_sumbu_x(ax)


if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(LEBAR, 4.2))
    fig.subplots_adjust(bottom=0.04)
    gambar_g3(ax)
    judul(ax, "Amerika Utara pasar terbesar di kelima platform terlaris",
          "Penjualan per wilayah, 5 platform teratas (juta copy) · persen = porsi wilayah per platform")
    catatan_sumber(fig, SUMBER + ". Segmen yang terlalu sempit (Jepang di Xbox 360) tidak diberi label persen.")
    simpan(fig, "grafik_03_batang_bertumpuk_wilayah_5_platform")

# %% [markdown]
# ## G4 · Titik + interval kepercayaan bertingkat: penjualan per judul menurut genre (pilihan, bonus ketidakpastian)
# **Alasan:** G2 menunjukkan total, padahal total dipengaruhi jumlah judul. Untuk "seberapa laris
# satu judul" dipakai **median** karena sebaran penjualan sangat miring. Ketidakpastian median
# dihitung dengan *bootstrap* 5.000 kali dan ditampilkan sebagai **interval bertingkat**
# (*graded error bars*, REF1 Bab 16): garis tebal = 80%, garis tipis = 95%.

# %%
rng = np.random.default_rng(2026)        # benih tetap = hasil sama dengan tabel di skrip 02
baris = []
for g, s in df.groupby("Genre")["Global_Sales"]:
    v = s.to_numpy()
    idx = rng.integers(0, len(v), size=(5000, len(v)))
    med_boot = np.median(v[idx], axis=1)
    baris.append({"Genre": g, "label": GENRE_ID[g], "n": len(v), "median": np.median(v),
                  "ci_bawah": np.percentile(med_boot, 2.5), "ci_atas": np.percentile(med_boot, 97.5),
                  "ci80_bawah": np.percentile(med_boot, 10), "ci80_atas": np.percentile(med_boot, 90)})
g4 = pd.DataFrame(baris).sort_values(["median", "ci_bawah"]).reset_index(drop=True)
MEDIAN_SEMUA = df["Global_Sales"].median()
if __name__ == "__main__":
    tampilkan(g4.round(3))


# %%
def gambar_g4(ax, ringkas=False):
    y = np.arange(len(g4))
    for i, r in g4.iterrows():
        sorot = r.Genre == "Platform"
        w = BIRU if sorot else ABU
        ax.plot([r.ci_bawah, r.ci_atas], [i, i], color=w, lw=1.4, solid_capstyle="butt", zorder=2)
        ax.plot([r.ci80_bawah, r.ci80_atas], [i, i], color=w, lw=5.5, solid_capstyle="butt", zorder=3,
                alpha=1 if sorot else 0.75)
        ax.scatter(r["median"], i, s=46, color="white", zorder=4, edgecolor=w, lw=1.8)
        ax.text(r.ci_atas + 0.006, i, angka_id(r["median"], 2), va="center", fontsize=9,
                color=TEKS if sorot else TEKS_2, fontweight="bold" if sorot else "normal")
    ax.axvline(MEDIAN_SEMUA, color=TEKS_2, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(MEDIAN_SEMUA + 0.004, -0.75, f"median semua judul: {angka_id(MEDIAN_SEMUA, 2)}",
            fontsize=8.5, color=TEKS_2, va="center")
    ax.set_yticks(y, [f"{l} · n={angka_id(n)}" for l, n in zip(g4["label"], g4["n"])])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-1.2, len(g4) + 0.6)
    ax.set_xlim(0, 0.37)
    ax.spines["left"].set_visible(False)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    label_sumbu(ax, x="Median penjualan per judul (juta copy)")
    format_sumbu(ax, "x", 2)
    aksi = g4.index[g4["Genre"] == "Action"][0]
    ax.annotate("Aksi: total terbesar (G2),\nper judul biasa saja", xy=(0.235, aksi),
                xytext=(0.262, aksi - 2.4), fontsize=8.8, color=TEKS_2, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=TEKS_2, lw=0.8))
    pf = g4.index[g4["Genre"] == "Platform"][0]
    ax.text(0.205, pf + 0.62, "bersinggungan dengan Tembak-menembak → belum pasti",
            fontsize=8.3, color=TEKS_2, va="center", ha="left", style="italic")
    for t in ax.get_yticklabels():
        if t.get_text().startswith("Platformer"):
            t.set_fontweight("bold"); t.set_color(TEKS)


if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(LEBAR, 5.3))
    gambar_g4(ax)
    judul(ax, "Per judul, Platformer cenderung paling laris;\nAksi unggul karena judulnya paling banyak",
          "Bulatan = median satu judul · garis tebal = interval 80%, tipis = 95% (bootstrap 5.000×)")
    catatan_sumber(fig, SUMBER + ". Median dipakai karena beberapa judul sangat laris menarik rata-rata ke atas.")
    simpan(fig, "grafik_04_titik_ci95_median_per_genre")

# %% [markdown]
# ## G5 · Titik berpasangan: porsi genre di Jepang vs Amerika Utara (pilihan)
# **Alasan:** dua nilai per kategori dibandingkan berpasangan; titik berpasangan lebih hemat
# tinta daripada batang berkelompok (REF1 Bab 17), dan selisihnya terlihat sebagai panjang
# garis. Legenda diganti label langsung di baris teratas (REF1 Bab 20). Bentuk penanda
# berbeda (bulat vs kotak) sebagai pengkodean ganda.

# %%
porsi = df.groupby("Genre")[WIL].sum()
porsi = porsi / porsi.sum() * 100
g5 = porsi[["NA_Sales", "JP_Sales"]].copy()
g5["selisih"] = g5["JP_Sales"] - g5["NA_Sales"]
g5 = g5.sort_values("selisih").reset_index()
g5["label"] = g5["Genre"].map(GENRE_ID)
rasio_rpg = porsi.loc["Role-Playing", "JP_Sales"] / porsi.loc["Role-Playing", "NA_Sales"]
if __name__ == "__main__":
    print(f"RPG: Jepang {porsi.loc['Role-Playing','JP_Sales']:.1f}% vs AU {porsi.loc['Role-Playing','NA_Sales']:.1f}% (×{rasio_rpg:.1f})")
    tampilkan(g5.round(1))


# %%
def gambar_g5(ax, ringkas=False):
    y = np.arange(len(g5))
    for i, r in g5.iterrows():
        ax.plot([r.NA_Sales, r.JP_Sales], [i, i], color=ABU_MUDA, lw=3.2, solid_capstyle="round", zorder=1)
    ax.scatter(g5["NA_Sales"], y, s=95, color=BIRU, zorder=3, edgecolor="white", lw=1.5, marker="o")
    ax.scatter(g5["JP_Sales"], y, s=44, color=MERAH, zorder=4, edgecolor="white", lw=1.5, marker="s")
    for nama in ("Role-Playing", "Shooter"):
        i = g5.index[g5["Genre"] == nama][0]
        r = g5.loc[i]
        jp_kanan = r.JP_Sales > r.NA_Sales
        ax.text(r.JP_Sales + (0.9 if jp_kanan else -0.9), i, f"{angka_id(r.JP_Sales, 1)}%", va="center",
                color=MERAH, fontsize=9, fontweight="bold", ha="left" if jp_kanan else "right")
        ax.text(r.NA_Sales + (-0.9 if jp_kanan else 0.9), i, f"{angka_id(r.NA_Sales, 1)}%", va="center",
                color=BIRU, fontsize=9, fontweight="bold", ha="right" if jp_kanan else "left")
    # label langsung nama wilayah di baris teratas (pengganti legenda)
    atas = len(g5) - 1
    r = g5.loc[atas]
    ax.text(r.NA_Sales, atas + 0.45, "Amerika Utara", ha="center", va="bottom", color=BIRU,
            fontsize=8.5 if ringkas else 9, fontweight="bold")
    ax.text(r.JP_Sales, atas + 0.45, "Jepang", ha="center", va="bottom", color=MERAH,
            fontsize=8.5 if ringkas else 9, fontweight="bold")
    ax.set_yticks(y, g5["label"])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 31)
    ax.set_ylim(-0.7, len(g5) + 0.25)
    ax.spines["left"].set_visible(False)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    label_sumbu(ax, x="Porsi dari total penjualan wilayahnya (%)")
    for t in ax.get_yticklabels():
        if t.get_text().startswith("RPG"):
            t.set_fontweight("bold"); t.set_color(TEKS)


if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    fig, ax = plt.subplots(figsize=(LEBAR, 5.0))
    gambar_g5(ax)
    judul(ax, f"Selera Jepang berbeda: porsi RPG {angka_id(rasio_rpg, 1)}× Amerika Utara",
          "Porsi tiap genre dari total penjualan wilayahnya (%) · bulat = Amerika Utara, kotak = Jepang")
    catatan_sumber(fig, SUMBER + ". Diurutkan dari genre yang porsinya lebih besar di Amerika Utara (bawah) "
                   "hingga lebih besar di Jepang (atas).")
    simpan(fig, "grafik_05_dumbbell_genre_jepang_vs_amerika")

# %% [markdown]
# ## Gambar 1.1 · Contoh grafik buruk (untuk Bab 1)
# Sengaja dibuat buruk pada tiga tingkat Wilke: **salah** (diagram lingkaran untuk
# *rata-rata*, padahal lingkaran hanya untuk bagian dari satu keseluruhan),
# **buruk** (12 irisan tanpa label, harus mencocokkan legenda), dan **jelek**
# (warna pelangi, bayangan, irisan meledak, latar mencolok).

# %%
if __name__ == "__main__":        # dilewati saat skrip 04/05 memakai fungsi grafik dari sini
    rata = df.groupby("Genre")["Global_Sales"].mean().sample(frac=1, random_state=3)
    fig, ax = plt.subplots(figsize=(8, 6), facecolor="#FFF3B0")
    ax.pie(rata, colors=plt.cm.jet(np.linspace(0, 1, len(rata))), explode=[0.08] * len(rata),
           shadow=True, startangle=33, wedgeprops=dict(edgecolor="black", linewidth=1.2))
    ax.legend(rata.index, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=True, fontsize=10,
              facecolor="#C8F7C5", edgecolor="black")
    ax.set_title("Genre", fontsize=16, color="red", fontweight="bold", loc="center")
    fig.savefig(FOLDER_GRAFIK / "gambar_1_1_grafik_buruk.png", dpi=200, facecolor=fig.get_facecolor())
    if INTERAKTIF:
        plt.show()
    plt.close(fig)
    print("✓ tersimpan: grafik/gambar_1_1_grafik_buruk.png")
    print("Isi tiap irisan = rata-rata per judul; jumlahnya", round(rata.sum(), 2),
          "juta → angka ini tidak bermakna sebagai 'keseluruhan'.")

# %%
if __name__ == "__main__":
    print("\nIsi folder grafik/:")
    for p in sorted(FOLDER_GRAFIK.glob("*.png")):
        print("  -", p.name)
    print("Lanjutkan dengan skrip 04_panel_ringkasan.py")
