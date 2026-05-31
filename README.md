# Preprocessing Dataset Resep Makanan Indonesia

Project ini mengolah dataset `indonesian recipes all.xlsx` dengan tahapan text preprocessing, normalisasi istilah bahan makanan, dan pengelompokan resep berdasarkan asal daerah.

## Cara Menjalankan

1. Pastikan Python sudah terpasang.
2. Pasang dependency:

```bash
pip install -r requirements.txt
```

3. Jalankan program:

```bash
python main.py
```

## Dataset

Dataset harus berada di root project dengan nama:

```text
indonesian recipes all.xlsx
```

Kolom yang digunakan:

- `judul`
- `bahan`
- `langkah`
- `link`
- `asal`

## Output

Program akan membuat folder `outputs/` dan menyimpan file berikut:

- `dataset_hasil_preprocessing.csv`
- `hasil_sebelum_sesudah_preprocessing.csv`
- `hasil_ringkas_mudah_dibaca.csv`
- `ringkasan_makanan_berdasarkan_asal.csv`
- `kamus_stopword.txt`
- `kamus_normalisasi.csv`
- `jumlah_makanan_per_daerah.png`
- `laporan_praktikum.md`
- `laporan_praktikum.html`
- `index.html`

File CSV lengkap tetap disediakan untuk pemeriksaan data dan lampiran. Untuk membaca hasil dengan lebih nyaman, gunakan:

- `outputs/index.html`, dashboard website utama.
- `outputs/laporan_praktikum.html`, dibuka melalui browser.
- `outputs/hasil_ringkas_mudah_dibaca.csv`, berisi preview teks awal, token hasil filtering, dan teks normalisasi.

## Catatan Stemming

Stemming tersedia menggunakan Sastrawi, tetapi default dibuat nonaktif lewat konstanta `USE_STEMMING = False` di `main.py` agar nama bahan makanan tetap natural. Jika ingin mengaktifkan stemming, ubah nilainya menjadi `True`.
