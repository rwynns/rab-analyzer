# RAB Analyzer

Demo frontend penelitian untuk mengeksplorasi pola kemunculan bersama item pengeluaran dalam dokumen RAB event menggunakan FP-Growth.

> Versi ini masih berupa demo frontend. Dataset dan hasil FP-Growth yang tampil adalah ilustrasi. Dataset yang ditambahkan melalui antarmuka hanya berada di browser; aplikasi belum mengunggah atau memprosesnya di server.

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

## Struktur proyek

- `rab_analyzer/` berisi aplikasi Flask, koneksi SQLite, template Jinja, dan CSS.
- `instance/` disediakan untuk database SQLite lokal dan diabaikan oleh Git.
- `docs/Proposal.pdf` berisi proposal penelitian.
- `data/rab-event/` dan `data/rab-simulasi/` berisi dokumen sumber penelitian; demo saat ini tidak membaca berkas tersebut saat dijalankan.
