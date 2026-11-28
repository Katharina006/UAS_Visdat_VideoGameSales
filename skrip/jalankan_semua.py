"""
jalankan_semua.py — menjalankan seluruh alur proyek dari data mentah sampai grafik final.

Urutan:
  1. 01_pembersihan_data.ipynb  → data_bersih/ (keluaran notebook ikut diperbarui)
  2. 02_eksplorasi.py           → eksplorasi/grafik_kasar/*.png + tabel_ringkasan_eksplorasi.xlsx
  3. 03_grafik_final.py         → grafik/grafik_01 … grafik_05.png + gambar_1_1_grafik_buruk.png
  4. 04_panel_ringkasan.py      → grafik/panel_ringkasan.png + .pdf
  5. (pilihan) 05_dashboard.py  → dashboard Streamlit di browser

Cara pakai di VS Code (terminal, dari folder proyek):
    python skrip/jalankan_semua.py               # langkah 1–4
    python skrip/jalankan_semua.py --dashboard   # langkah 1–4, lalu buka dashboard
atau buka berkas ini lalu klik ▶ Run Python File.

Tidak butuh pustaka tambahan selain yang ada di requirements.txt.
"""
import ast
import base64
import contextlib
import io
import json
import os
import runpy
import subprocess
import sys
import time
import traceback
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                       # grafik langsung disimpan ke berkas, tanpa membuka jendela
import matplotlib.pyplot as plt

try:                                        # terminal Windows lama tidak bisa mencetak ✓ dan →
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SKRIP = Path(__file__).resolve().parent
AKAR = SKRIP.parent
LANGKAH = [
    ("01_pembersihan_data.ipynb", "Pembersihan data"),
    ("02_eksplorasi.py", "Eksplorasi + Excel + grafik kasar"),
    ("03_grafik_final.py", "Grafik final"),
    ("04_panel_ringkasan.py", "Panel ringkasan"),
]


def jalankan_notebook(jalur):
    """Eksekusi sel kode notebook satu per satu dan simpan keluarannya ke notebook yang sama
    (seperti Run All), tanpa membutuhkan Jupyter."""
    nb = json.loads(jalur.read_text(encoding="utf-8"))
    ruang = {"__name__": "__main__"}
    hitung = 0
    os.chdir(SKRIP)                         # notebook mencari folder proyek dari folder kerjanya
    for sel in nb["cells"]:
        if sel["cell_type"] != "code":
            continue
        kode = "".join(sel["source"])
        hitung += 1
        keluaran, out = [], io.StringIO()
        pohon = ast.parse(kode)
        akhir = ast.Expression(pohon.body.pop().value) if pohon.body and isinstance(pohon.body[-1], ast.Expr) else None
        with contextlib.redirect_stdout(out):
            exec(compile(pohon, jalur.name, "exec"), ruang)
            nilai = eval(compile(akhir, jalur.name, "eval"), ruang) if akhir else None
        if out.getvalue():
            keluaran.append({"output_type": "stream", "name": "stdout",
                             "text": out.getvalue().splitlines(keepends=True)})
        for no in plt.get_fignums():
            b = io.BytesIO()
            plt.figure(no).savefig(b, format="png", dpi=90, bbox_inches="tight")
            keluaran.append({"output_type": "display_data", "metadata": {},
                             "data": {"image/png": base64.b64encode(b.getvalue()).decode(),
                                      "text/plain": ["<Figure>"]}})
        plt.close("all")
        if nilai is not None:
            data = {"text/plain": repr(nilai).splitlines(keepends=True)}
            if hasattr(nilai, "to_html"):
                data["text/html"] = nilai.to_html(max_rows=30).splitlines(keepends=True)
            keluaran.append({"output_type": "execute_result", "execution_count": hitung,
                             "metadata": {}, "data": data})
        sel["outputs"], sel["execution_count"] = keluaran, hitung
    jalur.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"   {hitung} sel kode dijalankan; keluaran notebook diperbarui")


def jalankan_skrip(jalur):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        runpy.run_path(str(jalur), run_name="__main__")
    for baris in out.getvalue().splitlines():      # tampilkan ringkasnya saja
        if baris.startswith("✓"):
            print("  ", baris)


def main():
    print(f"Folder proyek: {AKAR}\n")
    mulai_semua = time.time()
    for i, (nama, ket) in enumerate(LANGKAH, start=1):
        jalur = SKRIP / nama
        print(f"[{i}/{len(LANGKAH)}] {ket} — {nama}")
        mulai = time.time()
        try:
            jalankan_notebook(jalur) if nama.endswith(".ipynb") else jalankan_skrip(jalur)
        except Exception:
            traceback.print_exc()
            sys.exit(f"\n✗ Berhenti di {nama}. Perbaiki galat di atas, lalu jalankan ulang.")
        finally:
            plt.close("all")
            os.chdir(AKAR)
        print(f"   selesai ({time.time() - mulai:.1f} detik)\n")

    # Pemeriksaan cepat: hasil harus selalu sama
    import pandas as pd
    df = pd.read_csv(AKAR / "data_bersih" / "data_bersih_vgsales.csv")
    print("Pemeriksaan:")
    def id_(x, d=0):
        return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    print(f"   data bersih : {id_(len(df))} baris, total {id_(df['Global_Sales'].sum(), 2)} juta copy "
          "(harus 16.596 baris dan 8.920,42)")
    print(f"   grafik kasar: {len(list((AKAR / 'eksplorasi' / 'grafik_kasar').glob('*.png')))} PNG")
    print(f"   grafik final: {len(list((AKAR / 'grafik').glob('*.png')))} PNG + panel PDF")
    print(f"\n✓ Semua langkah selesai dalam {time.time() - mulai_semua:.0f} detik.")

    if "--dashboard" in sys.argv:
        print("\nMembuka dashboard… (hentikan dengan Ctrl+C)")
        from streamlit.web import cli as stcli        # di proses yang sama: aman saat ▶ Run VS Code
        sys.argv = ["streamlit", "run", str(SKRIP / "05_dashboard.py"),
                    "--server.headless", "false", "--browser.gatherUsageStats", "false"]
        sys.exit(stcli.main())
    else:
        print(r'Untuk membuka dashboard:  "D:\anaconda\New folder\python.exe" -m streamlit run skrip/05_dashboard.py')


if __name__ == "__main__":
    main()
