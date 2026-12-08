# RAB Analyzer Implementation Plan

> Gunakan `superpowers:executing-plans` untuk mengerjakan checklist per tahap. Setiap tahap memiliki hasil yang bisa diperiksa sebelum tahap berikutnya.

**Tujuan.** Membangun website penelitian yang menelusuri item pengeluaran dari dokumen RAB sampai ke aturan asosiasi FP-Growth, lalu memperlihatkan perubahan hasil setelah transaksi sintetis ditambahkan.

**Arsitektur.** Siapkan dan validasi dataset dari berkas lokal melalui satu perintah Flask. Simpan baris sumber dan hasil preprocessing di SQLite agar bisa ditelusuri. Bentuk transaksi dan jalankan analisis melalui fungsi Python yang juga dipakai oleh halaman Flask/Jinja.

**Stack.** Aplikasi Flask/Jinja dan SQLite yang sudah ada, dengan openpyxl untuk XLSX, pdfplumber untuk PDF, pandas dan mlxtend untuk analisis, serta `unittest` untuk pengujian.

**Spesifikasi.** Bagian Metode Penelitian, halaman PDF 8–15. Gambar 4–7 menjadi acuan isi halaman dataset, preprocessing, transaksi, dan frequent itemset. [Proposal penelitian](../../Proposal.pdf)

## Kondisi awal

- Dependensi di `.venv` sesuai versi di `requirements.txt`. Halaman awal `GET /` menghasilkan HTTP 200. SQLite lokal masih kosong.
- Ada 14 berkas sumber. `data/rab-event/` berisi 3 XLSX dan 6 PDF, sedangkan `data/rab-simulasi/` berisi 5 PDF yang masing-masing berlabel “Budget Proposal (data simulasi)”. Semua 11 PDF sumber memiliki teks yang bisa diekstrak. Akurasi pemetaan kategori dan item masih perlu diperiksa.
- Proposal mencantumkan semua 14 dokumen sebagai sumber. Untuk pengembangan, gunakan label **Data sumber (14 RAB)** dan **Data sumber + transaksi sintetis**. Pertahankan label simulasi per dokumen dan konfirmasi definisi “data asli” untuk pelaporan penelitian di Tahap 1.
- Gambar 4 menunjuk sheet `PROPOSAL GMEET` sebagai sumber BOB. Jadikan itu acuan awal dan catat `PROPOSAL JAHAT` sebagai varian yang perlu diverifikasi. BNG memiliki pengeluaran dan pemasukan berdampingan serta sheet `Fighter Fee`. BWG memiliki materi proposal dan anggaran dalam satu sheet.

## Ketentuan analisis

- Satu transaksi adalah satu kelompok pengeluaran dalam satu dokumen RAB. Kelompok bernama sama dari dokumen berbeda menghasilkan transaksi masing-masing. Item yang berulang dalam kelompok dihitung sekali.
- Hanya kehadiran nama item yang masuk ke FP-Growth. Volume, satuan, harga satuan, dan total biaya membantu pemeriksaan sumber.
- Transaksi sintetis berasal dari aturan yang terdokumentasi, sesuai kategori dan konteks kegiatan, serta memiliki ID dan penanda sendiri.
- Kedua skenario memakai minimum support, minimum confidence, dan kriteria lift yang sama. Simpan support dan confidence sebagai pecahan selama perhitungan, tampilkan sebagai persentase, dan tampilkan lift sebagai rasio.
- Jumlah transaksi yang dianalisis mengikuti hasil audit dan preprocessing. Tampilkan jumlah dokumen dan jumlah transaksi masing-masing.

## Tahap 1. Audit 14 dokumen dan tetapkan cakupan eksperimen

**Berkas rencana.** Buat `docs/dataset-audit.md` untuk inventaris dan keputusan data.

- [ ] Catat setiap berkas, nama dan jenis event, asal dokumen, serta halaman atau sheet yang memuat rincian biaya. Cocokkan 14 entri dengan daftar proposal.
- [ ] Tandai bagian pengeluaran, kategori, pemasukan, sponsor, subtotal, dan total. Periksa nama item yang terbungkus ke beberapa baris PDF dan spreadsheet dengan blok tabel berdampingan.
- [ ] Periksa cakupan sheet BOB dan apakah Fighter Fee BNG sudah terwakili di sheet utama. Tentukan bagian yang masuk dataset dan dokumentasikan alasannya. Periksa item bernama dengan nilai nol dan sepakati cara memperlakukan baris tersebut jika statusnya tidak jelas.
- [ ] Buat contoh acuan manual dari XLSX dan PDF yang memuat halaman atau sheet, kategori, nama item, serta baris yang dikecualikan. Cocokkan juga contoh kelompok KONSUMSI dan PERLENGKAPAN pada proposal dengan dokumen yang dirujuk.
- [ ] Tetapkan cakupan pembanding penelitian. Bila pembandingnya mencakup 14 dokumen, laporkan secara eksplisit bahwa lima di antaranya adalah dokumen simulasi. Bila “data asli” dimaksudkan sebagai dokumen kegiatan aktual, verifikasi asal dokumen dan sepakati cakupannya sebelum menetapkan hasil penelitian.

**Selesai saat** 14 berkas terinventarisasi, lokasi blok pengeluaran dan pengecualian tercatat per berkas, serta definisi dataset pembanding bisa dijelaskan.

## Tahap 2. Impor dataset sumber ke SQLite

**Berkas rencana.** Tambah `rab_analyzer/dataset.py`, `rab_analyzer/schema.sql`, dan `tests/test_dataset.py`. Daftarkan perintah impor melalui `rab_analyzer/__init__.py` dan gunakan koneksi yang ada di `rab_analyzer/db.py`.

- [ ] Siapkan uji ekstraksi untuk contoh dari Tahap 1, termasuk kategori di dua halaman PDF, item dengan nama beberapa baris, blok berdampingan, serta workbook dengan lebih dari satu sheet.
- [ ] Ekstrak sesuai struktur sumber yang sudah diaudit. Simpan identitas dokumen, jenis sumber, identitas kelompok, nama item sumber, kolom biaya yang tersedia, dan penunjuk ke halaman atau sheet/baris. Catat dokumen yang gagal dibaca atau menghasilkan nol baris valid.
- [ ] Tambahkan perintah `flask --app rab_analyzer prepare-dataset`. Validasi seluruh dataset sebelum mengganti hasil impor dalam satu transaksi SQLite. Laporkan jumlah dokumen dan baris sumber per dokumen.
- [ ] Jalankan impor dua kali dan cocokkan hasilnya. Uji juga satu kegagalan impor dan pastikan dataset yang berhasil disiapkan sebelumnya tetap bisa dibaca.

**Verifikasi.** Dari root proyek, jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py` dan `.\.venv\Scripts\python.exe -m flask --app rab_analyzer prepare-dataset`. Perintah impor melaporkan 14 dokumen dan hitungan yang konsisten dengan audit.

## Tahap 3. Preprocessing dan pembentukan transaksi

**Berkas rencana.** Tambah `rab_analyzer/preprocessing.py`, `rab_analyzer/transactions.py`, dan `tests/test_transactions.py`. Hubungkan preprocessing ke tahap persiapan dataset.

- [ ] Siapkan uji untuk alias nama, subtotal, baris kosong atau hanya berisi nol, item berbeda yang mirip, pengulangan dalam satu kelompok, dan kategori yang sama pada dua dokumen.
- [ ] Bersihkan teks dan seragamkan nama item yang terbukti bermakna sama, misalnya variasi ejaan T-Shirt Panitia. Pertahankan perbedaan yang bermakna, seperti Air Mineral 200 ml dan 600 ml. Simpan nama asli, nama hasil normalisasi, dan alasan baris dikecualikan.
- [ ] Standarkan penamaan kategori untuk tampilan sambil mempertahankan batas kelompok pengeluaran per dokumen. Bentuk transaksi dari item unik per kelompok dan keluarkan kelompok yang kosong setelah dibersihkan.
- [ ] Cocokkan daftar item dan jumlah transaksi dengan contoh acuan manual. Periksa bahwa pengulangan item di dokumen berbeda tetap dihitung pada transaksi masing-masing.

**Verifikasi.** Jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_transactions.py`. Setiap transaksi sumber dapat ditelusuri ke dokumen, kelompok, dan baris yang dipakai.

## Tahap 4. FP-Growth dan aturan asosiasi dari data sumber

**Berkas rencana.** Tambah `rab_analyzer/mining.py` dan `tests/test_mining.py`.

- [ ] Buat contoh hitung tangan dengan empat transaksi `{A,B}`, `{A,B}`, `{A}`, dan `{C}`. Uji bahwa support pasangan A dan B adalah 50%, confidence A → B sekitar 66,67%, dan lift sekitar 1,33. Uji juga arah B → A, batas minimum yang tepat, dataset kosong, dan hasil tanpa aturan.
- [ ] Ubah daftar transaksi menjadi matriks kehadiran boolean dan jalankan FP-Growth dengan minimum support. Keluarkan frequent itemset, support, dan jumlah transaksi yang mengandung setiap itemset.
- [ ] Bentuk aturan berarah dari frequent itemset. Keluarkan antecedent, consequent, support, confidence, dan lift. Validasi rentang masukan. Tangani kondisi tanpa pasangan atau tanpa aturan yang lolos sebagai hasil kosong yang valid.
- [ ] Jalankan analisis pada dataset pembanding yang sudah diperiksa. Verifikasi beberapa pola secara manual dari transaksi sumber. Untuk uji awal, gunakan minimum support 5% seperti contoh tampilan proposal. Catat minimum confidence dan kriteria lift yang dipakai, kemudian tetapkan nilai eksperimen sebelum mengambil hasil penelitian.

**Verifikasi.** Jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mining.py`. Angka contoh harus sesuai hitungan tangan dan ambang yang dipilih.

## Tahap 5. Bentuk transaksi sintetis

**Berkas rencana.** Tambah `rab_analyzer/synthetic.py`, `tests/test_synthetic.py`, dan bagian aturan pembentukan dalam `docs/dataset-audit.md`.

- [ ] Tentukan kombinasi berdasarkan kategori dan item yang tersedia setelah preprocessing. Catat dasar pemilihan kategori, jumlah yang dibentuk, dan aturan pembentukan.
- [ ] Terapkan aturan yang bisa diulang dengan hasil yang sama. Jika memakai pengacakan, catat dan gunakan seed yang sama untuk eksperimen. Beri ID, kategori, dan penanda sintetis pada setiap transaksi hasil.
- [ ] Validasi kesesuaian item dengan kategori, keunikan item di dalam transaksi, dan pengecualian salinan utuh dari kelompok sumber yang dijadikan acuan. Periksa kombinasi sintetis berulang agar frekuensinya tidak terangkat tanpa alasan metodologis.
- [ ] Pastikan lima dokumen berlabel simulasi tetap memiliki jejak sebagai dokumen sumber. Jumlah transaksi sintetis dihitung dari hasil tahap ini.

**Verifikasi.** Jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_synthetic.py`. Input dan aturan yang sama menghasilkan kumpulan sintetis yang sama, dengan asal yang bisa dibedakan dari transaksi berbasis dokumen.

## Tahap 6. Bandingkan dua skenario

**Berkas rencana.** Perluas `rab_analyzer/mining.py` dan `tests/test_mining.py`. Gunakan fungsi analisis yang sama untuk kedua skenario.

- [ ] Uji bahwa kedua skenario memakai parameter identik dan masing-masing menghitung support dengan jumlah transaksinya sendiri.
- [ ] Tampilkan jumlah transaksi, frequent itemset, dan aturan untuk masing-masing skenario. Cocokkan aturan berdasarkan pasangan antecedent dan consequent agar hasil bisa dibandingkan per aturan.
- [ ] Daftar pola yang bertahan, muncul, atau hilang. Untuk pola yang ada di kedua skenario, tampilkan perubahan support, confidence, dan lift. Beri label asal skenario pada pola yang baru muncul setelah penambahan data sintetis.
- [ ] Cek perbandingan pada dataset dengan hasil hitung tangan dan pada dataset penelitian. Simpan cakupan data dan konfigurasi eksperimen supaya hasil bisa dijalankan ulang.

**Verifikasi.** Jalankan kembali `test_mining.py`. Perubahan nilai pada contoh harus sesuai hitungan manual dengan penyebut tiap skenario.

## Tahap 7. Bangun tampilan website penelitian

**Berkas rencana.** Tambah `rab_analyzer/views.py` dan template `dataset.html`, `preprocessing.html`, `transactions.html`, `synthetic.html`, `itemsets.html`, `rules.html`, dan `comparison.html` di `rab_analyzer/templates/`. Gunakan layout `base.html` dan ubah `static/app.css` sesuai kebutuhan. Tambah `tests/test_web.py`.

- [ ] Buat halaman Dataset RAB dengan jenis event, asal, status pemrosesan, dan rincian pengeluaran. Di halaman Preprocessing dan Transaksi, tampilkan data sebelum dan sesudah pembersihan, pengecualian, serta detail satu kelompok yang menjadi satu transaksi.
- [ ] Buat tampilan Data Sintetis, Frequent Itemset, Aturan Asosiasi, dan Perbandingan. Tampilkan parameter yang dipakai, persentase dan rasio dengan label yang jelas, serta penanda dokumen simulasi dan transaksi sintetis.
- [ ] Tambahkan input minimum support dan minimum confidence pada tampilan analisis. Gunakan parameter terpilih untuk kedua skenario perbandingan. Tangani input di luar rentang, database belum diisi, dan hasil analisis kosong.
- [ ] Jalankan aplikasi lokal dan periksa alur dari memilih dokumen sampai membandingkan aturan. Uji bahwa halaman membaca dataset yang disiapkan dan perubahan parameter mengubah hasil ketika memang ada pola yang melewati ambang.

**Verifikasi.** Jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_web.py`, lalu jalankan Flask dan periksa tampilan di browser.

## Tahap 8. Validasi akhir dan siapkan bukti penelitian

**Berkas rencana.** Perbarui `README.md` dan buat catatan hasil eksperimen dalam `docs/hasil-eksperimen.md`.

- [ ] Dari SQLite yang baru, siapkan dataset menggunakan 14 berkas yang ada dan jalankan seluruh pengujian.
- [ ] Uji alur website dengan dataset yang sudah terisi dan cocokkan beberapa item, transaksi, serta aturan dengan baris sumber dan perhitungan manual.
- [ ] Catat cakupan dokumen, jumlah transaksi sumber dan sintetis, aturan pembuatan data sintetis, nilai ambang, serta tabel perbandingan. Ambil tangkapan layar hasil sistem untuk laporan penelitian.
- [ ] Jelaskan batas interpretasi hasil, khususnya pola yang muncul setelah penambahan transaksi sintetis dan cakupan dokumen simulasi.

**Verifikasi.** Jalankan `.\.venv\Scripts\python.exe -m unittest discover -s tests`. Pastikan persiapan dataset dan analisis ulang dengan cakupan, aturan, dan parameter yang sama menghasilkan angka yang sama.

## Milestone

| Milestone | Bukti yang dapat diperiksa |
| --- | --- |
| Dataset siap, Tahap 1–3 | Inventaris 14 berkas, hasil impor yang bisa diulang, contoh preprocessing dan transaksi yang cocok dengan dokumen sumber |
| Analisis teruji, Tahap 4–6 | Support, confidence, dan lift cocok dengan contoh hitung tangan, serta perbandingan dua skenario bisa diulang |
| Website dan bukti penelitian, Tahap 7–8 | Alur inspeksi data sampai perbandingan dapat dijalankan dari browser, dengan pengujian dan hasil eksperimen terdokumentasi |
