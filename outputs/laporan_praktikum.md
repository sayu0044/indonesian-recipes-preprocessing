# Laporan Praktikum Preprocessing Dataset Resep Makanan Indonesia

## 1. Judul Praktikum

Text Preprocessing, Normalisasi, dan Pengelompokan Dataset Resep Makanan Indonesia Berdasarkan Asal Daerah.

## 2. Tujuan Praktikum

Praktikum ini bertujuan untuk membaca dataset resep makanan Indonesia, membersihkan teks, melakukan tokenisasi, menghapus stopword, melakukan stemming opsional, menormalisasi istilah bahan makanan, dan mengelompokkan resep berdasarkan asal daerah.

## 3. Deskripsi Dataset

Dataset yang digunakan adalah `indonesian recipes all.xlsx`. Dataset memiliki 9812 baris dan 5 kolom. Jumlah data setelah preprocessing tetap 9812 baris, sehingga tidak ada baris yang hilang selama proses pengolahan.

Ringkasan metrik:

| metrik | nilai |
| --- | --- |
| Jumlah baris dataset | 9812 |
| Jumlah kolom dataset | 5 |
| Jumlah asal daerah unik | 27 |
| Jumlah stopword | 72 |
| Jumlah aturan normalisasi | 34 |
| Stemming aktif | Tidak |

Missing value awal dataset:

| index | jumlah_missing |
| --- | --- |
| judul | 0 |
| bahan | 0 |
| langkah | 56 |
| link | 8 |
| asal | 0 |

## 4. Penjelasan Kolom Dataset

- `judul`: nama makanan atau resep.
- `bahan`: daftar bahan makanan.
- `langkah`: langkah memasak.
- `link`: sumber resep.
- `asal`: asal daerah makanan.

## 5. Tahapan Preprocessing

### Case Folding

Semua teks pada kolom `judul`, `bahan`, dan `langkah` diubah menjadi huruf kecil agar bentuk kata menjadi seragam. Contohnya, `Cabe Merah` menjadi `cabe merah`.

### Cleaning

Cleaning dilakukan untuk menghapus URL, simbol yang tidak diperlukan, emoji, angka, tanda baca berlebihan, karakter aneh, dan spasi ganda. Cleaning dibuat tetap sederhana agar informasi penting seperti nama bahan makanan tidak ikut hilang.

### Tokenizing

Teks yang sudah bersih dipecah menjadi daftar kata atau token. Hasil tokenisasi disimpan pada kolom `tokens`.

### Stopword Removal

Token yang termasuk kata umum dan kurang penting dihapus menggunakan kamus stopword buatan sendiri. Hasilnya disimpan pada kolom `tokens_filtered`.

### Stemming

Stemming disediakan sebagai opsi melalui konstanta `USE_STEMMING`. Pada hasil ini stemming dibuat nonaktif secara default agar nama bahan makanan tetap natural. Karena itu, kolom `tokens_stemmed` berisi hasil yang sama dengan `tokens_filtered`.

## 6. Penjelasan Kamus Stopword

Kamus stopword berisi kata umum bahasa Indonesia, kata kerja memasak, dan satuan takaran yang sering muncul pada resep tetapi kurang membantu untuk pengelompokan bahan. Contohnya adalah `dan`, `yang`, `di`, `masukkan`, `tambahkan`, `aduk`, `goreng`, `secukupnya`, `sdt`, dan `sdm`. Kamus stopword disimpan pada `outputs/kamus_stopword.txt`.

## 7. Penjelasan Kamus Normalisasi

Kamus normalisasi digunakan untuk menyamakan istilah bahan yang memiliki makna sama tetapi ditulis berbeda. Kamus ini mencakup kata tunggal dan frasa, sehingga variasi seperti singkatan atau nama bahan yang lebih panjang dapat diseragamkan. Kamus normalisasi disimpan pada `outputs/kamus_normalisasi.csv`.

## 8. Contoh Normalisasi Kata

Contoh normalisasi yang digunakan:

- `cabai`, `cabe`, `cabai merah keriting`, dan `cabe merah` menjadi `cabai`.
- `sereh` menjadi `serai`.
- `laos` menjadi `lengkuas`.
- `bw merah` dan `bamer` menjadi `bawang merah`.
- `bw putih` dan `baput` menjadi `bawang putih`.

## 9. Hasil Sebelum dan Sesudah Preprocessing

Contoh hasil pengolahan:

| judul | asal | teks_awal_preview | tokens_filtered_preview | teks_normalisasi_preview |
| --- | --- | --- | --- | --- |
| Asam Padeh Ikan | aceh | Asam Padeh Ikan kepala kakap dan tulangannya, jeruk nipis, ambil airnya, kecap ikan, minyak goreng, air, Garam dan kaldu ayam bubuk, bawang merah, bawang put... | asam padeh ikan kepala kakap tulangannya jeruk nipis airnya kecap ikan minyak garam kaldu ayam bubuk bawang merah bawang putih kemiri kunyit cabe merah besar... | asam padeh ikan kepala kakap tulangannya jeruk nipis airnya kecap ikan minyak garam kaldu ayam bawang merah bawang putih kemiri kunyit cabai cabai lengkuas t... |
| Asam padeh ikan tongkol | aceh | Asam padeh ikan tongkol ikan tongkol, cabe merah, cabe rawit, Nawang putih, bawang merah, lengkuas, kunyit, jahe, sereh, daun salam, asam kandis, Garam, air,... | asam padeh ikan tongkol ikan tongkol cabe merah cabe rawit nawang putih bawang merah lengkuas kunyit jahe sereh daun salam asam kandis garam penyedap rasa gu... | asam padeh ikan tongkol ikan tongkol cabai cabai rawit nawang putih bawang merah lengkuas kunyit jahe serai daun salam asam kandis garam penyedap gula cabai... |
| Asam Padeh Daging | aceh | Asam Padeh Daging daging sapi, kentang, air minum, cabai merah, bw merah, bw putih, jahe, ketumbar bubuk, daun salam, daun jeruk, sereh, laos, asam kandis, G... | asam padeh daging daging sapi kentang minum cabai merah bw merah bw putih jahe ketumbar bubuk daun salam daun jeruk sereh laos asam kandis garam penyedap min... | asam padeh daging daging sapi kentang minum cabai bawang merah bawang putih jahe ketumbar bubuk daun salam daun jeruk serai lengkuas asam kandis garam penyed... |
| Asam Padeh Ikan Padang | aceh | Asam Padeh Ikan Padang ikan padang, tomat, garam, kaldu bubuk, air, daun salam, daun kunyit, daun jeruk, daun ruku-ruku, cabe merah, kunyit, jahe, bawang put... | asam padeh ikan padang ikan padang tomat garam kaldu bubuk daun salam daun kunyit daun jeruk daun ruku-ruku cabe merah kunyit jahe bawang putih bawang merah... | asam padeh ikan padang ikan padang tomat garam kaldu daun salam daun kunyit daun jeruk daun ruku-ruku cabai kunyit jahe bawang putih bawang merah ketumbar bu... |
| Ayam Tangkap (Aceh) | aceh | Ayam Tangkap (Aceh) ayam, daun pandan ikat simpul, daun kari, lengkuas, air asam jawa, air kelapa, garam, bawang putih, ketumbar, merica butiran, kunyit, dau... | ayam tangkap aceh ayam daun pandan ikat simpul daun kari lengkuas asam jawa kelapa garam bawang putih ketumbar merica butiran kunyit daun kari petiki daunnya... | ayam tangkap aceh ayam daun pandan ikat simpul daun kari lengkuas asam kelapa garam bawang putih ketumbar merica butiran kunyit daun kari petiki daunnya daun... |

Tabel di atas memakai preview agar mudah dibaca. File perbandingan lengkap disimpan pada `outputs/hasil_sebelum_sesudah_preprocessing.csv`, sedangkan versi ringkas disimpan pada `outputs/hasil_ringkas_mudah_dibaca.csv`.

## 10. Hasil Pengelompokan Makanan Berdasarkan Asal Daerah

Berikut 10 daerah dengan jumlah resep terbanyak:

| asal | jumlah_resep | contoh_judul | kata_sering_muncul |
| --- | --- | --- | --- |
| sulawesi utara | 989 | Ayam woku kemangi; Ayam Woku; Ayam Woku; Ayam Woku Khas Manado; Sup Brenebon | daun (5246), ayam (3629), bawang (3391), bumbu (2569), jeruk (2283), cabai (2185), kemangi (1983), garam (1840), merah (1553), serai (1524) |
| jawa tengah | 988 | Krengsengan Kambing; Krengsengan Daging Sapi; Opor Ayam Bakar; Pecel Jateng dengan Kecombrang; Krengsengan Daging Sapi | bawang (2791), daun (2727), bumbu (2708), ayam (2528), garam (1810), santan (1642), merah (1635), gula (1491), putih (1388), salam (1268) |
| jawa barat | 987 | Pepes Ikan Cakalang; Pepes Tahu Udang; Pepes Ikan Nila; PEPES AYAM khas sunda; Pepes Tahu Jamur Pindang Kemangi | daun (3770), bawang (2734), bumbu (2151), cabai (1959), ikan (1623), garam (1520), merah (1502), putih (1449), pisang (1263), pepes (1251) |
| sumatera barat | 985 | Cumi Lado Mudo; Terong lado mudo; Rendang; Asam Padeh Ikan; Abon rendang ayam | bumbu (2872), daun (2721), bawang (2382), daging (1850), cabai (1623), santan (1615), garam (1586), merah (1436), rendang (1389), jeruk (1269) |
| DIY | 982 | Krengsengan Sapi; Gudeg Nangka Telur (dimasak dengan Teh); 242. Gudeg Aroma Teh; Gudeg Aroma Teh; 17. Gudeg Nangka Teh Celup | daun (2816), bawang (2699), bumbu (2581), cabai (1884), merah (1879), garam (1771), gula (1695), putih (1381), salam (1271), jeruk (1238) |
| jawa timur | 981 | Krengsengan Sapi; Krengsengan Rempelo dan Hati Ayam Nostalgia; Krengsengan Daging Sapi (Kids Friendly); Sego Gudangan (nasi urap); Rawon daging bumbu instan soto | bawang (2826), bumbu (2630), daun (2520), garam (1708), cabai (1456), merah (1426), gula (1343), daging (1331), putih (1312), jeruk (1148) |
| bali | 844 | Sambal bajak jengkol+ayam sisit; 87. Plecing Kangkung; Betutu enak pas di lidah üòõ; Sayur Jukut Bejek / Plecing Kacang Panjang; Ayam Betutu Super Pedas | ayam (2290), bawang (1969), bumbu (1915), cabai (1801), garam (1690), jeruk (1416), merah (1321), daun (1264), gula (1149), kangkung (1129) |
| aceh | 494 | Asam Padeh Ikan; Asam padeh ikan tongkol; Asam Padeh Daging; Asam Padeh Ikan Padang; Ayam Tangkap (Aceh) | daun (1737), bawang (1336), ikan (1195), asam (1163), bumbu (1076), cabai (996), jeruk (928), garam (912), merah (780), kunyit (700) |
| riau | 394 | Asam Padeh Ikan; Asam padeh ikan tongkol; Asam Padeh Ikan Padang; Ikan Asam Padeh; Asam Padeh Ikan Tongkol Kacang Panjang | daun (1279), ikan (1176), bawang (1065), asam (1000), bumbu (835), cabai (758), garam (726), jeruk (722), kunyit (592), merah (577) |
| sumatera selatan | 334 | Tempoyak ikan mujair; Seruit Tempoyak Lampung; Gulai Jruek Drien / pekasam durian; Sambal (Rendang) Buncis Ampela Ati Khas Palembang; Sate Ikan Kukus Khas Palembang | bawang (821), tempoyak (725), ikan (723), cabai (689), garam (614), gula (487), daun (465), bumbu (462), merah (420), putih (367) |

Ringkasan lengkap disimpan pada `outputs/ringkasan_makanan_berdasarkan_asal.csv`, sedangkan visualisasi jumlah makanan per daerah disimpan pada `outputs/jumlah_makanan_per_daerah.png`.

## 11. Kesimpulan

Preprocessing berhasil menghasilkan teks yang lebih bersih dan terstruktur. Normalisasi membantu menyamakan istilah bahan yang ditulis dalam beberapa variasi, misalnya `cabe`, `cabe merah`, dan `cabai merah keriting` menjadi `cabai`. Pengelompokan berdasarkan `asal` menunjukkan distribusi jumlah resep per daerah dan kata bahan yang sering muncul setelah preprocessing dan normalisasi.
