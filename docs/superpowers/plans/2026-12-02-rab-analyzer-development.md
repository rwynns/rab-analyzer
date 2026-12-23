# Rencana Development RAB Analyzer

> Kerjakan per ID task dan ikuti dependensinya. Setiap task punya hasil dan cara verifikasi sendiri. Saat mulai implementasi, gunakan alur skill `superpowers:executing-plans`.

Terakhir diperbarui 13 Desember 2026.

**Target.** Website penelitian yang membaca dokumen RAB, menunjukkan proses pembersihan data, menghitung pola pengeluaran dengan FP-Growth, dan membandingkan hasil sebelum dan sesudah penambahan transaksi sintetis.

**Cara menjalankan.** Siapkan dataset lokal dengan satu perintah, simpan data yang bisa ditelusuri di SQLite, lalu gunakan website Flask/Jinja yang sudah ada untuk memeriksa data dan menjalankan analisis.

**Acuan penelitian.** Metode dan contoh tampilan ada di halaman 8–15 PDF. [Proposal penelitian](../../Proposal.pdf)

## Posisi sekarang

- Aplikasi Flask sudah berjalan. `GET /` menghasilkan HTTP 200, Python lokal versi 3.13.3, dan `pip check` lulus. SQLite lokal belum punya tabel.
- Tampilan demo sudah punya layar Dataset, Preprocessing, Transaksi, Data Sintetis, FP-Growth, Aturan Asosiasi, dan Perbandingan. Data dan angka masih ditulis langsung di template, sementara kontrol di browser menyaring contoh tersebut. Form tambah dokumen hanya menambahkan nama berkas selama halaman terbuka.
- Ada **14 dokumen sumber**, terdiri dari 3 XLSX dan 6 PDF di `data/rab-event/` serta 5 PDF di `data/rab-simulasi/`. Kesebelas PDF memiliki teks yang bisa diekstrak. Ketepatan pembacaan tabel dan pembentukan kelompok masih perlu dibuktikan.
- Beberapa sumber perlu perhatian khusus. BOB punya dua sheet RAB dan proposal mencontohkan `PROPOSAL GMEET`. BNG punya blok pemasukan dan pengeluaran berdampingan serta sheet `Fighter Fee`. BWG mencampur tabel biaya dan narasi proposal.
- Pekerjaan yang sudah siap dipakai adalah kerangka aplikasi, tampilan, dan berkas sumber. Pekerjaan pertama yang masih terbuka adalah audit isi dataset.

## Cakupan dan aturan yang berlaku di semua task

- **Alur data** · Dokumen → baris biaya → item bersih → transaksi per kelompok → kombinasi yang sering muncul → aturan asosiasi → perbandingan dan tampilan hasil.
- **Unit transaksi** · Satu kelompok pengeluaran dalam satu dokumen menjadi satu transaksi. Dua kelompok bernama sama dari dokumen berbeda tetap menjadi dua transaksi. Lanjutan kelompok di halaman berikutnya tetap bagian dari kelompok yang sama.
- **Isi transaksi** · FP-Growth memakai kehadiran nama item yang sudah diseragamkan. Harga, volume, dan satuan dipakai untuk memeriksa sumber. Satu item unik muncul maksimum sekali di tiap transaksi.
- **Hasil pembacaan berkas** · Tiap baris menyimpan identitas dokumen dan asal dari inventaris, identitas serta label kelompok, nama item asli, nilai biaya bila tersedia, dan penunjuk sumber. Penunjuk XLSX berupa nama sheet dan nomor baris. Penunjuk PDF berupa halaman dan urutan baris dalam tabel. Pertahankan baris kandidat dari blok biaya untuk pemeriksaan di RAB-05.
- **Dua jenis simulasi** · Lima PDF simulasi adalah bagian dari inventaris dokumen sumber. Transaksi sintetis adalah kumpulan item tambahan yang dibuat sistem di RAB-08. Keduanya punya penanda asal tersendiri. Untuk pengembangan, pembanding awal memakai semua 14 dokumen dengan label **Data sumber (14 RAB)**. Definisi “data asli” untuk pelaporan diverifikasi di RAB-01. Bila cakupan penelitian berubah, simpan semua dokumen dalam inventaris dan catat subset yang dipakai.
- **Pengaturan analisis** · Gunakan parameter yang sama di kedua skenario. Simpan support dan confidence sebagai pecahan selama perhitungan, tampilkan sebagai persen, dan tampilkan lift sebagai rasio. Nilai awal demo 5% support dan 60% confidence bisa dipakai untuk eksplorasi. Tetapkan serta catat ambang final dan kriteria lift di RAB-09 sebelum menyimpulkan hasil eksperimen.
- **Cara memasukkan dataset** · Versi penelitian memakai impor 14 berkas dari folder lokal. Upload file bebas dan hosting publik berada di luar baseline pengembangan ini.
- **Cara cek hasil** · Gunakan contoh manual untuk memeriksa isi data, pengujian otomatis untuk aturan dan hitungan, lalu browser untuk alur lengkap. Jalankan perintah dari root repo menggunakan `.\.venv\Scripts\python.exe` di PowerShell. Contoh untuk menyiapkan data adalah `.\.venv\Scripts\python.exe -m flask --app rab_analyzer prepare-dataset`.

## Daftar task

| ID | Pekerjaan | Mulai setelah | Hasil yang bisa diperiksa |
| --- | --- | --- | --- |
| RAB-01 | Audit 14 dokumen dan cakupan penelitian | Bisa mulai | Inventaris, pengecualian, contoh acuan manual |
| RAB-02 | Ekstrak 3 dokumen XLSX | RAB-01 | Pengeluaran BOB, BNG, dan BWG dapat dibaca |
| RAB-03 | Ekstrak 11 dokumen PDF | RAB-01 | Pengeluaran tiap PDF dapat dibaca dan ditelusuri |
| RAB-04 | Simpan sumber di SQLite dan buat perintah impor | RAB-02, RAB-03 | Impor lengkap bisa dijalankan ulang |
| RAB-05 | Bersihkan nama item dan baris pengeluaran | RAB-04 | Data sebelum dan sesudah pembersihan bisa diperiksa |
| RAB-06 | Bentuk transaksi dari kelompok pengeluaran | RAB-05 | Daftar item unik per kelompok beserta asalnya |
| RAB-07 | Jalankan FP-Growth dan hitung aturan asosiasi | RAB-06 | Kombinasi, support, confidence, dan lift teruji |
| RAB-08 | Bentuk transaksi sintetis | RAB-06 | Transaksi buatan berlabel dan dapat dibuat ulang |
| RAB-09 | Bandingkan dua skenario penelitian | RAB-07, RAB-08 | Pola yang bertahan, muncul, hilang, dan berubah |
| RAB-10 | Hubungkan layar data dan proses ke backend | RAB-06, RAB-08 | Website menampilkan dokumen dan jejak transformasi |
| RAB-11 | Hubungkan layar hasil analisis ke backend | RAB-09, RAB-10 | Parameter di browser menjalankan analisis sungguhan |
| RAB-12 | Uji alur lengkap dan siapkan hasil penelitian | RAB-11 | Aplikasi siap didemokan dan hasil bisa diulang |

### RAB-01 · Audit 14 dokumen dan cakupan penelitian

**Hasil.** `docs/dataset-audit.md` berisi satu entri per berkas, format, jenis event, asal, area pengeluaran, pengecualian, dan contoh acuan.

- [ ] Cocokkan nama berkas dengan 14 sumber proposal. Tandai kelima dokumen yang menyatakan bahwa isinya simulasi.
- [ ] Catat sheet, blok, atau halaman yang memuat item dan kategori. Tandai pemasukan, sponsor, subtotal, total, narasi, item dengan nilai nol yang belum jelas, serta kemungkinan duplikasi.
- [ ] Periksa dua versi BOB, cakupan `Fighter Fee` BNG, dan batas tabel biaya BWG. Catat keputusan serta bukti lokasi baris. Catat kelompok PDF yang menerus ke halaman berikutnya dan nama item yang terbungkus beberapa baris.
- [ ] Rekonsiliasi contoh Konsumsi dan Perlengkapan di proposal dengan BWG. Catat contoh yang dipakai sebagai data uji, termasuk baris yang perlu dikecualikan. Dokumentasikan cakupan pembanding yang bisa dipertanggungjawabkan dan asal yang masih perlu dikonfirmasi.

**Selesai saat** seluruh 14 berkas punya acuan lokasi dan aturan ekstraksi, serta ada contoh pengeluaran dan pengecualian yang bisa diperiksa langsung dari XLSX dan PDF.

### RAB-02 · Ekstrak 3 dokumen XLSX

**Hasil.** Pembaca XLSX di `rab_analyzer/dataset_xlsx.py` dengan uji di `tests/test_dataset_xlsx.py`. Gunakan format hasil pembacaan yang ditetapkan di atas.

- [x] Baca BOB, BNG, dan BWG memakai aturan audit dan dependensi openpyxl yang sudah ada. Ambil blok pengeluaran yang relevan dan pisahkan setiap bagian berdasarkan batas tabel sumbernya.
- [x] Uji contoh dari setiap workbook, termasuk sheet alternatif BOB, blok pemasukan BNG yang berdampingan, dan bagian narasi BWG. Bila `Fighter Fee` masuk menurut audit, uji penelusuran asal dan perlakuannya sesuai aturan penghitungan.

Ekstraksi menghasilkan 49 kandidat BOB, 44 BNG, dan 52 BWG. Total numerik masing-masing cocok dengan total pengeluaran di tabel sumber. `Fighter Fee` BNG tetap berstatus bukti pendukung sesuai audit. Pasangan nama dan nominal pada blok Dekorasi BWG ditandai untuk verifikasi.

**Selesai saat** tiga workbook menghasilkan baris pengeluaran yang cocok dengan sampel manual dan tiap item bisa dilacak ke sheet dan baris. Jalankan `python -m unittest discover -s tests -p test_dataset_xlsx.py`.

### RAB-03 · Ekstrak 11 dokumen PDF

**Hasil.** Pembaca PDF di `rab_analyzer/dataset_pdf.py` dengan uji di `tests/test_dataset_pdf.py`. Gunakan format hasil pembacaan yang ditetapkan di atas. RAB-02 dan RAB-03 bisa dikerjakan dalam urutan mana pun.

- [x] Pakai pdfplumber yang sudah ada. Kelompokkan pembacaan berdasarkan format tabel yang ditemukan saat audit. Bawa identitas kategori ke halaman lanjutan dan satukan pecahan teks yang memang satu nama item.
- [x] Cocokkan sampel dari setiap PDF dengan acuan manual. Uji kasus tabel berulang lintas halaman, item panjang, dan PDF yang gagal menghasilkan baris pengeluaran.
- [x] Laporkan kegagalan dengan nama berkas dan lokasi saat memungkinkan. Periksa kolom item dan biaya yang berpotensi bergeser pada hasil ekstraksi.

Ekstraksi menghasilkan 211 kandidat dari 59 segmen. Total biaya cocok dengan grand total pada masing-masing PDF. Lima dokumen `rab-simulasi` menghasilkan 90 kandidat dan menjadi sumber skenario RAB Sintetis sesuai konfirmasi konsultasi.

**Selesai saat** sebelas PDF menghasilkan kelompok dan item yang bisa diperiksa kembali, termasuk lima dokumen berlabel simulasi. Jalankan `python -m unittest discover -s tests -p test_dataset_pdf.py`.

### RAB-04 · Simpan sumber di SQLite dan buat perintah impor

**Hasil.** Alur impor di `rab_analyzer/dataset.py`, skema awal di `rab_analyzer/schema.sql`, dan perintah `flask --app rab_analyzer prepare-dataset`. Gunakan koneksi dari `rab_analyzer/db.py`. Tambah uji impor di `tests/test_dataset.py`.

- [x] Hubungkan inventaris dan kedua pembaca. Simpan dokumen, bagian pengeluaran, dan baris sumber. Pertahankan referensi dokumen, kelompok, halaman atau sheet, serta nomor baris.
- [x] Validasi hasil semua dokumen sebelum mengganti isi dataset dalam satu transaksi SQLite. Laporkan jumlah dokumen serta baris per dokumen dan jelaskan berkas yang gagal.
- [x] Uji impor dua kali untuk memastikan hitungan konsisten dan tidak ada duplikasi. Simulasikan satu sumber gagal, lalu pastikan dataset terakhir yang valid masih tersedia.

Impor menyimpan 14 dokumen, 85 kelompok, dan 356 kandidat pengeluaran. Lima PDF RAB Sintetis tetap bertanda `rab-simulasi`. Pengujian mencakup pemulihan saat pembacaan sumber atau penulisan SQLite gagal.

**Selesai saat** database baru bisa diisi dengan 14 dokumen dalam satu perintah, hasilnya konsisten ketika dijalankan ulang, dan kegagalan tidak meninggalkan dataset setengah terisi. Jalankan `python -m unittest discover -s tests -p test_dataset.py`.

### RAB-05 · Bersihkan nama item dan baris pengeluaran

**Hasil.** Pembersihan di `rab_analyzer/preprocessing.py` dan uji di `tests/test_preprocessing.py`. Masukkan hasilnya ke alur `prepare-dataset` bersama data sumber agar pembaruan tetap satu kesatuan.

- [x] Bersihkan spasi dan variasi ejaan. Gunakan daftar alias yang bisa diperiksa berdasarkan temuan audit. Contoh uji merangkum `T-Shirt Panitia` dan `Tshirt Panitia` sebagai satu nama serta mempertahankan `Air Mineral 200ml` dan `Air Mineral 600ml` sebagai dua item.
- [x] Tandai subtotal, total, baris kosong, baris yang hanya berisi nol, dan data yang dikecualikan menurut audit. Simpan alasan pengecualian serta nama asli untuk penelusuran.
- [x] Rapikan label kategori untuk tampilan sambil mempertahankan identitas kelompok sumber. Cocokkan tabel sebelum dan sesudah dengan contoh manual.

`prepare-dataset` menyimpan hasil pembersihan bersama baris sumber dalam satu transaksi. Dari 356 kandidat, 314 berstatus `eligible` dan 42 berstatus `review`: 10 bernilai nol, 16 tanpa total, 2 pos cadangan Excel, dan 14 pasangan nama dan nominal Dekorasi BWG. Kandidat `review` menunggu keputusan penggunaan untuk transaksi. Header, subtotal, rekap dan pemisah yang sudah disaring pada tahap ekstraksi tidak menambah baris.

**Selesai saat** tiap perubahan nama dan pengecualian dapat dijelaskan dari baris sumbernya. Jalankan `python -m unittest discover -s tests -p test_preprocessing.py`.

### RAB-06 · Bentuk transaksi dari kelompok pengeluaran

**Hasil.** Pembentukan transaksi di `rab_analyzer/transactions.py` dan uji di `tests/test_transactions.py`. Jadikan kumpulan transaksi sumber yang sama sebagai input analisis dan tampilan.

- [x] Kelompokkan item lolos pembersihan berdasarkan identitas dokumen dan kelompok. Ambil item unik per transaksi dan abaikan kelompok yang kosong setelah pembersihan.
- [x] Uji tiga kondisi penting. Item yang berulang di satu kelompok tampil sekali. Dua dokumen dengan label kategori sama menghasilkan transaksi masing-masing. Satu kelompok yang menerus di dua halaman menghasilkan satu transaksi.
- [x] Telusuri hasil Konsumsi dan Perlengkapan BWG ke baris sumber yang diaudit. Catat total transaksi untuk cakupan yang ditetapkan.

Data `eligible` menghasilkan 79 transaksi: 51 RAB Asli (`rab-event`) dan 28 RAB Sintetis (`rab-simulasi`). Enam kelompok tanpa item `eligible` tidak membentuk transaksi. Perlengkapan BWG ditelusuri ke `C87:C89` serta nama gabungan di `A90` dengan biaya pada baris 91–92. Konsumsi BWG ditelusuri ke `C98:C102`.

**Selesai saat** daftar transaksi bisa dibentuk ulang dari data bersih, angkanya sesuai contoh cek manual, dan setiap transaksi masih punya asal dokumen serta kelompok. Jalankan `python -m unittest discover -s tests -p test_transactions.py`.

### RAB-07 · Jalankan FP-Growth dan hitung aturan asosiasi

**Hasil.** Fungsi analisis di `rab_analyzer/mining.py` dan uji di `tests/test_mining.py`. Input berupa kumpulan transaksi dan nilai ambang. Output mencakup jumlah transaksi, kombinasi, hitungan kemunculan, dan aturan berarah beserta metriknya.

- [x] Buat uji dengan transaksi `{A, B}, {A, B}, {A}, {C}`. Pasangan A dan B memiliki support 50%. Aturan A → B memiliki confidence sekitar 66,67% dan lift sekitar 1,33. Arah B → A memiliki confidence 100% dan lift sekitar 1,33.
- [x] Ubah transaksi menjadi matriks ada atau tidak ada, lalu jalankan FP-Growth memakai dependensi mlxtend. Bentuk aturan dengan support, confidence, dan lift. Terapkan ambang lengkap sebelum pembulatan tampilan.
- [x] Uji masukan kosong, hasil tanpa aturan, nilai batas yang tepat, dan parameter tidak valid. Terima minimum support di atas 0% sampai 100% dan confidence dari 0% sampai 100%.
- [x] Jalankan pada transaksi sumber dan periksa beberapa angka dengan menghitung keranjang terkait secara manual.

Dalam cek eksplorasi dengan minimum support 3% dan confidence 60%, pasangan fotografer dan videografer muncul bersama di BNG `B16` dan BWG `H`. Fotografer juga muncul sendiri di BOB `B21`. Aturan fotografer → videografer menghasilkan support `2/51` (3,92%), confidence `2/3` (66,67%) dan lift 17. Pada RAB Sintetis, digital ads campaign → tim foto & video dokumentasi muncul bersama pada 4 dari 28 transaksi. Dokumentasi juga muncul sendiri di Badminton. Support `4/28` (14,29%), confidence `4/4` (100%) dan lift `28/5` (5,6).

**Selesai saat** hasil analisis cocok dengan hitungan tangan dan dapat dijalankan tanpa bergantung pada halaman website. Jalankan `python -m unittest discover -s tests -p test_mining.py`.

### RAB-08 · Bentuk transaksi sintetis

**Hasil.** Pembentukan data sintetis di `rab_analyzer/synthetic.py`, uji di `tests/test_synthetic.py`, dan aturan yang dicatat di `docs/dataset-audit.md`.

- [ ] Tentukan kombinasi yang masuk akal berdasarkan kategori dan konteks acara di data bersih. Catat aturan, alasan, dan jumlah transaksi yang dihasilkan. Gunakan proses deterministik atau catat seed bila memakai pengacakan.
- [ ] Beri setiap transaksi ID dan penanda sintetis. Periksa item duplikat, kombinasi lintas kategori yang keliru, salinan utuh transaksi sumber, serta pengulangan kombinasi buatan.
- [ ] Jalankan dua kali dengan data dan aturan yang sama. Periksa bahwa transaksi sintetis identik dan lima dokumen sumber simulasi tetap bisa dikenali dari asal dokumennya.

**Selesai saat** kumpulan tambahan konsisten, jelas asalnya, dan masuk ke fungsi RAB-07 dengan struktur transaksi yang sama. Jalankan `python -m unittest discover -s tests -p test_synthetic.py`.

### RAB-09 · Bandingkan dua skenario penelitian

**Hasil.** Perbandingan di `rab_analyzer/mining.py` dan pengujian tambahan di `tests/test_mining.py`. Simpan parameter serta cakupan yang diperlukan untuk mengulang eksperimen.

- [ ] Jalankan fungsi yang sama untuk A, yaitu transaksi dari dokumen sumber, dan B, yaitu transaksi dari dokumen sumber ditambah transaksi sintetis. Kirim parameter sama, lalu hitung support dengan jumlah transaksi masing-masing skenario.
- [ ] Cocokkan kombinasi berdasarkan kumpulan item dan aturan berdasarkan sisi kiri serta sisi kanan. Tampilkan pola yang bertahan, muncul, atau hilang, serta perubahan metrik untuk pola yang ada di keduanya. Pola yang tidak lolos di suatu skenario tampil tanpa nilai untuk skenario tersebut.
- [ ] Uji penyebut dengan empat transaksi RAB-07 ditambah `{B, C}`. Support pasangan A dan B turun dari 50% ke 40%, confidence A → B tetap sekitar 66,67%, dan lift turun dari sekitar 1,33 ke 1,11. Tambah contoh batas ambang yang mengubah status pola.
- [ ] Jalankan kedua skenario pada data penelitian. Catat nilai ambang, kriteria lift, jumlah transaksi, dan perubahan hasil sebelum menetapkan eksperimen yang akan dilaporkan.

**Selesai saat** perbandingan dapat diulang dan perubahan angka dapat dijelaskan dengan transaksi serta parameter yang dipakai. Jalankan `python -m unittest discover -s tests -p test_mining.py`.

### RAB-10 · Hubungkan layar data dan proses ke backend

**Hasil.** Halaman Dataset, Preprocessing, Transaksi, dan Data Sintetis membaca data dari backend Flask/Jinja. Gunakan layout dan gaya demo yang sudah ada.

- [ ] Buat halaman Dataset yang menampilkan asal dokumen, kategori event, dan rincian biaya yang bisa dilacak. Ganti aksi tambah dokumen demo dengan petunjuk impor lokal.
- [ ] Tampilkan nama sebelum dan sesudah pembersihan, pengecualian baris, isi transaksi per kelompok, serta penanda dokumen simulasi dan transaksi sintetis.
- [ ] Tambahkan uji halaman dengan database uji berisi data yang diketahui. Uji juga database baru dan pastikan pengguna melihat petunjuk persiapan dataset.

**Selesai saat** pengguna bisa mulai dari satu dokumen, melihat barisnya, dan mengikuti perubahan sampai menjadi satu atau beberapa transaksi. Jalankan `python -m unittest discover -s tests -p test_web.py` dan cek layar di browser.

### RAB-11 · Hubungkan layar hasil analisis ke backend

**Hasil.** Layar Frequent Itemset, Aturan Asosiasi, dan Perbandingan memakai fungsi analisis RAB-07 dan RAB-09. Hapus angka dan filter demo yang sudah digantikan.

- [ ] Sambungkan pilihan skenario dan input ambang ke backend. Gunakan angka persentase di form dan konversi sekali ke pecahan untuk analisis.
- [ ] Tampilkan konfigurasi, jumlah transaksi, tabel frequent itemset, aturan, perubahan pola, support, confidence, dan lift. Buat pesan yang jelas untuk parameter di luar rentang, dataset belum siap, dan hasil yang kosong.
- [ ] Uji perubahan ambang memakai transaksi kecil dengan hasil yang diketahui. Cocokkan tabel web dengan output backend dan cek kontrol lewat browser desktop dan mobile.

**Selesai saat** perubahan parameter benar-benar menghitung ulang hasil, dan halaman perbandingan memakai pengaturan yang sama untuk dua skenario. Jalankan `python -m unittest discover -s tests -p test_web.py`.

### RAB-12 · Uji alur lengkap dan siapkan hasil penelitian

**Hasil.** `README.md` berisi petunjuk setup, impor, analisis, dan tes. `docs/hasil-eksperimen.md` berisi metode dan hasil yang bisa dijalankan ulang.

- [ ] Mulai dari database uji yang kosong, isi dari dokumen lokal, lalu jalankan seluruh pengujian dengan `python -m unittest discover -s tests`.
- [ ] Buka website dengan dataset yang terisi. Telusuri beberapa baris dari XLSX dan PDF ke preprocessing, transaksi, dan aturan. Cocokkan hitungan metrik contoh dengan perhitungan manual.
- [ ] Catat dokumen yang dianalisis, status simulasinya, jumlah transaksi tiap skenario, aturan sintetis, pengaturan final, contoh pola, dan hasil perbandingan. Bedakan temuan dari dokumen sumber dan pola yang baru terlihat setelah transaksi buatan ditambahkan.
- [ ] Ulangi eksperimen dengan parameter sama dan cek hasilnya konsisten. Ambil tangkapan layar dari sistem yang sudah terhubung ke hasil nyata untuk laporan atau demo.

**Selesai saat** orang lain bisa mengikuti README dari database kosong hingga melihat hasil yang sama dan menelusuri contoh aturan kembali ke transaksi.

## Cara memberikan task

Gunakan ID dari tabel. Contoh yang bisa langsung dikirim:

> Kerjakan RAB-01 dari rencana development RAB Analyzer. Audit semua 14 dokumen, catat lokasi kelompok pengeluaran dan pengecualian di `docs/dataset-audit.md`, lalu laporkan keputusan data yang masih perlu dikonfirmasi. Berhenti setelah RAB-01 selesai.

> Kerjakan RAB-07 saja. Pakai transaksi dari RAB-06, implementasikan FP-Growth dan aturan asosiasi, lalu verifikasi support, confidence, dan lift dengan contoh hitung tangan di rencana.
