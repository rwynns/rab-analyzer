# Hasil eksperimen RAB Analyzer

## Dataset dan metode

| Skenario | Dokumen | Kandidat pengeluaran | Transaksi |
| --- | ---: | ---: | ---: |
| RAB Asli (`rab-event`) | 9 (3 Excel dan 6 PDF) | 266 | 51 |
| RAB Sintetis (`rab-simulasi`) | 5 PDF simulasi | 90 | 28 |

Daftar nama dan status tiap berkas tersedia di [inventaris audit dataset](dataset-audit.md#ringkasan-inventaris). Lima PDF simulasi adalah RAB hasil rekayasa yang dikonfirmasi setelah konsultasi. Kedua skenario memakai sumber masing-masing.

Setiap kelompok pengeluaran yang memiliki setidaknya satu item siap pakai menjadi satu transaksi. Item yang namanya sama setelah preprocessing dihitung sekali per transaksi. Dari 356 kandidat, 314 siap pakai dan 42 masih perlu ditinjau. Kandidat tersebut tetap tersimpan bersama alasan dan lokasi sumber, sementara transaksi dibentuk dari baris berstatus `eligible`.

FP-Growth mencari itemset yang memenuhi minimum support. Aturan berarah juga harus memenuhi minimum confidence. Support adalah proporsi seluruh transaksi skenario yang memuat kedua sisi aturan. Confidence adalah proporsi transaksi yang memuat sisi kiri dan juga memuat sisi kanan. Lift adalah confidence dibagi support sisi kanan.

## Konfigurasi dan hasil

Baseline reproduksi memakai minimum support **5%** dan minimum confidence **60%**. Uji kepekaan menurunkan support ke **3%** dengan confidence tetap **60%**. Lift dilaporkan sebagai rasio dan tidak dipakai sebagai filter. Basis perhitungan support adalah 51 transaksi untuk RAB Asli dan 28 untuk RAB Sintetis. Ambang dan kriteria lift untuk laporan akhir masih menunggu keputusan pembimbing.

| Minimum support | Minimum confidence | Itemset asli | Aturan asli | Itemset sintetis | Aturan sintetis |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5% | 60% | 2 | 0 | 38 | 65 |
| 3% | 60% | 50 | 84 | 251 | 798 |

Pada kedua konfigurasi, tidak ada itemset atau aturan yang lolos di kedua skenario dengan nama dan arah yang sama. Jumlah pola berubah saat ambang support berubah. Pada ambang 5%, itemset harus muncul minimal 3 kali di RAB Asli dan 2 kali di RAB Sintetis. Pada ambang 3%, minimum itu menjadi 2 kali dan 1 kali. Karena cakupan dokumen dan penyebut berbeda, jumlah aturan saja tidak cukup untuk menyimpulkan bahwa satu skenario punya hubungan yang lebih kuat.

## Contoh aturan dan penelusuran sumber

### RAB Asli · fotografer → videografer

Kedua item muncul bersama pada **BNG, kelompok B16** (sheet `RAB`, sel `B17:B18`) dan **BWG, kelompok H** (sheet `Table 1`, sel `C122:C123`). Satu transaksi lain memuat fotografer tanpa videografer pada **BOB, kelompok B21** (sheet `PROPOSAL GMEET`, sel `C26`).

- Support = 2/51 = **3,92%**.
- Confidence = 2/3 = **66,67%**.
- Lift = (2/3) ÷ (2/51) = **17**.

Aturan ini tampil pada support 3% dan confidence 60%. Pada support 5%, jumlah dua kemunculan bersama belum mencapai minimum tiga.

### RAB Sintetis · digital ads campaign → tim foto & video dokumentasi

Kedua item muncul bersama pada **Fun Run** dan **Charity Ride** (halaman 1, item `4.1` dan `4.3`), serta **Futsal** dan **Basket 3x3** (halaman 1, item `5.1` dan `5.3`). **Badminton** menambah satu kemunculan dokumentasi tanpa digital ads (halaman 1, item `6.1`).

- Support = 4/28 = **14,29%**.
- Confidence = 4/4 = **100%**.
- Lift = 1 ÷ (5/28) = **5,6**.

## Cara mengulang

1. Siapkan aplikasi dan jalankan `prepare-dataset` sesuai [README](../README.md#impor-dataset-penelitian).
2. Di **Perbandingan**, masukkan minimum support **5** dan confidence **60**, lalu klik **Tampilkan**. Ulangi dengan support **3** dan confidence **60** untuk uji kepekaan.
3. Di **Aturan Asosiasi**, pilih **RAB Asli** dengan ambang **3 / 60** atau **RAB Sintetis** dengan ambang **5 / 60**, lalu cari aturan contoh di tabel.
4. Di **Pembentukan Transaksi**, pilih dokumen dan klik **Lihat baris sumber** pada kelompok yang dirujuk untuk memeriksa lokasi item.

Dua impor berturut-turut pada database uji baru menghasilkan daftar transaksi, itemset, aturan, dan metrik yang identik. Pemeriksaan integritas dan foreign key SQLite lulus, dan 38 pengujian otomatis lulus. Alur jejak sumber Excel dan PDF beserta tampilan aturan juga diperiksa di Chrome.

## Bukti tampilan

- [Perbandingan skenario pada baseline 5% dan 60%](screenshots/perbandingan-skenario.jpg)
- [Aturan asosiasi RAB Sintetis pada baseline 5% dan 60%](screenshots/aturan-asosiasi-sintetis.jpg)
