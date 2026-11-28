# %% [markdown]
# # 04 · Panel Ringkasan Satu Halaman — Video Game Sales
# Menggabungkan 4 grafik terbaik (G1, G2, G3, G5) dalam satu halaman A4 lanskap, dengan
# palet, huruf, dan sumbu yang sama seperti grafik final (REF1 Bab 21; REF2 Bab 5).
# Legenda diganti label langsung, dan baris angka kunci di atas memberi "jawaban"
# sebelum pembaca melihat grafik (REF2 Bab 6).
#
# Fungsi gambar G1–G5 dipakai langsung dari `03_grafik_final.py`, jadi panel selalu
# sama dengan grafik finalnya. Hasil otomatis tersimpan ke `grafik/panel_ringkasan.png`
# dan `grafik/panel_ringkasan.pdf`.
#
# Cara menjalankan di VS Code: ▶ *Run Python File*, atau *Run Cell* per sel.

# %%
import importlib.util
import sys
from pathlib import Path

import matplotlib
INTERAKTIF = "ipykernel" in sys.modules
if not INTERAKTIF:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def cari_folder_skrip():
    """Folder skrip/ yang berisi 03_grafik_final.py."""
    awal = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    for p in [awal, *awal.parents, Path.cwd(), *Path.cwd().parents]:
        for kandidat in (p, p / "skrip"):
            if (kandidat / "03_grafik_final.py").exists():
                return kandidat
    raise FileNotFoundError("03_grafik_final.py tidak ditemukan. Buka folder UAS_Visdat_VideoGameSales di VS Code.")


def muat_grafik_final():
    """Muat 03_grafik_final.py sebagai modul (nama berkas diawali angka, jadi tidak bisa `import` biasa).
    Bagian yang menyimpan grafik satu per satu tidak ikut dijalankan."""
    jalur = cari_folder_skrip() / "03_grafik_final.py"
    spec = importlib.util.spec_from_file_location("grafik_final", jalur)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


gf = muat_grafik_final()
gf.pasang_gaya()
print("✓ Fungsi gambar G1–G5 dimuat dari 03_grafik_final.py")

# %% [markdown]
# ## Angka kunci (dihitung dari data, bukan diketik)

# %%
pangsa = gf.df[gf.WIL].sum() / gf.df[gf.WIL].sum().sum() * 100
kpi = [
    (f"{gf.angka_id(gf.TOTAL / 1000, 1)} miliar", "copy game terjual, 1980–2016", gf.TEKS),
    (f"{gf.angka_id(pangsa['NA_Sales'])}%", "penjualan terjadi di Amerika Utara", gf.BIRU),
    (f"{gf.angka_id(gf.g2.loc['Action', 'persen'])}%", "penjualan berasal dari genre Aksi", gf.BIRU),
    (f"{gf.angka_id(gf.top5.loc[0, 'Global_Sales'] / 1000, 2)} miliar", "copy terjual di PlayStation 2", gf.TEKS),
    (f"{gf.angka_id(gf.porsi.loc['Role-Playing', 'JP_Sales'])}%", "penjualan di Jepang adalah RPG", gf.MERAH),
]
for angka, ket, _ in kpi:
    print(f"{angka:>14}  {ket}")

# %% [markdown]
# ## Susun panel 2×2 dan simpan (PNG + PDF)

# %%
fig = plt.figure(figsize=(16.54, 11.69))  # A3 lanskap → tetap tajam saat dicetak A4
gs = fig.add_gridspec(3, 2, height_ratios=[0.26, 1, 1], hspace=0.58, wspace=0.42,
                      left=0.06, right=0.97, top=0.885, bottom=0.095)
fig.text(0.06, 0.955, "Siapa yang menguasai penjualan video game dunia?",
         fontsize=24, fontweight="bold", color=gf.TEKS)
fig.text(0.06, 0.918, "Hampir separuh penjualan game fisik terjadi di Amerika Utara, dengan genre Aksi dan "
         "PlayStation 2 sebagai penyumbang terbesar, sementara Jepang lebih menyukai RPG.",
         fontsize=13.5, color=gf.TEKS_2)

ax_kpi = fig.add_subplot(gs[0, :])
ax_kpi.axis("off")
for i, (angka, ket, warna) in enumerate(kpi):
    x0 = i / len(kpi)
    ax_kpi.add_patch(FancyBboxPatch((x0 + 0.004, 0.0), 1 / len(kpi) - 0.014, 1.0,
                     boxstyle="round,pad=0,rounding_size=0.06", transform=ax_kpi.transAxes,
                     facecolor="#F4F5F7", edgecolor="none"))
    ax_kpi.text(x0 + 0.018, 0.64, angka, fontsize=24, fontweight="bold", color=warna,
                transform=ax_kpi.transAxes, va="center")
    ax_kpi.text(x0 + 0.018, 0.25, ket, fontsize=10.5, color=gf.TEKS_2, transform=ax_kpi.transAxes, va="center")

panel = [
    (gs[1, 0], gf.gambar_g1, "1 · Penjualan memuncak pada 2008, lalu menurun",
     "Total penjualan global per tahun (juta copy)"),
    (gs[1, 1], gf.gambar_g2, "2 · Aksi adalah genre terlaris (20% penjualan)",
     "Total penjualan per genre (juta copy)"),
    (gs[2, 0], gf.gambar_g3, "3 · Amerika Utara memimpin di 5 platform terlaris",
     "Penjualan per wilayah (juta copy) · persen = porsi wilayah"),
    (gs[2, 1], gf.gambar_g5, "4 · Jepang memilih RPG, Amerika Utara memilih Tembak-menembak",
     "Porsi genre dari penjualan wilayahnya (%)"),
]
for posisi, fungsi, judul, sub in panel:
    ax = fig.add_subplot(posisi)
    fungsi(ax, ringkas=True)
    ax.set_title(judul, loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=10.5, color=gf.TEKS_2, va="bottom")
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_fontsize(11)

fig.text(0.06, 0.018, gf.SUMBER + ". Penjualan fisik saja (tanpa digital); data 2016 belum lengkap; "
         f"{gf.angka_id(len(gf.df))} judul setelah pembersihan. Palet ramah buta warna; "
         "setiap warna wilayah juga diberi label.", fontsize=10, color=gf.TEKS_2)

gf.FOLDER_GRAFIK.mkdir(exist_ok=True)
for ext in ("png", "pdf"):
    jalur = gf.FOLDER_GRAFIK / f"panel_ringkasan.{ext}"
    fig.savefig(jalur, dpi=200 if ext == "png" else None)
    print("✓ tersimpan:", jalur.relative_to(gf.AKAR))
if INTERAKTIF:
    plt.show()
plt.close(fig)
print("Lanjutkan dengan dashboard")
