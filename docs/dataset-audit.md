# Audit dataset RAB Analyzer

RAB-01 · 13 Desember 2026

Audit ini memetakan bagian pengeluaran pada 14 dokumen yang tercantum di proposal. Lokasi di bawah memakai nomor baris Excel dan nomor halaman PDF mulai dari 1. Nomor seperti `2.3` adalah nomor item yang tercetak di tabel PDF. Jenis kegiatan dan judul dicocokkan dengan daftar sumber pada halaman PDF 6 dan 8 serta Gambar 4 pada halaman PDF 14. [Proposal penelitian](Proposal.pdf)

## Ringkasan inventaris

| Dokumen di repo | Kegiatan | Format | Penanda asal yang terlihat |
| --- | --- | --- | --- |
| [data/rab-event/BOB.xlsx](<../data/rab-event/BOB.xlsx>) | Battle of Bengawan · tinju | XLSX, 2 sheet | Anggaran BOB, tanpa label simulasi |
| [data/rab-event/BNG.xlsx](<../data/rab-event/BNG.xlsx>) | BNG Promotions · tinju | XLSX, 2 sheet | Rencana Anggaran Vol 4 B&G Jogja, tanpa label simulasi |
| [data/rab-event/BWG.xlsx](<../data/rab-event/BWG.xlsx>) | Boyolali Wani Gelut × Shaduk Jotosh · tinju dan kickboxing | XLSX, 1 sheet | Proposal kegiatan dan sponsorship, tanpa label simulasi |
| [data/rab-event/RAB Event Boxing WFN #1.pdf](<../data/rab-event/RAB Event Boxing WFN #1.pdf>) | Warga Fight Night 1 · tinju | PDF, 2 halaman | `Final Draft`, tanpa label simulasi |
| [data/rab-event/RAB Conference & Hackathon 2026.pdf](<../data/rab-event/RAB Conference & Hackathon 2026.pdf>) | Bandung Tech Summit & Hackathon 2026 · konferensi dan hackathon | PDF, 2 halaman | `Budget Proposal`, tanpa label simulasi |
| [data/rab-event/RAB Professional Boxing Championship.pdf](<../data/rab-event/RAB Professional Boxing Championship.pdf>) | Professional Boxing Championship – Night of Champions · tinju | PDF, 2 halaman | `Official Proposal`, tanpa label simulasi |
| [data/rab-event/RAB Amateur & Exhibition Boxing Fight.pdf](<../data/rab-event/RAB Amateur & Exhibition Boxing Fight.pdf>) | Amateur Boxing & Exhibition Fight Night · tinju | PDF, 2 halaman | `Budget Proposal`, tanpa label simulasi |
| [data/rab-event/RAB Kejuaraan Tinju Amatir SMA SMK Kota Madiun 2026.pdf](<../data/rab-event/RAB Kejuaraan Tinju Amatir SMA SMK Kota Madiun 2026.pdf>) | Kejuaraan Tinju Amatir Pelajar Kota Madiun 2026 · tinju | PDF, 2 halaman | `Pengajuan Proposal Rencana`, tanpa label simulasi |
| [data/rab-event/RAB Kejuaraan Tinju Amatir Pelajar Semarang (2 Hari - Under 100 Juta).pdf](<../data/rab-event/RAB Kejuaraan Tinju Amatir Pelajar Semarang (2 Hari - Under 100 Juta).pdf>) | Kejuaraan Tinju Amatir Pelajar Semarang · tinju | PDF, 1 halaman | `Skema: Efisien / Target Maks Rp 100 Juta`, tanpa label simulasi |
| [data/rab-simulasi/RAB_01_FunRun_2026.pdf](<../data/rab-simulasi/RAB_01_FunRun_2026.pdf>) | Bandung Fun Run 5K · lari | PDF, 2 halaman | Simulasi eksplisit |
| [data/rab-simulasi/RAB_02_Charity_Ride_2026.pdf](<../data/rab-simulasi/RAB_02_Charity_Ride_2026.pdf>) | Gowes Charity Ride · bersepeda | PDF, 2 halaman | Simulasi eksplisit |
| [data/rab-simulasi/RAB_03_Turnamen_Futsal_2026.pdf](<../data/rab-simulasi/RAB_03_Turnamen_Futsal_2026.pdf>) | Turnamen Futsal Antar-Kampus · futsal | PDF, 2 halaman | Simulasi eksplisit |
| [data/rab-simulasi/RAB_04_Open_Badminton_2026.pdf](<../data/rab-simulasi/RAB_04_Open_Badminton_2026.pdf>) | Open Badminton Championship · bulu tangkis | PDF, 2 halaman | Simulasi eksplisit |
| [data/rab-simulasi/RAB_05_Liga_Basket_3x3_2026.pdf](<../data/rab-simulasi/RAB_05_Liga_Basket_3x3_2026.pdf>) | Liga Basket 3x3 Pelajar · bola basket | PDF, 2 halaman | Simulasi eksplisit |

Kelima PDF simulasi memuat status **Budget Proposal (data simulasi)** pada halaman 1, watermark **SIMULASI**, serta footer di kedua halaman yang menyatakan nama, lokasi, dan angka fiktif. Untuk sembilan berkas lain, status di atas hanya mencatat penanda yang terlihat dalam dokumen. Asal faktual dan status pelaksanaan kegiatannya belum diverifikasi.

## Peta ekstraksi Excel

### BOB.xlsx · Battle of Bengawan

Gunakan sheet `PROPOSAL GMEET` sebagai acuan pembacaan awal karena Gambar 4 proposal menunjuk versi tersebut. Header ada di `B3:H3`. Kolom B menyimpan kategori, C nama item, E volume, F satuan, G harga satuan, dan H total. Kategori hanya tertulis di baris awal kelompok.

| Kelompok | Baris | Contoh sebelum pembersihan |
| --- | --- | --- |
| PRODUKSI | 4–18 | `C4` GOR WARGA, `C10` LIGHTING, `C11` SOUND, `C14` MEJA |
| MEDIA/MARKETING | 21–30 | `C21` PRINT, `C25` DESIGNER, `C26` FOTOGRAFER |
| MERCHANDISE | 32–38 | `C32` GELANG TIKET, `C36` T-Shirt panitia |
| ADMINISTRASI | 40–45 | `C40` Kertas HVS, `C42` Sewa Printer, `C45` TD |
| SALARY | 47–51 | `C47` Salary Volunteer, `C48` Salary Wasit |
| KONSUMSI | 53–57 | `C53` Air Mineral 200ml, `C54` Air Mineral 600ml, `C56` Makan Hari H |
| BIAYA TAK TERDUGA | 59 | `B59` nama pos dan `H59` Rp5.000.000, kolom C kosong |

- **Keluarkan dari daftar item.** Header, baris pemisah 19–20, 31, 39, 46, 52, 58, 60 yang tidak berisi nama item, total di baris 61, dan blok angka `J30:L30` di luar tabel biaya.
- **Tandai untuk keputusan preprocessing.** Baris 22–24 dan 28 tetap punya nama dan harga satuan, tetapi kuantitas serta totalnya 0. Simpan jejaknya sebagai kandidat nol. Baris 59 adalah pos cadangan berbiaya dengan label di kolom kategori dan tanpa nama item tersendiri. Perlakuannya perlu eksplisit, terutama karena beberapa PDF memiliki baris contingency yang eksplisit.
- **Versi alternatif.** `PROPOSAL JAHAT` berisi blok `B:H` dan `J:P` dengan header baris 3. Blok kiri berisi item `C4:C32` tanpa kategori terisi. Blok kanan memiliki KONSUMSI (`J4`, item 4–8), ADMINISTRASI (`J10`, item 10–14), SALARY (`J16`, item 16–19), MARCHENDISE (`J22`, item 22–24), dan cadangan (`J26`, tanpa nama item di K). Baris 54 dan `K62` adalah total. Banyak item berulang dari GMEET, dengan perubahan kategori atau biaya. Contohnya konsumsi `C53:C57` di GMEET muncul lagi di `K4:K8`. Perlakukan sebagai versi alternatif dari dokumen BOB yang sama dan keluarkan dari ekstraksi awal agar tidak menghitung ulang item dalam versi lain.
- **Cek angka.** Nilai cache total GMEET di `H61` adalah Rp79.830.000 dan total JAHAT di `K62` Rp74.530.000. Gambar 4 menampilkan angka BOB yang berbeda. Untuk pemeriksaan sumber, gunakan angka pada sel sheet yang dipilih. `TD` juga muncul di dua kategori GMEET (`C18` dan `C45`). Simpan masing-masing di kelompok asalnya.

### BNG.xlsx · BNG Promotions

Sheet `RAB` memuat pengeluaran di blok kiri `A:G` dan pemasukan di sebelah kanan `I:P`. Nama baris pengeluaran ada di B, kuantitas C, harga D, total E. Sebagian item hanya mengisi nilai E. Kolom F–G memuat informasi pendukung atau keterangan, bukan nama item.

| Kelompok | Header | Baris kandidat | Contoh |
| --- | --- | --- | --- |
| TIM INTI | 6 | 7–14 | `B9` BDS Lead, `B10` Marketing Lead |
| FREELANCE/Tim tambahan HARI H | 16 | 17–21 | `B17` Fotografer, `B19` MC |
| TIM VOLUNTEER | 23 | 24–25 | `B24` Operations, `B25` Public Relations (keduanya nol) |
| FIGHTER (VARIABLE COST) | 27 | 28–31 | `B28` Bayaran fighter (total nol), `B29` BPJS Fighter |
| IZIN & KEAMANAN | 33 | 34–37 | `B34` Sanctioning Body, `B36` Medis |
| SEWA BARANG & PERALATAN HARI H | 39 | 40–45 | `B40` Venue, `B41` Ring, `B44` Sound dan genset |
| BELANJA KEBUTUHAN EVENT (VARIABLE COST) | 47 | 48–52 | `B48` Gelang tiket, `B50` Cocard panitia (total nol) |
| BELANJA INVENTARIS | 54 | 55–57 | `B55` Timbangan, `B56` Lakban (biaya kosong) |
| OPERATIONS COST | 59 | 60–63 | `B60` Meeting (Konsumsi), `B61` Transportasi (tanda strip di E) |
| BUDGET MARKETING | 65 | 66–68 | `B68` Cetak Flyer, `B66` Ads (biaya kosong) |

- **Keluarkan dari daftar item.** Header dan subtotal baris 15, 22, 26, 32, 38, 46, 53, 58, 64, 69. Baris 70 adalah total Rp40.405.000. Baris 71 berlabel `OVERHEAD` dengan rumus `E70*115%` yang menghasilkan total setelah kenaikan, Rp46.465.750. Keduanya rekap. Keluarkan blok kanan `I:P` yang berisi sponsor, tiket, registrasi, dan rangkuman, serta `R47:T52` yang berisi rekap lain.
- **Tandai untuk keputusan preprocessing.** Nama dengan total eksplisit nol ada pada baris 24–25, 28, 50–52. Nama dengan biaya kosong ada pada baris 7–8, 13–14, 30–31, 49, 55–57, 60, 62–63, 66–67. Baris 61 berisi tanda strip. Simpan perbedaan nol, kosong, dan strip. Untuk analisis, putuskan apakah nama-nama ini adalah kebutuhan yang benar-benar direncanakan atau sekadar tempat pengisian.
- **Sheet Fighter Fee.** Header di `A4:F4`. Baris 5–18 adalah 14 partai. Kolom C dan D memuat nominal fee petinju, E bonus menang, F total per partai. Baris 19–20 memuat dua bonus khusus. `F21` menjumlahkan `F5:F20` menjadi Rp26.500.000. Kolom nomor dan label partai mengidentifikasi pertandingan. Total per partai dan total sheet adalah penjumlahan biaya.
- **Hubungan kedua sheet.** `RAB!E28` bernilai 0 dan tidak mengambil nilai dari sheet Fighter Fee. `RAB!E32` menjumlahkan baris 28–31 menjadi Rp1.680.000 dari BPJS Fighter. `RAB!E70` hanya menjumlahkan subtotal sheet RAB, sehingga Rp26.500.000 belum terwakili di total itu. Gambar 4 mencantumkan kedua sheet. Simpan Fighter Fee sebagai bukti pengeluaran pendukung. Jika dimasukkan ke transaksi, petakan ke kelompok fighter BNG dengan item biaya seperti bayaran dan bonus, lalu kaitkan dengan placeholder `B28` agar tidak muncul dua kali. Keputusan pemetaan final menunggu konfirmasi adanya skema fee yang memang dipakai untuk penelitian.

### BWG.xlsx · Boyolali Wani Gelut

Sheet `Table 1` memuat judul RAB di baris 63 dan pengeluaran rinci pada baris 65–125. Baris 96 mengulang header. Banyak sel digabung dan beberapa nama item berbagi satu sel dengan kategori atau dengan nama lain.

| Kelompok sesuai urutan sumber | Lokasi | Contoh dan cara membacanya |
| --- | --- | --- |
| A · DEKORASI | `A65`, `O65`, biaya di `R66:R79` dan `V66:V79` | Sewa Venue, Welcome Gate, Sound System. Nama dirangkai dalam satu sel `A65`. Empat belas nilai pada `V66:V79` berjumlah Rp46.500.000, cocok dengan subtotal `X65`. Pemetaan nama ke tiap biaya perlu dicocokkan manual karena daftar volume dan nama tidak tersimpan sebagai baris tabel yang sejajar. |
| B · RING | Header `C80`, item `C81:C85` | Bongkar Pasang, Transport, MMT, Ember, Kain Pel. `C80` adalah label kelompok. |
| C · PERLENGKAPAN | Header `C86`, `C87:C89` dan `A90:A92` | Glove, Headguard, Shinguard di C87–89. Plaster dan Handuk adalah dua nama dalam A90. Biayanya masing-masing ada di V91 dan V92. |
| D · KONSUMSI | Header `C97`, item `C98:C102` | Air Mineral 200ml, Air Mineral 600ml, Makan H-1, Makan Hari-H, Makan Tamu. Sebagian satuan dan harga menyatu di O98–101. |
| E · ADMINISTRASI | `C103:C111` | `C103` memuat label kelompok sekaligus Medali. Contoh lain Piagam dan Meja Juri. Nilai `A115` Rp7.200.000 cocok dengan jumlah `V103:V111` dan dicatat sebagai subtotal. |
| F · SALARY-SALARY | `C112:C113`, `A114`, `A116` | `C112` memuat label kelompok serta Salary Wasit. `A114` memuat Medis bersama angka 4. `A116` memuat BPJS, Master of Ceremony (MC), Sologuard, dan Polsek. Empat nominal rinci di `W116` dan subtotal di `Z116`. |
| G · MARCHENDISE | Header `C117`, item `C118:C120` | T-Shirt Panitia, T-Shirt Referee, T-Shirt MC dan CSR. |
| H · MARCHENDISE | Header `C121`, item `C122:C124` | Fotografer, Videografer, Drone. Identitas kelompok H tetap terpisah dari G meskipun ejaan labelnya sama. |
| I · BIAYA TAK TERDUGA | `C125`, `V125`, `Y125` | Pos cadangan Rp4.000.000 dengan label sekaligus nama pos. Catat keputusan apakah pos ini masuk sebagai item ketika menyamakan perlakuannya dengan BOB. |

- **Keluarkan dari daftar item.** Baris 1–62 berisi pengantar, panitia dan rundown. Baris 63–64, header berulang 96, header kategori murni, kolom subtotal `Y`/`Z`, subtotal lepas `A115`, dan total baris 126 bukan item pengeluaran. Di luar tabel, baris 130–173 memuat penawaran sponsorship, termasuk daftar calon kontribusi barang dan jasa pada 154–160. Baris 175 ke bawah memuat lampiran surat. Contoh sponsor Konsumsi di baris 155–156 perlu dikecualikan walaupun nama kelompoknya mirip dengan pengeluaran asli di baris 97–102.
- **Rekonsiliasi proposal.** Lima item Konsumsi di halaman PDF 10 cocok dengan lima sel C98–C102 setelah spasi dirapikan. Lima item Perlengkapan cocok dengan tiga sel C87–C89 dan dua nama di A90. `V91` Rp160.000 dan `V92` Rp50.000 mendukung pemetaan Plaster lalu Handuk. Uji kedua kelompok ini pada tahap ekstraksi. BOB punya kombinasi Konsumsi yang mirip, tetapi bukti kelompok BWG harus tetap mengarah ke BWG.

## Peta ekstraksi PDF

Semua 11 PDF memiliki tabel dengan teks yang bisa diekstrak. Gunakan segmen berjudul sebagai batas kelompok dan nomor detail di kolom **NO** sebagai penunjuk item. Setiap segmen selesai pada halaman yang sama dalam kumpulan ini. Jika halaman berikutnya mempunyai tabel biaya, halaman itu mulai dengan nomor segmen baru. Halaman 2 Charity Ride dan Badminton hanya memuat ringkasan dan pemasukan.

Nama yang terbungkus tetap satu item. Pakai posisi teks dalam kolom dan batas baris tabel. Sebagai contoh, di Professional Boxing butir `1.2`, uraian tiga baris dimulai lebih tinggi daripada nomor dan nilai yang diratakan ke tengah sel. Pada PDF Fun Run, angka harga `3.500` pernah ikut terbaca ketika mencari nomor item dari teks polos. Posisikan pencarian ID di kolom **NO**. Pertahankan paket yang dicetak sebagai satu item, misalnya `Sound system & MC`, sampai aturan normalisasi menetapkan perlakuannya.

Pada semua PDF, keluarkan header kolom, metadata acara, subtotal, grand total, rekap pengeluaran, dan footer. Blok pemasukan seperti sponsor, tiket, registrasi, booth, dan hibah dikecualikan. Abaikan watermark `SIMULASI` sebagai teks tabel dan pertahankan maknanya sebagai atribut dokumen. Baris bernomor `Biaya tak terduga / contingency` di PDF adalah kandidat pengeluaran karena mempunyai uraian dan nilai tersendiri.

| PDF | Letak kelompok pengeluaran dan jumlah baris detail | Contoh item terlacak | Pengecualian khusus |
| --- | --- | --- | --- |
| **Event Boxing WFN #1** | Hlm. 1 · 1 Venue/Panggung/Ring, 2 Perangkat/Medis, 3 Hadiah/Akomodasi Fighter (13 baris). Hlm. 2 · 4 Publikasi/Media/Announcer, 5 Perizinan/Keamanan, 6 Operasional/Konsumsi (10). | Hlm. 1 `1.4` Sound System Standard + Mic Wireless, hlm. 2 `6.2` Air Mineral & Buah/Pisang Fighter. | Hlm. 2 · Rekapitulasi per segmen dan target pemasukan dari tiket, pendaftaran, sponsor, tenant. |
| **Conference & Hackathon 2026** | Hlm. 1 · 1 Venue/Panggung/Multimedia, 2 Konsumsi/Catering, 3 Pembicara/Juri/Akomodasi (13). Hlm. 2 · 4 Hadiah/Merchandise, 5 Pubdok/Dekorasi/Branding, 6 Perizinan/SDM/Operasional (9). | Hlm. 1 `1.2` Videotron LED Screen Main Stage (8m x 3m), hlm. 2 `4.2` Goodie Bag, T-Shirt Event, Lanyard & Name Tag Peserta. | Hlm. 2 · Rekap dan blok revenue termasuk Sponsor Main/Title, Sponsor Gold, tiket, serta booth. |
| **Professional Boxing Championship** | Hlm. 1 · 1 Ring/Venue/Produksi, 2 Fighter Purse/Sabuk, 3 Federasi/Wasit/Official (12). Hlm. 2 · 4 Medis/Keamanan VIP, 5 Peralatan/Press Conference/Operasional (7). | Hlm. 1 `1.2` Sewa Hall Indoor Arena & Air Conditioner Central (2 Hari Setup & Event), hlm. 2 `4.1` Ambulans Advance ICU Standby + Tim Medis Ring & Oksigen. | Hlm. 2 · Rekap, proyeksi pemasukan dari tiket/sponsor/hak siar, estimasi surplus. Hlm. 1 · Target Rp185.000.000 adalah metadata. Total rincian dan grand total hlm. 2 Rp233.600.000. |
| **Amateur & Exhibition Boxing Fight** | Hlm. 1 · 1 Venue/Ring/Sound, 2 Wasit/Official/Medis, 3 Perlengkapan/Headguard/Medali (12). Hlm. 2 · 4 Licensing/Perizinan/Security, 5 Promosi/Announcer/Operasional (7). | Hlm. 1 `3.2` Headguard Protector Merah/Biru (Pelindung Kepala Amatir), hlm. 2 `5.4` Konsumsi Panitia, Peserta Amatir, Wasit & Official. | Hlm. 2 · Rekap dan proyeksi biaya pendaftaran, tiket, sponsor, serta surplus. Label singkat event pada hlm. 1 adalah Rookie Boxing Fight Night. |
| **Kejuaraan Tinju Pelajar Kota Madiun** | Hlm. 1 · 1 Venue/Ring/Perlengkapan, 2 Honorarium/Wasit/Medis, 3 Hadiah/Tropi/Medali (13). Hlm. 2 · 4 Sound/Lighting/Publikasi, 5 Perizinan/Konsumsi/Kesekretariatan/Operasional (8). | Hlm. 1 `1.4` Pelindung Kepala (Headguard) & Pelindung Kemaluan (Groin Guard) Amatir, hlm. 2 `5.2` Konsumsi Wasit, Perangkat & Medis (30 Pax x 3 Hari x 2 Kali Makan). | Hlm. 2 · Rekap, hibah, sponsor, registrasi, tiket, dan surplus. Metadata hlm. 1 Rp128.500.000 berbeda dari total rincian dan grand total hlm. 2 Rp138.450.000. |
| **Kejuaraan Tinju Pelajar Semarang** | Hlm. 1 · 1 Venue/Ring/Perlengkapan, 2 Honorarium/Wasit/Medis, 3 Hadiah/Tropi/Medali, 4 Produksi/Perizinan/Konsumsi/Operasional (17). | Hlm. 1 `1.3` Sarung Tinju Tanding Amatir Approved (6 Pasang) & Headguard (4 Set), `4.3` Konsumsi Wasit, Perangkat, Medis & Panitia (40 Pax x 2 Hari). | Hlm. 1 · Metadata target, subtotal empat segmen dan grand total. Tidak ada tabel pemasukan. |
| **Fun Run 5K** | Hlm. 1 · 1 Area/Rute/Perlengkapan, 2 Konsumsi/Logistik, 3 Jersey/Medali/Hadiah, 4 Pubdok/Branding (15). Hlm. 2 · 5 SDM/Keamanan/Perizinan (5). | Hlm. 1 `2.2` Air mineral rute & finish, hlm. 2 `5.2` Tim medis & ambulans. | Hlm. 2 · Rekap, registrasi, sponsor dan booth expo. |
| **Charity Ride** | Hlm. 1 · 1 Area/Rute/Perlengkapan, 2 Konsumsi, 3 Jersey/Medali/Doorprize, 4 Pubdok/Branding, 5 SDM/Keamanan/Perizinan (18). | Hlm. 1 `1.2` Marshal, rambu & marka rute, `2.2` Makan siang finisher. | Hlm. 2 · Total, rekap, registrasi, sponsor dan booth. Nol item pengeluaran rinci pada halaman ini. |
| **Turnamen Futsal Antar-Kampus** | Hlm. 1 · 1 Lapangan/Perlengkapan, 2 Konsumsi, 3 Wasit/Panitia/Medis, 4 Hadiah/Merchandise, 5 Pubdok/Branding (16). Hlm. 2 · 6 Perizinan/Operasional (2). | Hlm. 1 `1.3` Bola pertandingan resmi, hlm. 2 `6.1` Perizinan & administrasi. | Hlm. 2 · Rekap, registrasi tim, sponsor dan booth kuliner. |
| **Open Badminton Championship** | Hlm. 1 · 1 GOR/Multimedia, 2 Shuttlecock/Perlengkapan, 3 Konsumsi, 4 Wasit/Panitia/Medis, 5 Hadiah/Merchandise, 6 Pubdok/Lain-lain (14). | Hlm. 1 `2.1` Shuttlecock turnamen (isi 12), `3.1` Konsumsi peserta & official (160 orang x 2 hari). | Total ada di hlm. 1. Hlm. 2 hanya rekap, registrasi, sponsor dan booth. |
| **Liga Basket 3x3 Pelajar** | Hlm. 1 · 1 Lapangan/Multimedia, 2 Konsumsi, 3 Wasit/Panitia/Medis, 4 Hadiah/Merchandise, 5 Pubdok/Branding (18). Hlm. 2 · 6 Perizinan/Operasional (2). | Hlm. 1 `1.3` Scoreboard & shot clock, `4.3` Bola resmi 3x3. | Hlm. 2 · Rekap, registrasi tim, sponsor dan booth. `4.3` tetap di kelompok Hadiah/Merchandise mengikuti tabel sumber. |

**Acuan pengujian PDF.** Kesebelas dokumen memuat **59 segmen rinci dan 211 baris item**, terdiri dari 31 segmen dan 121 baris di `rab-event` serta 28 segmen dan 90 baris di `rab-simulasi`. Angka ini adalah cek pembacaan sumber sebelum preprocessing dan sebelum memilih cakupan eksperimen. Jumlah nilai dari kolom biaya detail cocok dengan grand total yang tercetak pada masing-masing dari 11 PDF. Kolom volume, satuan, dan biaya membantu pemeriksaan. Contohnya pada WFN `6.1`, `30` orang dengan satuan `Pax x 2 Hari` menghasilkan Rp2.100.000 dari harga Rp35.000.

## Contoh uji minimal untuk tahap berikutnya

| Kasus | Masukan sumber | Hasil yang diharapkan |
| --- | --- | --- |
| Pemasukan berdampingan | BNG `RAB!B9:E9` dan `RAB!J9:N9` | `BDS Lead` masuk sebagai kandidat pengeluaran. `Presale` di blok pemasukan dikecualikan. |
| Nol bernama dan pemisah | BOB GMEET baris 19 dan 22 | Baris 19 dikecualikan karena tidak punya nama item. `STIKER SPONSOR` pada baris 22 dicatat dengan alasan perlu pemeriksaan karena bernama, tetapi kuantitas dan totalnya nol. |
| Nama bertumpuk dan subtotal berpindah | BWG `A90`, `V91:V92`, dan `A115` | Bentuk dua nama, Plaster dan Handuk, dalam kelompok C. Rp7.200.000 pada A115 dikecualikan dari item karena cocok dengan subtotal kelompok E. |
| Kelompok berlabel sama | BWG `C117:C124` | G memuat item pakaian. H memuat pekerjaan dokumentasi. Identitas kelompok tetap berbeda. |
| Perbedaan ejaan dan ukuran | BOB `C36` dan BWG `C118`. BWG `C98:C99` | `T-Shirt panitia` dan `T-Shirt Panitia` bisa diseragamkan. Air Mineral 200ml dan 600ml tetap dua item. |
| Deskripsi terbungkus | Professional Boxing hlm. 1 `1.2` | Satu nama lengkap `Sewa Hall Indoor Arena & Air Conditioner Central (2 Hari Setup & Event)` dengan jumlah Rp25.000.000. |
| ID item versus harga | Fun Run hlm. 1 `2.2` | Satu item `Air mineral rute & finish` dengan harga satuan Rp3.500. Nilai `3.500` tidak menambah baris baru. |
| Detail versus ringkasan | Badminton hlm. 1 dan 2 | Empat belas baris item di halaman 1. Halaman 2 menambah nol item walaupun kategori muncul lagi di rekap. |

## Keputusan penelitian yang masih terbuka

- **Arti “diolah masing-masing”.** Tunggu konfirmasi Pak Dedi apakah unit analisisnya satu file RAB, kelompok dokumen berdasarkan asalnya, perbandingan skenario, atau kombinasi beberapa cara tersebut. Inventaris 14 dokumen dapat dipakai untuk menyiapkan data sebelum unit analisis ditetapkan.
- **Cakupan data sintetis.** Menurut penjelasan penyusun, data sintetis berupa beberapa RAB yang ia rekayasa. Lima PDF memiliki bukti label simulasi. Konfirmasi apakah lima file ini seluruh data sintetis yang dimaksud dan apakah masih ada pembentukan transaksi tambahan seperti di metode proposal.
- **Cakupan pembanding.** Simpan penanda asal dan simulasi per file. Tetapkan file yang masuk tiap skenario setelah asal dan maksud pembimbing dikonfirmasi. Jumlah dokumen yang diaudit dan jumlah transaksi yang dipakai pada eksperimen dilaporkan sesuai cakupan masing-masing.
- **Kasus Excel yang memengaruhi hasil.** Konfirmasikan penggunaan Fighter Fee BNG, perlakuan nama item dengan volume atau biaya nol/kosong, serta perlakuan pos cadangan BOB/BWG. Cocokkan pemisahan nama Dekorasi BWG di `A65` sebelum memakainya sebagai acuan impor otomatis.
