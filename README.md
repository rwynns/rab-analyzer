# RAB Analyzer

Demo frontend penelitian untuk mengeksplorasi pola kemunculan bersama item pengeluaran dalam dokumen RAB event menggunakan FP-Growth.

> Setelah impor, aplikasi menampilkan dokumen, preprocessing, transaksi, dan hasil FP-Growth dari dataset SQLite. Perbandingan menjalankan analisis RAB Asli dan RAB Sintetis dengan ambang yang sama.

## Clone dan jalankan di Windows

Pastikan Python 3.13 sudah terpasang. Buka PowerShell, lalu clone repository dan masuk ke folder proyek:

```powershell
git clone https://github.com/rwynns/rab-analyzer.git
cd rab-analyzer
```

Buat virtual environment, pasang dependensi, lalu jalankan aplikasi:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app rab_analyzer run --debug
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000). Jika `.venv` sudah dibuat dan dependensinya terpasang, cukup jalankan perintah terakhir.

## Impor dataset penelitian

Jalankan perintah ini dari root proyek.

```powershell
.\.venv\Scripts\python.exe -m flask --app rab_analyzer prepare-dataset
```

Perintah mengimpor 3 Excel dan 11 PDF ke `instance/rab_analyzer.sqlite3` dan menampilkan jumlah baris per dokumen. Setelah semua sumber berhasil dibaca, perintah mengganti dataset dalam satu transaksi SQLite. Impor yang gagal mempertahankan dataset terakhir yang berhasil disimpan.

## Struktur proyek

- `rab_analyzer/` berisi aplikasi Flask, koneksi SQLite, template Jinja, dan CSS.
- `instance/` disediakan untuk database SQLite lokal dan diabaikan oleh Git.
- `docs/Proposal.pdf` berisi proposal penelitian.
- `data/rab-event/` memuat dokumen RAB Asli dan `data/rab-simulasi/` memuat lima PDF RAB Sintetis.
