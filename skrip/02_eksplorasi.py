# %% [markdown]
# # 02 · Eksplorasi Cepat — Video Game Sales
# Statistik ringkas dan **grafik kasar** untuk melihat pola (REF1 Bab 28:
# eksplorasi lawan presentasi). Grafik kasar sengaja memakai gaya bawaan
# matplotlib karena bukan grafik presentasi.
#
# Hasil otomatis tersimpan:
# - 8 grafik kasar → `eksplorasi/grafik_kasar/`
# - semua tabel ringkasan → `eksplorasi/tabel_ringkasan_eksplorasi.xlsx` (satu berkas, 8 sheet)
#
# Cara menjalankan di VS Code:
# - **Satu berkas sekaligus**: klik ▶ *Run Python File* (kanan atas), atau
#   `python skrip/02_eksplorasi.py` di terminal.
# - **Per sel**: klik *Run Cell* di atas tiap tanda `# %%` (hasil tampil di Interactive Window).
#
# Syarat: `skrip/01_pembersihan_data.ipynb` sudah dijalankan (butuh data bersih).

# %%
import sys
from pathlib import Path

import matplotlib
INTERAKTIF = "ipykernel" in sys.modules      # True bila dijalankan per sel (Interactive Window / Jupyter)
if not INTERAKTIF:
    matplotlib.use("Agg")                     # dijalankan sebagai berkas: grafik langsung disimpan, tanpa jendela
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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


def tampil_grafik():
    """Grafik sudah disimpan; tampilkan bila interaktif, lalu tutup agar memori tidak penuh."""
    if INTERAKTIF:
        plt.show()
    plt.close("all")


AKAR = cari_akar()
DATA_BERSIH = AKAR / "data_bersih" / "data_bersih_vgsales.csv"
FOLDER_EKSPLORASI = AKAR / "eksplorasi"
if not DATA_BERSIH.exists():
    raise FileNotFoundError("Data bersih belum ada. Jalankan dulu skrip/01_pembersihan_data.ipynb.")

plt.rcdefaults()
KASAR = FOLDER_EKSPLORASI / "grafik_kasar"
KASAR.mkdir(parents=True, exist_ok=True)
pd.set_option("display.width", 160)

df = pd.read_csv(DATA_BERSIH, dtype={"Year": "Int64"})
WIL = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
print("Folder proyek:", AKAR)
print("Data bersih  :", df.shape[0], "baris,", df.shape[1], "kolom")

# %% [markdown]
# ## Ringkasan angka (rata-rata, median, minimum, maksimum)

# %%
kolom_angka = ["Year"] + WIL + ["Global_Sales"]
ringkasan = df[kolom_angka].astype(float).agg(["count", "mean", "median", "min", "max", "sum"]).T.round(3)
ringkasan.columns = ["jumlah", "rata_rata", "median", "minimum", "maksimum", "total"]
ringkasan.loc["Year", "total"] = None
tampilkan(ringkasan)

# %%
total = df["Global_Sales"].sum()
print(f"Total penjualan global : {total:,.2f} juta copy")
print(f"Median per judul       : {df['Global_Sales'].median():.2f} juta copy")
print(f"Judul < 0,1 juta copy  : {(df['Global_Sales'] < 0.1).mean()*100:.1f}%")
print(f"Judul >= 1 juta copy   : {(df['Global_Sales'] >= 1).mean()*100:.1f}%")
top1 = df.nlargest(int(len(df) * 0.01), "Global_Sales")["Global_Sales"].sum() / total
print(f"Porsi 1% judul terlaris: {top1*100:.1f}% dari seluruh penjualan")

# %% [markdown]
# ## Ringkasan per wilayah

# %%
wilayah = df[WIL].sum().to_frame("juta_copy")
wilayah["persen"] = (wilayah["juta_copy"] / wilayah["juta_copy"].sum() * 100)
wilayah = wilayah.round(1)
tampilkan(wilayah)

# %% [markdown]
# ## Ringkasan per genre

# %%
genre = df.groupby("Genre").agg(
    jumlah_judul=("Name", "size"),
    total_juta=("Global_Sales", "sum"),
    rata_rata_per_judul=("Global_Sales", "mean"),
    median_per_judul=("Global_Sales", "median"),
).sort_values("total_juta", ascending=False)
genre["persen_penjualan"] = genre["total_juta"] / total * 100
genre = genre.round(3)
tampilkan(genre)

# %% [markdown]
# ## Ringkasan per platform (10 teratas) dan komposisi wilayahnya

# %%
platform = df.groupby("Platform").agg(
    jumlah_judul=("Name", "size"),
    **{w: (w, "sum") for w in WIL},
    total_juta=("Global_Sales", "sum"),
).sort_values("total_juta", ascending=False)
for w in WIL:
    platform[f"persen_{w[:2]}"] = platform[w] / platform[WIL].sum(axis=1) * 100
platform = platform.round(2)
tampilkan(platform.head(10))

# %% [markdown]
# ## Ringkasan per tahun

# %%
tahun = df.dropna(subset=["Year"]).groupby("Year").agg(
    jumlah_judul=("Name", "size"), total_juta=("Global_Sales", "sum")).round(2)
print("Tahun puncak:", tahun["total_juta"].idxmax(), "=", tahun["total_juta"].max(), "juta copy")
tampilkan(tahun.loc[2004:2016])

# %% [markdown]
# ## Tabel silang: porsi genre di tiap wilayah (persen kolom)

# %%
silang = df.groupby("Genre")[WIL].sum()
silang = (silang / silang.sum() * 100).round(1)
tampilkan(silang.sort_values("JP_Sales", ascending=False))

# %% [markdown]
# ## Grafik kasar (bukan grafik presentasi)

# %%
tahun["total_juta"].plot()
plt.title("Kasar 1: total penjualan global per tahun")
plt.savefig(KASAR / "kasar_01_penjualan_per_tahun.png", bbox_inches="tight")
tampil_grafik()

# %%
genre["total_juta"].plot(kind="bar")
plt.title("Kasar 2: total penjualan per genre")
plt.savefig(KASAR / "kasar_02_penjualan_per_genre.png", bbox_inches="tight")
tampil_grafik()

# %%
platform.head(5)[WIL].plot(kind="bar", stacked=True)
plt.title("Kasar 3: penjualan per wilayah, 5 platform teratas")
plt.savefig(KASAR / "kasar_03_wilayah_5_platform.png", bbox_inches="tight")
tampil_grafik()

# %%
df["Global_Sales"].plot(kind="hist", bins=60)
plt.title("Kasar 4: sebaran penjualan per judul")
plt.savefig(KASAR / "kasar_04_sebaran_penjualan.png", bbox_inches="tight")
tampil_grafik()

# %%
df.boxplot(column="Global_Sales", by="Genre", rot=90)
plt.yscale("log")
plt.title("Kasar 5: penjualan per judul menurut genre (log)")
plt.suptitle("")
plt.savefig(KASAR / "kasar_05_boxplot_genre_log.png", bbox_inches="tight")
tampil_grafik()

# %%
silang.plot(kind="bar")
plt.title("Kasar 6: porsi genre di tiap wilayah (%)")
plt.savefig(KASAR / "kasar_06_genre_x_wilayah.png", bbox_inches="tight")
tampil_grafik()

# %%
plt.scatter(df["NA_Sales"], df["JP_Sales"], s=3)
plt.title("Kasar 7: penjualan Amerika Utara vs Jepang per judul")
plt.savefig(KASAR / "kasar_07_na_vs_jp.png", bbox_inches="tight")
tampil_grafik()

# %%
tahun["jumlah_judul"].plot(kind="bar", figsize=(10, 4))
plt.title("Kasar 8: jumlah judul per tahun")
plt.savefig(KASAR / "kasar_08_judul_per_tahun.png", bbox_inches="tight")
tampil_grafik()

# %% [markdown]
# ## Median per judul dan interval kepercayaan 95% (bootstrap)
# Karena sebaran penjualan sangat miring, "seberapa laris satu judul" diukur dengan
# **median**. Ketidakpastiannya dihitung dengan *bootstrap*: data tiap genre diambil
# ulang secara acak 5.000 kali (benih acak tetap 2026 agar hasil selalu sama).
# Grafik 4 di skrip 03_grafik_final.py memakai perhitungan yang sama persis.

# %%
rng = np.random.default_rng(2026)
baris = []
for g, s in df.groupby("Genre")["Global_Sales"]:
    v = s.to_numpy()
    idx = rng.integers(0, len(v), size=(5000, len(v)))
    med_boot = np.median(v[idx], axis=1)
    baris.append({"Genre": g, "label": dict(zip(df["Genre"], df["Genre_ID"]))[g], "n": len(v),
                  "median": np.median(v), "ci_bawah": np.percentile(med_boot, 2.5),
                  "ci_atas": np.percentile(med_boot, 97.5)})
ci_genre = pd.DataFrame(baris).sort_values(["median", "ci_bawah"]).reset_index(drop=True)
tampilkan(ci_genre)

# %% [markdown]
# ## Simpan semua tabel ke satu berkas Excel yang rapi
# `eksplorasi/tabel_ringkasan_eksplorasi.xlsx`: judul kolom berbahasa Indonesia, satuan
# jelas, dan rumus Excel untuk kolom porsi, rata-rata, dan total.

# %%
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

KOLOM_WILAYAH = {"NA_Sales": "Amerika Utara", "EU_Sales": "Eropa", "JP_Sales": "Jepang", "Other_Sales": "Wilayah lain"}
GENRE_ID = dict(zip(df["Genre"], df["Genre_ID"]))           # label Indonesia dari data bersih
PLATFORM_ID = dict(zip(df["Platform"], df["Platform_Nama"]))
OUT = FOLDER_EKSPLORASI / "tabel_ringkasan_eksplorasi.xlsx"

FONT = "Arial"
NAVY, ABU_MUDA, BIRU_MUDA, KUNING_MUDA = "14233F", "F2F4F7", "EAF1FB", "FFF4D6"
f_judul = Font(name=FONT, size=14, bold=True, color="1C1F26")
f_sub = Font(name=FONT, size=10, italic=True, color="5A5A5A")
f_kepala = Font(name=FONT, size=10, bold=True, color="FFFFFF")
f_isi = Font(name=FONT, size=10, color="1C1F26")
f_tebal = Font(name=FONT, size=10, bold=True, color="1C1F26")
garis = Side(style="thin", color="C9CED6")
kotak = Border(top=garis, bottom=garis, left=garis, right=garis)
FMT = {"juta": "#,##0.00", "juta1": "#,##0.0", "n": "#,##0", "pct": "0.0%", "med": "0.00", "rata": "0.000", "thn": "0"}
SUMBER = ("Sumber: diolah dari Video Game Sales (Smith, 2016; Kaggle, data VGChartz), data bersih 16.596 judul, "
          "skrip 02_eksplorasi.py. Satuan penjualan: juta copy (penjualan fisik).")

wb = Workbook()


def sheet(nama, judul, sub, kepala, lebar):
    """Sheet baru: judul (baris 1), keterangan (baris 2), sumber (baris 3), kepala tabel (baris 5)."""
    ws = wb.create_sheet(nama)
    ws["A1"], ws["A2"], ws["A3"] = judul, sub, SUMBER
    ws["A1"].font, ws["A2"].font, ws["A3"].font = f_judul, f_sub, f_sub
    for j, (k, w) in enumerate(zip(kepala, lebar), start=1):
        c = ws.cell(row=5, column=j, value=k)
        c.font, c.border = f_kepala, kotak
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[5].height = 32
    ws.freeze_panes = "A6"
    ws.sheet_view.showGridLines = False
    print(f"✓ Sheet '{nama}' ditulis")
    return ws


def tulis(ws, r, nilai, fmt, tebal=False, isi=None):
    for j, (v, f) in enumerate(zip(nilai, fmt), start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_tebal if tebal else f_isi
        c.border = kotak
        if f:
            c.number_format = FMT[f]
            c.alignment = Alignment(horizontal="right")
        if isi:
            c.fill = PatternFill("solid", fgColor=isi)


def catatan(ws, r, teks):
    ws.cell(row=r, column=1, value=teks).font = f_sub


print("✓ Gaya dan fungsi penulis Excel siap; sheet akan ditulis satu per satu di bawah")


# %% [markdown]
# ## 1. Ringkasan angka

# %%
LABEL = {"Year": "Tahun rilis", "NA_Sales": "Penjualan Amerika Utara", "EU_Sales": "Penjualan Eropa",
         "JP_Sales": "Penjualan Jepang", "Other_Sales": "Penjualan wilayah lain", "Global_Sales": "Penjualan global"}
ws = sheet("Ringkasan Angka", "Ringkasan Angka per Kolom",
           "Statistik deskriptif kolom angka; penjualan dalam juta copy per judul.",
           ["Kolom", "Keterangan", "Jumlah data", "Rata-rata", "Median", "Minimum", "Maksimum", "Total"],
           [15, 26, 13, 12, 12, 12, 12, 14])
r = 6
for k, lab in LABEL.items():
    s = df[k].astype(float).dropna()
    adalah_tahun = k == "Year"
    tulis(ws, r, [k, lab, len(s), s.mean(), s.median(), s.min(), s.max(), None if adalah_tahun else s.sum()],
          [None, None, "n", "thn" if adalah_tahun else "rata", "thn" if adalah_tahun else "med",
           "thn" if adalah_tahun else "med", "thn" if adalah_tahun else "med", None if adalah_tahun else "juta"])
    r += 1
catatan(ws, r + 1, f"Tahun: {int(df['Year'].isna().sum())} judul tanpa tahun tidak dihitung. "
        "Rata-rata jauh di atas median karena segelintir judul sangat laris (maksimum: Wii Sports 82,74 juta).")

# %% [markdown]
# ## 2. Wilayah (porsi dengan rumus)

# %%
ws = sheet("Wilayah", "Penjualan per Wilayah",
           "Porsi = penjualan wilayah ÷ total empat wilayah (rumus Excel).",
           ["Kode kolom", "Wilayah", "Penjualan (juta copy)", "Porsi (%)"], [15, 20, 20, 12])
tot = df[WIL].sum()
for i, w in enumerate(WIL):
    rr = 6 + i
    tulis(ws, rr, [w, KOLOM_WILAYAH[w], round(tot[w], 2), f"=C{rr}/$C$10"], [None, None, "juta", "pct"])
tulis(ws, 10, ["", "Total", "=SUM(C6:C9)", "=SUM(D6:D9)"], [None, None, "juta", "pct"], tebal=True, isi=ABU_MUDA)
catatan(ws, 12, "Total empat wilayah (8.915,83) sedikit berbeda dari jumlah Global_Sales (8.920,42) karena pembulatan dua desimal di sumber.")

# %% [markdown]
# ## 3. Genre

# %%
g = (df.groupby("Genre").agg(n=("Name", "size"), tot=("Global_Sales", "sum"), med=("Global_Sales", "median"))
     .sort_values("tot", ascending=False))
ws = sheet("Genre", "Penjualan per Genre",
           "Diurutkan dari genre terlaris. Rata-rata dan porsi dihitung dengan rumus Excel.",
           ["Peringkat", "Genre (asli)", "Genre (Indonesia)", "Jumlah judul", "Total penjualan (juta copy)",
            "Rata-rata per judul (juta copy)", "Median per judul (juta copy)", "Porsi penjualan (%)"],
           [10, 15, 21, 12, 16, 16, 15, 13])
akhir = 5 + len(g)
for i, (gen, row) in enumerate(g.iterrows(), start=1):
    rr = 5 + i
    tulis(ws, rr, [i, gen, GENRE_ID[gen], int(row.n), round(row.tot, 2), f"=E{rr}/D{rr}", row.med, f"=E{rr}/$E${akhir + 1}"],
          ["n", None, None, "n", "juta", "rata", "med", "pct"], isi=BIRU_MUDA if i == 1 else None)
tulis(ws, akhir + 1, ["", "", "Total", f"=SUM(D6:D{akhir})", f"=SUM(E6:E{akhir})", f"=E{akhir + 1}/D{akhir + 1}", df["Global_Sales"].median(), f"=SUM(H6:H{akhir})"],
      [None, None, None, "n", "juta", "rata", "med", "pct"], tebal=True, isi=ABU_MUDA)
catatan(ws, akhir + 3, "Median baris Total = median seluruh judul (bukan rumus, karena median tidak bisa dijumlahkan).")

# %% [markdown]
# ## 4. Platform

# %%
PRODUSEN = dict(zip(df["Platform"], df["Produsen"]))
p = (df.groupby("Platform").agg(n=("Name", "size"), **{w: (w, "sum") for w in WIL}, tot=("Global_Sales", "sum"))
     .sort_values("tot", ascending=False))
ws = sheet("Platform", "Penjualan per Platform dan Wilayah",
           "Diurutkan dari platform terlaris; baris biru = 5 platform teratas (Grafik 3). Porsi wilayah = rumus Excel.",
           ["Peringkat", "Kode", "Nama platform", "Produsen", "Jumlah judul", "Amerika Utara (juta copy)", "Eropa (juta copy)",
            "Jepang (juta copy)", "Wilayah lain (juta copy)", "Total global (juta copy)", "Porsi Amerika Utara (%)",
            "Porsi Eropa (%)", "Porsi Jepang (%)", "Porsi wilayah lain (%)"],
           [10, 8, 21, 11, 11, 13, 12, 12, 13, 13, 12, 11, 11, 12])
akhir = 5 + len(p)
for i, (kode, row) in enumerate(p.iterrows(), start=1):
    rr = 5 + i
    porsi = [f"=IF(SUM($F{rr}:$I{rr})=0,0,{c}{rr}/SUM($F{rr}:$I{rr}))" for c in "FGHI"]
    tulis(ws, rr, [i, kode, PLATFORM_ID[kode], PRODUSEN[kode], int(row.n)] + [round(row[w], 2) for w in WIL]
          + [round(row.tot, 2)] + porsi, ["n", None, None, None, "n"] + ["juta"] * 5 + ["pct"] * 4,
          isi=BIRU_MUDA if i <= 5 else None)
tulis(ws, akhir + 1, ["", "", "Total", "", f"=SUM(E6:E{akhir})"] + [f"=SUM({c}6:{c}{akhir})" for c in "FGHIJ"]
      + [f"={c}{akhir + 1}/SUM($F{akhir + 1}:$I{akhir + 1})" for c in "FGHI"],
      [None, None, None, None, "n"] + ["juta"] * 5 + ["pct"] * 4, tebal=True, isi=ABU_MUDA)
catatan(ws, akhir + 3, "Total global = jumlah Global_Sales; porsi wilayah dihitung dari jumlah empat wilayah (selisih kecil akibat pembulatan sumber).")
ws.freeze_panes = "D6"

# %% [markdown]
# ## 5. Tahun

# %%
t = df.dropna(subset=["Year"]).groupby("Year").agg(n=("Name", "size"), tot=("Global_Sales", "sum"))
ws = sheet("Tahun", "Penjualan per Tahun Rilis",
           "1980–2016. Baris kuning = tahun puncak (2008); 2016 belum lengkap. Perubahan dihitung dengan rumus Excel.",
           ["Tahun", "Jumlah judul", "Total penjualan (juta copy)", "Perubahan dari tahun sebelumnya (%)", "Keterangan"],
           [9, 12, 16, 18, 30])
akhir = 5 + len(t)
puncak = int(t["tot"].idxmax())
for i, (th, row) in enumerate(t.iterrows()):
    rr = 6 + i
    ket = "Puncak penjualan" if th == puncak else ("Data belum lengkap" if th == 2016 else "")
    tulis(ws, rr, [int(th), int(row.n), round(row.tot, 2), None if i == 0 else f"=C{rr}/C{rr - 1}-1", ket],
          ["thn", "n", "juta", "pct", None], isi=KUNING_MUDA if th in (puncak, 2016) else None)
tulis(ws, akhir + 1, ["Total", f"=SUM(B6:B{akhir})", f"=SUM(C6:C{akhir})", None, ""], [None, "n", "juta", None, None],
      tebal=True, isi=ABU_MUDA)
catatan(ws, akhir + 3, f"{int(df['Year'].isna().sum())} judul tanpa tahun ({df[df['Year'].isna()]['Global_Sales'].sum():.1f} juta copy) tidak termasuk.".replace(".", ",", 1))

# %% [markdown]
# ## 6. Genre × Wilayah

# %%
gw = df.groupby("Genre")[WIL].sum().loc[g.index]
ws = sheet("Genre x Wilayah", "Penjualan dan Porsi Genre di Tiap Wilayah",
           "Kiri: penjualan (juta copy). Kanan: porsi genre terhadap total wilayahnya (rumus). Warna = makin tua makin besar.",
           ["Genre (Indonesia)", "Amerika Utara (juta copy)", "Eropa (juta copy)", "Jepang (juta copy)", "Wilayah lain (juta copy)",
            "Porsi Amerika Utara (%)", "Porsi Eropa (%)", "Porsi Jepang (%)", "Porsi wilayah lain (%)"],
           [21, 14, 12, 12, 14, 13, 12, 12, 13])
akhir = 5 + len(gw)
for i, (gen, row) in enumerate(gw.iterrows()):
    rr = 6 + i
    tulis(ws, rr, [GENRE_ID[gen]] + [round(row[w], 2) for w in WIL] + [f"={c}{rr}/{c}${akhir + 1}" for c in "BCDE"],
          [None] + ["juta"] * 4 + ["pct"] * 4)
tulis(ws, akhir + 1, ["Total"] + [f"=SUM({c}6:{c}{akhir})" for c in "BCDE"] + [f"=SUM({c}6:{c}{akhir})" for c in "FGHI"],
      [None] + ["juta"] * 4 + ["pct"] * 4, tebal=True, isi=ABU_MUDA)
ws.conditional_formatting.add(f"F6:I{akhir}", ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color="6E9BD1"))
catatan(ws, akhir + 3, "Contoh pembacaan: RPG menyumbang 27,3% penjualan di Jepang, tetapi hanya 7,5% di Amerika Utara (Grafik 5).")

# %% [markdown]
# ## 7. Median dan interval kepercayaan 95%

# %%
ci = ci_genre.sort_values("median", ascending=False)   # dari sel bootstrap di atas
ws = sheet("Median CI95 Genre", "Median Penjualan per Judul dan Interval Kepercayaan 95%",
           "Bootstrap 5.000 kali, benih acak 2026 (sama dengan Grafik 4). Lebar interval = batas atas − batas bawah (rumus).",
           ["Genre (asli)", "Genre (Indonesia)", "Jumlah judul (n)", "Median (juta copy)", "Batas bawah 95%",
            "Batas atas 95%", "Lebar interval"], [15, 21, 14, 14, 14, 14, 13])
for i, row in enumerate(ci.itertuples()):
    rr = 6 + i
    tulis(ws, rr, [row.Genre, row.label, int(row.n), row.median, row.ci_bawah, row.ci_atas, f"=F{rr}-E{rr}"],
          [None, None, "n", "med", "med", "med", "med"], isi=BIRU_MUDA if row.Genre == "Platform" else None)
catatan(ws, 6 + len(ci) + 1, "Interval Platformer (0,23–0,31) bersinggungan dengan Tembak-menembak (0,20–0,26), jadi selisih keduanya belum pasti.")

# %% [markdown]
# ## Daftar isi (sheet pertama)

# %%
ws = wb.active
ws.title = "Daftar Isi"
ws.sheet_view.showGridLines = False
ws["A1"] = "Tabel Ringkasan – UAS Visualisasi Data: Penjualan Video Game Dunia"
ws["A1"].font = Font(name=FONT, size=16, bold=True, color="1C1F26")
ws["A2"], ws["A3"] = SUMBER, "Kolom porsi, rata-rata, lebar interval, perubahan tahunan, dan baris Total memakai rumus Excel."
ws["A2"].font = ws["A3"].font = f_sub
for j, (k, w) in enumerate(zip(["No", "Sheet", "Isi", "Dipakai di"], [6, 22, 70, 22]), start=1):
    c = ws.cell(row=5, column=j, value=k)
    c.font, c.fill, c.border = f_kepala, PatternFill("solid", fgColor=NAVY), kotak
    ws.column_dimensions[get_column_letter(j)].width = w
daftar = [
    ("Ringkasan Angka", "Jumlah data, rata-rata, median, minimum, maksimum, dan total tiap kolom angka", "Bab II (2.5)"),
    ("Wilayah", "Penjualan dan porsi empat wilayah", "Bab III; panel"),
    ("Genre", "Jumlah judul, total, rata-rata, median, dan porsi 12 genre", "Grafik 2"),
    ("Platform", "Penjualan 31 platform per wilayah dan porsinya", "Grafik 3"),
    ("Tahun", "Jumlah judul, total penjualan, dan perubahan tahunan 1980–2016", "Grafik 1"),
    ("Genre x Wilayah", "Penjualan dan porsi genre di tiap wilayah", "Grafik 5"),
    ("Median CI95 Genre", "Median per judul dengan interval kepercayaan 95%", "Grafik 4"),
]
for i, (nm, isi, pakai) in enumerate(daftar, start=1):
    rr = 5 + i
    tulis(ws, rr, [i, nm, isi, pakai], ["n", None, None, None])
    ws.cell(row=rr, column=2).hyperlink = f"#'{nm}'!A1"
    ws.cell(row=rr, column=2).font = Font(name=FONT, size=10, color="1F5FA8", underline="single")

for w in wb.worksheets:
    w.sheet_properties.pageSetUpPr.fitToPage = True
    w.page_setup.orientation = "landscape"
    w.page_setup.fitToWidth, w.page_setup.fitToHeight = 1, 0

wb.save(OUT)
print("✓ Excel tersimpan:", OUT)
print("✓ Grafik kasar tersimpan:", ", ".join(sorted(p.name for p in KASAR.glob("*.png"))))
