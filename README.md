# UAS Visualisasi Data: Siapa yang Menguasai Penjualan Video Game Dunia?

Proyek Ujian Akhir Semester **Visualisasi dan Interpretasi Data** (tema 3: Penjualan video game dunia).

**Pertanyaan utama:** platform, genre, dan wilayah mana yang paling mendominasi penjualan video game dunia?

**Pesan utama:** hampir separuh penjualan game fisik dunia terjadi di Amerika Utara, dengan genre Aksi dan
konsol PlayStation 2 sebagai penyumbang terbesar, sementara Jepang justru lebih menyukai game RPG.

Data: Smith, G. (2016). *Video game sales* [Data set]. Kaggle. Rincian dan lisensi ada di `catatan_sumber.txt`.

---

## Struktur folder

```
UAS_Visdat_VideoGameSales/
├── README.md                     ← berkas ini
├── catatan_sumber.txt            ← sumber APA, lisensi, tanggal akses, SHA-256
├── requirements.txt              ← pustaka Python yang dibutuhkan
├── data_mentah/                  ← TIDAK PERNAH DIUBAH
│   ├── vgsales.csv
│   ├── vgsales.csv.sha256
│   └── bukti_halaman_kaggle_25nov2026.png
├── data_bersih/                  ← dihasilkan 01_pembersihan_data.ipynb
│   ├── data_bersih_vgsales.csv   ← untuk kode
│   ├── data_bersih_vgsales.xlsx  ← versi rapi untuk dibaca
│   ├── catatan_pembersihan.csv   ← log otomatis setiap langkah
│   └── daftar_masalah_data.csv
├── eksplorasi/                   ← dihasilkan 02_eksplorasi.py
│   ├── tabel_ringkasan_eksplorasi.xlsx ← SEMUA tabel ringkasan dalam satu workbook
│   └── grafik_kasar/             ← 8 grafik kasar (bukan grafik presentasi)
├── skrip/
│   ├── 01_pembersihan_data.ipynb ← data mentah → data bersih + catatan pembersihan
│   ├── 02_eksplorasi.py          ← tabel ringkasan → Excel, 8 grafik kasar, interval kepercayaan
│   ├── 03_grafik_final.py        ← 5 grafik final + contoh grafik buruk → grafik/
│   ├── 04_panel_ringkasan.py     ← panel ringkasan satu halaman (PNG + PDF) → grafik/
│   ├── 05_dashboard.py           ← dashboard Streamlit (data dari Excel + grafik final)
│   └── jalankan_semua.py         ← menjalankan 01 → 04 sekaligus
├── grafik/                       ← grafik final PNG (300 dpi); panel ringkasan PNG + PDF
├── sketsa/                       ← papan sketsa
├── laporan/                      ← laporan utama (DOCX + PDF) dan dokumen Tahap 1–3
├── presentasi/                   ← slide (PPTX + PDF), naskah narasi, latihan tanya jawab
└── jurnal/                       ← jurnal harian dan refleksi
```

## Cara menjalankan di VS Code

Butuh Python 3.10 atau lebih baru (Anaconda sudah cukup). Sekali saja, pasang pustakanya dari terminal
VS Code (**Terminal → New Terminal**, pilih profil *Command Prompt*):

```
python -m pip install -r requirements.txt
```

Jika muncul *"Python tidak ditemukan"* (Anaconda tidak terdaftar di PATH Windows), pakai jalur lengkap
Python Anaconda. Di terminal **cmd**, ketik sekali setiap membuka terminal baru:

```
set PY="D:\anaconda\New folder\python.exe"
```

lalu ganti `python` pada semua perintah di bawah dengan `%PY%`, misalnya
`%PY% -m pip install -r requirements.txt`. (Di PowerShell: `& "D:\anaconda\New folder\python.exe" ...`.)

**Cara 1 — sekali jalan (disarankan).** Buka folder `UAS_Visdat_VideoGameSales` di VS Code (File → Open Folder), lalu:

```
python skrip/jalankan_semua.py               # pembersihan → eksplorasi → grafik final → panel
python skrip/jalankan_semua.py --dashboard   # sama, lalu langsung membuka dashboard
```

Atau buka `skrip/jalankan_semua.py` dan klik ▶ **Run Python File** di kanan atas.

**Cara 2 — satu per satu, berurutan** (setiap langkah memakai hasil langkah sebelumnya):

1. `01_pembersihan_data.ipynb` → pilih kernel Python (*base* untuk Anaconda) → **Run All**
2. `02_eksplorasi.py` → ▶ **Run Python File**
3. `03_grafik_final.py` → ▶ **Run Python File**
4. `04_panel_ringkasan.py` → ▶ **Run Python File**

Berkas `.py` juga bisa dijalankan **per sel**: klik *Run Cell* di atas tiap tanda `# %%`; tabel dan grafik
tampil di *Interactive Window*. Grafik **selalu otomatis tersimpan** ke foldernya (`eksplorasi/grafik_kasar/`
dan `grafik/`), jadi tidak perlu menyimpan manual.

**Dashboard.** Setelah langkah 1–4:

```
python -m streamlit run skrip/05_dashboard.py
```

(atau buka `05_dashboard.py` → ▶ Run Python File). Browser terbuka di `http://localhost:8501`.
Hentikan dengan **Ctrl+C** di terminal. Isi dashboard: angka kunci, panel ringkasan, grafik interaktif
(rentang tahun, genre per wilayah, komposisi platform, perbandingan dua wilayah, median dan interval
kepercayaan), galeri grafik final dan grafik kasar, serta isi setiap sheet Excel. Semua angkanya dibaca
dari `eksplorasi/tabel_ringkasan_eksplorasi.xlsx`, dan gaya grafiknya sama dengan grafik final.

Setiap skrip mencari sendiri folder proyek (folder yang berisi `data_mentah/`), jadi tidak perlu mengubah
jalur berkas. **Hasilnya harus identik**, karena bootstrap pada Grafik 4 memakai benih acak tetap (`2026`).
Pemeriksaan cepat: data bersih berisi **16.596 baris** dengan total `Global_Sales` **8.920,42** juta copy
(`jalankan_semua.py` mencetak angka ini di akhir).

## Berkas yang dibuat otomatis

Semua berkas berikut **dibuat ulang setiap kali skrip dijalankan** (berkas lama ditimpa, tidak dobel),
jadi aman dihapus untuk menguji:

| Folder | Berkas | Dibuat oleh |
|---|---|---|
| `data_bersih/` | 3 berkas CSV + `data_bersih_vgsales.xlsx` | `01_pembersihan_data.ipynb` |
| `eksplorasi/` | `tabel_ringkasan_eksplorasi.xlsx` | `02_eksplorasi.py` |
| `eksplorasi/grafik_kasar/` | `kasar_01` … `kasar_08` (PNG) | `02_eksplorasi.py` |
| `grafik/` | `grafik_01` … `grafik_05`, `gambar_1_1_grafik_buruk` (PNG) | `03_grafik_final.py` |
| `grafik/` | `panel_ringkasan.png` dan `.pdf` | `04_panel_ringkasan.py` |

**Jangan dihapus** karena tidak dibuat oleh kode: folder `data_mentah/`, serta
`grafik/gambar_1_2_contoh_baik.png` dan `grafik/gambar_1_3_contoh_buruk.png` (tangkapan layar jurnal).

## Daftar grafik

| Berkas | Jenis | Isi |
|---|---|---|
| `grafik_01_garis_penjualan_per_tahun` | Garis (wajib 1) | Total penjualan global per tahun |
| `grafik_02_batang_penjualan_per_genre` | Batang (wajib 2) | Total penjualan per genre |
| `grafik_03_batang_bertumpuk_wilayah_5_platform` | Batang bertumpuk (wajib 3) | Wilayah × 5 platform teratas |
| `grafik_04_titik_ci95_median_per_genre` | Titik + interval 80% & 95% (pilihan, **bonus ketidakpastian**) | Median penjualan per judul |
| `grafik_05_dumbbell_genre_jepang_vs_amerika` | Titik berpasangan (pilihan) | Porsi genre Jepang vs Amerika Utara |
| `panel_ringkasan` | Panel 2×2 + angka kunci | Ringkasan satu halaman (G1, G2, G3, G5) |
| `gambar_1_1_grafik_buruk` | Contoh buruk buatan sendiri | Untuk Bab I |
| `gambar_1_2_contoh_baik`, `gambar_1_3_contoh_buruk` | Tangkapan layar | Studi pembanding (sumber di laporan) |

## Palet proyek (warna hemat, ramah buta warna)

| Warna | Kode | Arti |
|---|---|---|
| Biru | `#1F5FA8` | Amerika Utara / sorotan utama |
| Merah bata | `#C4462E` | Jepang / sorotan kedua |
| Abu-abu muda | `#D4D4D4` | Eropa / batang yang tidak disorot |
| Abu-abu | `#8C8C8C` | Wilayah lain / netral |

Gaya grafik mengikuti buku rujukan: label langsung pengganti legenda (Wilke Bab 20), warna hanya untuk
yang menjadi pesan (Knaflic Bab 4), sumbu/kisi dihapus bila batang sudah berlabel (Knaflic Bab 3),
judul sumbu rata kiri-atas (Knaflic Bab 5), teks cukup besar di laporan (Wilke Bab 24), dan interval
kepercayaan bertingkat 80%/95% pada Grafik 4 (Wilke Bab 16).