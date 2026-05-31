from __future__ import annotations

import re
import socket
import subprocess
import sys
from html import escape
from collections import Counter
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "indonesian recipes all.xlsx"
OUTPUT_DIR = BASE_DIR / "outputs"

USE_STEMMING = False
TOP_WORDS_PER_REGION = 10
EXAMPLE_TITLES_PER_REGION = 5
TEXT_PREVIEW_LENGTH = 160
SERVER_PORT = 8000
OUTPUT_FILE_NAMES = [
    "dataset_hasil_preprocessing.csv",
    "hasil_sebelum_sesudah_preprocessing.csv",
    "hasil_ringkas_mudah_dibaca.csv",
    "ringkasan_makanan_berdasarkan_asal.csv",
    "kamus_stopword.txt",
    "kamus_normalisasi.csv",
    "jumlah_makanan_per_daerah.png",
    "laporan_praktikum.md",
    "laporan_praktikum.html",
    "index.html",
]


STOPWORDS = {
    "ada",
    "adalah",
    "agar",
    "air",
    "aja",
    "akan",
    "ambil",
    "atau",
    "bagian",
    "bahan",
    "banyak",
    "baru",
    "bisa",
    "buah",
    "butir",
    "cm",
    "cukup",
    "cuci",
    "dahulu",
    "dalam",
    "dan",
    "dari",
    "dengan",
    "di",
    "diamkan",
    "dibagi",
    "digeprek",
    "digoreng",
    "dihaluskan",
    "diiris",
    "dipotong",
    "direbus",
    "ditumis",
    "g",
    "gram",
    "goreng",
    "hingga",
    "iris",
    "jadi",
    "jangan",
    "jika",
    "kg",
    "kira",
    "lalu",
    "lebih",
    "liter",
    "masak",
    "masakan",
    "masukkan",
    "matang",
    "menit",
    "ml",
    "panas",
    "potong",
    "rebus",
    "saja",
    "sampai",
    "sdt",
    "sdm",
    "secukupnya",
    "sedikit",
    "sendok",
    "siapkan",
    "siung",
    "tambahkan",
    "tanpa",
    "tapi",
    "telah",
    "terlebih",
    "tumis",
    "untuk",
    "yang",
}


NORMALIZATION_MAP = {
    "cabai merah keriting": "cabai",
    "cabe merah keriting": "cabai",
    "cabe merah besar": "cabai",
    "cabai merah besar": "cabai",
    "cabe merah": "cabai",
    "cabai merah": "cabai",
    "cabe rawit merah": "cabai rawit",
    "cabe rawit": "cabai rawit",
    "cabai rawit merah": "cabai rawit",
    "cabe": "cabai",
    "bawang merah": "bawang merah",
    "bw merah": "bawang merah",
    "bamer": "bawang merah",
    "bawang putih": "bawang putih",
    "bw putih": "bawang putih",
    "baput": "bawang putih",
    "sereh": "serai",
    "serai": "serai",
    "laos": "lengkuas",
    "lengkuas": "lengkuas",
    "kunyit bubuk": "kunyit",
    "jahe geprek": "jahe",
    "daun jeruk purut": "daun jeruk",
    "gula pasir": "gula",
    "garam halus": "garam",
    "penyedap rasa": "penyedap",
    "kaldu bubuk": "kaldu",
    "kaldu ayam bubuk": "kaldu ayam",
    "minyak goreng": "minyak",
    "asam jawa": "asam",
    "daun salam": "daun salam",
    "daun bawang": "daun bawang",
    "kelapa parut": "kelapa",
    "santan kara": "santan",
}


def case_folding(text: object) -> str:
    return str(text).lower()


def clean_text(text: str) -> str:
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^\w\s-]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\b\d+([.,]\d+)?\b", " ", text)
    text = text.replace("_", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str) -> list[str]:
    return [token for token in text.split() if token]


def remove_stopwords(tokens: Iterable[str]) -> list[str]:
    return [token for token in tokens if token not in STOPWORDS and len(token) > 1]


def get_stemmer():
    if not USE_STEMMING:
        return None
    try:
        from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    except ImportError as exc:
        raise ImportError(
            "Sastrawi belum terpasang. Jalankan: pip install -r requirements.txt"
        ) from exc
    return StemmerFactory().create_stemmer()


def apply_stemming(tokens: list[str], stemmer) -> list[str]:
    if stemmer is None:
        return tokens
    return [stemmer.stem(token) for token in tokens]


def normalize_text_from_tokens(tokens: list[str]) -> tuple[str, list[str]]:
    text = " ".join(tokens)

    for source, target in sorted(
        NORMALIZATION_MAP.items(), key=lambda item: len(item[0]), reverse=True
    ):
        pattern = rf"\b{re.escape(source)}\b"
        text = re.sub(pattern, target, text)

    normalized_tokens = tokenize(text)
    return " ".join(normalized_tokens), normalized_tokens


def format_tokens(tokens: list[str]) -> str:
    return " ".join(tokens)


def shorten_text(value: object, max_length: int = TEXT_PREVIEW_LENGTH) -> str:
    text = " ".join(str(value).split())
    if len(text) <= max_length:
        return text
    return text[: max_length - 3].rstrip() + "..."


def dataframe_to_markdown(df: pd.DataFrame, include_index: bool = False) -> str:
    table = df.copy()
    if include_index:
        table = table.reset_index()
    table = table.fillna("").astype(str)
    headers = list(table.columns)
    rows = table.values.tolist()

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        escaped_row = [value.replace("|", "\\|").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(escaped_row) + " |")
    return "\n".join(lines)


def dataframe_to_html_table(df: pd.DataFrame) -> str:
    headers = "".join(f"<th>{escape(str(column))}</th>" for column in df.columns)
    body_rows = []
    for _, row in df.fillna("").astype(str).iterrows():
        cells = "".join(f"<td>{escape(value)}</td>" for value in row)
        body_rows.append(f"<tr>{cells}</tr>")
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(body_rows)}</tbody></table>"


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def start_local_server(port: int = SERVER_PORT) -> str:
    url = f"http://localhost:{port}/index.html"
    if is_port_in_use(port):
        return url

    creationflags = 0
    if sys.platform.startswith("win"):
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP

    subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "-d", str(OUTPUT_DIR)],
        cwd=BASE_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    return url


def print_initial_info(df: pd.DataFrame) -> None:
    print("\n=== INFORMASI AWAL DATASET ===")
    print(f"Jumlah baris : {len(df)}")
    print(f"Jumlah kolom : {len(df.columns)}")
    print(f"Nama kolom   : {list(df.columns)}")
    print("\nMissing value per kolom:")
    print(df.isna().sum().to_string())
    print("\nContoh 5 data pertama:")
    print(df.head().to_string(max_colwidth=80))


def save_stopwords() -> None:
    stopword_path = OUTPUT_DIR / "kamus_stopword.txt"
    stopword_path.write_text("\n".join(sorted(STOPWORDS)), encoding="utf-8")


def save_normalization_map() -> None:
    normalization_df = pd.DataFrame(
        sorted(NORMALIZATION_MAP.items()), columns=["kata_tidak_baku", "kata_baku"]
    )
    normalization_df.to_csv(
        OUTPUT_DIR / "kamus_normalisasi.csv", index=False, encoding="utf-8-sig"
    )


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    processed = df.copy()
    text_columns = ["judul", "bahan", "langkah"]

    for column in ["judul", "bahan", "langkah", "asal"]:
        processed[column] = processed[column].fillna("").astype(str)

    processed["teks_gabungan"] = processed[text_columns].agg(" ".join, axis=1)
    processed["teks_clean"] = processed["teks_gabungan"].map(case_folding).map(clean_text)
    processed["tokens"] = processed["teks_clean"].map(tokenize)
    processed["tokens_filtered"] = processed["tokens"].map(remove_stopwords)

    stemmer = get_stemmer()
    processed["tokens_stemmed"] = processed["tokens_filtered"].map(
        lambda tokens: apply_stemming(tokens, stemmer)
    )

    normalized = processed["tokens_stemmed"].map(normalize_text_from_tokens)
    processed["teks_normalisasi"] = normalized.map(lambda item: item[0])
    processed["tokens_normalisasi"] = normalized.map(lambda item: item[1])

    return processed


def make_comparison_table(df: pd.DataFrame) -> pd.DataFrame:
    comparison_columns = [
        "judul",
        "asal",
        "teks_gabungan",
        "tokens",
        "tokens_filtered",
        "tokens_stemmed",
        "teks_normalisasi",
    ]
    comparison = df[comparison_columns].copy()
    for column in ["tokens", "tokens_filtered", "tokens_stemmed"]:
        comparison[column] = comparison[column].map(format_tokens)
    return comparison


def make_readable_comparison_table(df: pd.DataFrame, limit: int | None = None) -> pd.DataFrame:
    readable = pd.DataFrame(
        {
            "judul": df["judul"].map(lambda value: shorten_text(value, 70)),
            "asal": df["asal"],
            "teks_awal_preview": df["teks_gabungan"].map(shorten_text),
            "tokens_filtered_preview": df["tokens_filtered"].map(
                lambda tokens: shorten_text(format_tokens(tokens))
            ),
            "teks_normalisasi_preview": df["teks_normalisasi"].map(shorten_text),
        }
    )
    if limit is not None:
        return readable.head(limit)
    return readable


def summarize_by_region(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for origin, group in df.groupby("asal", dropna=False):
        titles = group["judul"].dropna().astype(str).head(EXAMPLE_TITLES_PER_REGION)
        counter = Counter()
        for tokens in group["tokens_normalisasi"]:
            counter.update(tokens)
        frequent_words = ", ".join(
            f"{word} ({count})" for word, count in counter.most_common(TOP_WORDS_PER_REGION)
        )
        rows.append(
            {
                "asal": origin if origin else "Tidak diketahui",
                "jumlah_resep": len(group),
                "contoh_judul": "; ".join(titles),
                "kata_sering_muncul": frequent_words,
            }
        )
    summary = pd.DataFrame(rows)
    return summary.sort_values(["jumlah_resep", "asal"], ascending=[False, True])


def make_region_chart(summary: pd.DataFrame) -> None:
    chart_data = summary.sort_values("jumlah_resep", ascending=True)
    height = max(8, len(chart_data) * 0.35)
    plt.figure(figsize=(12, height))
    plt.barh(chart_data["asal"], chart_data["jumlah_resep"], color="#2a9d8f")
    plt.title("Jumlah Makanan/Resep per Daerah")
    plt.xlabel("Jumlah resep")
    plt.ylabel("Asal daerah")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "jumlah_makanan_per_daerah.png", dpi=180)
    plt.close()


def write_report(
    original_df: pd.DataFrame,
    processed_df: pd.DataFrame,
    readable_comparison_df: pd.DataFrame,
    summary_df: pd.DataFrame,
) -> None:
    missing_values = original_df.isna().sum()
    top_regions = summary_df.head(10)
    sample_comparison = readable_comparison_df.head(5)
    metrics = pd.DataFrame(
        [
            {"metrik": "Jumlah baris dataset", "nilai": len(original_df)},
            {"metrik": "Jumlah kolom dataset", "nilai": len(original_df.columns)},
            {"metrik": "Jumlah asal daerah unik", "nilai": processed_df["asal"].nunique()},
            {"metrik": "Jumlah stopword", "nilai": len(STOPWORDS)},
            {"metrik": "Jumlah aturan normalisasi", "nilai": len(NORMALIZATION_MAP)},
            {"metrik": "Stemming aktif", "nilai": "Ya" if USE_STEMMING else "Tidak"},
        ]
    )

    report = f"""# Laporan Praktikum Preprocessing Dataset Resep Makanan Indonesia

## 1. Judul Praktikum

Text Preprocessing, Normalisasi, dan Pengelompokan Dataset Resep Makanan Indonesia Berdasarkan Asal Daerah.

## 2. Tujuan Praktikum

Praktikum ini bertujuan untuk membaca dataset resep makanan Indonesia, membersihkan teks, melakukan tokenisasi, menghapus stopword, melakukan stemming opsional, menormalisasi istilah bahan makanan, dan mengelompokkan resep berdasarkan asal daerah.

## 3. Deskripsi Dataset

Dataset yang digunakan adalah `indonesian recipes all.xlsx`. Dataset memiliki {len(original_df)} baris dan {len(original_df.columns)} kolom. Jumlah data setelah preprocessing tetap {len(processed_df)} baris, sehingga tidak ada baris yang hilang selama proses pengolahan.

Ringkasan metrik:

{dataframe_to_markdown(metrics)}

Missing value awal dataset:

{dataframe_to_markdown(missing_values.rename("jumlah_missing").to_frame(), include_index=True)}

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

{dataframe_to_markdown(sample_comparison)}

Tabel di atas memakai preview agar mudah dibaca. File perbandingan lengkap disimpan pada `outputs/hasil_sebelum_sesudah_preprocessing.csv`, sedangkan versi ringkas disimpan pada `outputs/hasil_ringkas_mudah_dibaca.csv`.

## 10. Hasil Pengelompokan Makanan Berdasarkan Asal Daerah

Berikut 10 daerah dengan jumlah resep terbanyak:

{dataframe_to_markdown(top_regions[["asal", "jumlah_resep", "contoh_judul", "kata_sering_muncul"]])}

Ringkasan lengkap disimpan pada `outputs/ringkasan_makanan_berdasarkan_asal.csv`, sedangkan visualisasi jumlah makanan per daerah disimpan pada `outputs/jumlah_makanan_per_daerah.png`.

## 11. Kesimpulan

Preprocessing berhasil menghasilkan teks yang lebih bersih dan terstruktur. Normalisasi membantu menyamakan istilah bahan yang ditulis dalam beberapa variasi, misalnya `cabe`, `cabe merah`, dan `cabai merah keriting` menjadi `cabai`. Pengelompokan berdasarkan `asal` menunjukkan distribusi jumlah resep per daerah dan kata bahan yang sering muncul setelah preprocessing dan normalisasi.
"""
    (OUTPUT_DIR / "laporan_praktikum.md").write_text(report, encoding="utf-8")


def write_html_report(
    original_df: pd.DataFrame,
    processed_df: pd.DataFrame,
    readable_comparison_df: pd.DataFrame,
    summary_df: pd.DataFrame,
) -> None:
    missing_values = original_df.isna().sum().rename("jumlah_missing").to_frame().reset_index()
    missing_values = missing_values.rename(columns={"index": "kolom"})
    metrics = pd.DataFrame(
        [
            {"Metrik": "Jumlah baris dataset", "Nilai": len(original_df)},
            {"Metrik": "Jumlah kolom dataset", "Nilai": len(original_df.columns)},
            {"Metrik": "Jumlah asal daerah unik", "Nilai": processed_df["asal"].nunique()},
            {"Metrik": "Jumlah stopword", "Nilai": len(STOPWORDS)},
            {"Metrik": "Jumlah aturan normalisasi", "Nilai": len(NORMALIZATION_MAP)},
            {"Metrik": "Stemming aktif", "Nilai": "Ya" if USE_STEMMING else "Tidak"},
        ]
    )
    normalization_examples = pd.DataFrame(
        [
            {"Istilah awal": "cabe / cabe merah / cabai merah keriting", "Hasil": "cabai"},
            {"Istilah awal": "sereh", "Hasil": "serai"},
            {"Istilah awal": "laos", "Hasil": "lengkuas"},
            {"Istilah awal": "bw merah / bamer", "Hasil": "bawang merah"},
            {"Istilah awal": "bw putih / baput", "Hasil": "bawang putih"},
        ]
    )
    output_files = pd.DataFrame({"File output": OUTPUT_FILE_NAMES})

    html = f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Laporan Praktikum Preprocessing Resep Indonesia</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f7f2;
      --paper: #ffffff;
      --ink: #1f2933;
      --muted: #5f6c7b;
      --line: #d8dee4;
      --accent: #2a9d8f;
      --accent-dark: #1f756b;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.6;
    }}
    main {{
      width: min(1120px, calc(100% - 32px));
      margin: 32px auto;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 32px;
      box-shadow: 0 10px 30px rgba(31, 41, 51, 0.08);
    }}
    h1, h2 {{ line-height: 1.25; }}
    h1 {{ margin: 0 0 8px; font-size: 30px; color: var(--accent-dark); }}
    h2 {{ margin-top: 34px; padding-top: 18px; border-top: 1px solid var(--line); }}
    p {{ margin: 10px 0; }}
    .lead {{ color: var(--muted); font-size: 17px; margin-bottom: 22px; }}
    .table-wrap {{ overflow-x: auto; margin: 14px 0 22px; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      font-size: 14px;
      background: #fff;
    }}
    th, td {{
      border: 1px solid var(--line);
      padding: 10px 12px;
      vertical-align: top;
      overflow-wrap: anywhere;
    }}
    th {{ background: #edf7f5; color: #163f3a; text-align: left; }}
    tr:nth-child(even) td {{ background: #fafafa; }}
    code {{
      background: #eef2f3;
      padding: 2px 5px;
      border-radius: 4px;
    }}
    ul {{ padding-left: 22px; }}
    .note {{
      border-left: 4px solid var(--accent);
      background: #effaf8;
      padding: 12px 14px;
      margin: 16px 0;
    }}
    img {{
      max-width: 100%;
      border: 1px solid var(--line);
      border-radius: 6px;
      margin-top: 8px;
    }}
  </style>
</head>
<body>
<main>
  <h1>Laporan Praktikum Preprocessing Dataset Resep Makanan Indonesia</h1>
  <p class="lead">Versi HTML ini dibuat agar hasil preprocessing lebih mudah dibaca, dengan tabel ringkas dan teks panjang yang otomatis wrap.</p>

  <h2>Ringkasan Dataset</h2>
  <div class="table-wrap">{dataframe_to_html_table(metrics)}</div>
  <p>Dataset utama adalah <code>indonesian recipes all.xlsx</code>. Jumlah data sebelum dan sesudah preprocessing tetap sama, yaitu {len(processed_df)} baris.</p>

  <h2>Missing Value Awal</h2>
  <div class="table-wrap">{dataframe_to_html_table(missing_values)}</div>

  <h2>Tahapan Preprocessing</h2>
  <ul>
    <li><strong>Case folding:</strong> mengubah semua teks menjadi huruf kecil.</li>
    <li><strong>Cleaning:</strong> menghapus URL, simbol, angka, tanda baca berlebih, karakter aneh, dan spasi ganda.</li>
    <li><strong>Tokenizing:</strong> memecah teks menjadi kata-kata.</li>
    <li><strong>Stopword removal:</strong> menghapus kata umum, aksi memasak, dan satuan takaran yang kurang penting.</li>
    <li><strong>Stemming:</strong> tersedia sebagai opsi, tetapi default nonaktif agar nama bahan tetap natural.</li>
  </ul>

  <h2>Contoh Normalisasi</h2>
  <div class="table-wrap">{dataframe_to_html_table(normalization_examples)}</div>

  <h2>Contoh Sebelum dan Sesudah</h2>
  <p class="note">Tabel ini memakai preview agar mudah dibaca. Data lengkap tetap tersedia di CSV utama.</p>
  <div class="table-wrap">{dataframe_to_html_table(readable_comparison_df.head(10))}</div>

  <h2>Top 10 Daerah Berdasarkan Jumlah Resep</h2>
  <div class="table-wrap">{dataframe_to_html_table(summary_df.head(10))}</div>

  <h2>Visualisasi</h2>
  <p>Bar chart jumlah makanan per daerah:</p>
  <img src="jumlah_makanan_per_daerah.png" alt="Jumlah makanan per daerah">

  <h2>File Output</h2>
  <div class="table-wrap">{dataframe_to_html_table(output_files)}</div>

  <h2>Kesimpulan</h2>
  <p>Preprocessing menghasilkan teks yang lebih bersih dan ringkas. Normalisasi menyamakan variasi istilah bahan, misalnya <code>cabe</code>, <code>cabe merah</code>, dan <code>cabai merah keriting</code> menjadi <code>cabai</code>. Pengelompokan berdasarkan <code>asal</code> memudahkan analisis distribusi resep dan bahan yang sering muncul di tiap daerah.</p>
</main>
</body>
</html>
"""
    (OUTPUT_DIR / "laporan_praktikum.html").write_text(html, encoding="utf-8")


def write_website(
    original_df: pd.DataFrame,
    processed_df: pd.DataFrame,
    readable_comparison_df: pd.DataFrame,
    summary_df: pd.DataFrame,
) -> None:
    total_rows = len(original_df)
    total_regions = processed_df["asal"].nunique()
    missing_steps = int(original_df["langkah"].isna().sum()) if "langkah" in original_df else 0
    top_region = summary_df.iloc[0]["asal"] if not summary_df.empty else "-"
    top_region_count = summary_df.iloc[0]["jumlah_resep"] if not summary_df.empty else 0

    regions_for_cards = summary_df.head(8).to_dict(orient="records")
    regions_for_table = summary_df.to_dict(orient="records")
    examples = readable_comparison_df.to_dict(orient="records")

    region_cards_html = "\n".join(
        f"""
        <article class="region-card">
          <div>
            <h3>{escape(str(row["asal"]).title())}</h3>
            <p>{escape(shorten_text(row["contoh_judul"], 110))}</p>
          </div>
          <strong>{int(row["jumlah_resep"])}</strong>
        </article>
        """
        for row in regions_for_cards
    )

    region_table_rows = "\n".join(
        f"""
        <tr>
          <td>{escape(str(row["asal"]).title())}</td>
          <td>{int(row["jumlah_resep"])}</td>
          <td>{escape(shorten_text(row["contoh_judul"], 130))}</td>
          <td>{escape(shorten_text(row["kata_sering_muncul"], 150))}</td>
        </tr>
        """
        for row in regions_for_table
    )

    example_rows = "\n".join(
        f"""
        <tr data-origin="{escape(str(row["asal"]).lower())}" data-search="{escape((str(row["judul"]) + " " + str(row["asal"]) + " " + str(row["teks_normalisasi_preview"])).lower())}">
          <td><strong>{escape(str(row["judul"]))}</strong><span>{escape(str(row["asal"]).title())}</span></td>
          <td>{escape(str(row["teks_awal_preview"]))}</td>
          <td>{escape(str(row["teks_normalisasi_preview"]))}</td>
        </tr>
        """
        for row in examples
    )

    origin_options = "\n".join(
        f'<option value="{escape(str(origin).lower())}">{escape(str(origin).title())}</option>'
        for origin in sorted(processed_df["asal"].dropna().unique())
    )

    html = f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Dashboard Preprocessing Resep Indonesia</title>
  <style>
    :root {{
      --bg: #f5f2ea;
      --surface: #fffdf8;
      --surface-2: #f0f7f5;
      --ink: #20252b;
      --muted: #68727f;
      --line: #ddd6c8;
      --accent: #0f766e;
      --accent-2: #b42318;
      --gold: #b7791f;
      --shadow: 0 18px 45px rgba(32, 37, 43, 0.11);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Inter, Arial, Helvetica, sans-serif;
      line-height: 1.55;
    }}
    .shell {{ width: min(1180px, calc(100% - 32px)); margin: 0 auto; }}
    header {{
      position: sticky;
      top: 0;
      z-index: 5;
      background: rgba(255, 253, 248, 0.92);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(12px);
    }}
    nav {{
      min-height: 64px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}
    .brand {{ font-weight: 800; color: var(--accent); }}
    .nav-links {{ display: flex; gap: 10px; flex-wrap: wrap; }}
    .nav-links a {{
      color: var(--muted);
      text-decoration: none;
      font-size: 14px;
      padding: 8px 10px;
    }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 420px;
      gap: 28px;
      align-items: center;
      padding: 34px 0 24px;
    }}
    h1 {{
      margin: 0 0 14px;
      font-size: clamp(32px, 5vw, 58px);
      line-height: 1.03;
      color: #173b35;
      letter-spacing: 0;
    }}
    .hero p {{ color: var(--muted); font-size: 18px; max-width: 700px; }}
    .hero-actions {{ display: flex; gap: 12px; flex-wrap: wrap; margin-top: 22px; }}
    .button {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 42px;
      padding: 0 16px;
      border: 1px solid var(--accent);
      border-radius: 6px;
      background: var(--accent);
      color: white;
      text-decoration: none;
      font-weight: 700;
    }}
    .button.secondary {{ background: transparent; color: var(--accent); }}
    .hero-visual {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      box-shadow: var(--shadow);
    }}
    .hero-visual img {{ width: 100%; display: block; border-radius: 6px; }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
      margin: 18px 0 32px;
    }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      min-height: 120px;
    }}
    .stat span {{ color: var(--muted); font-size: 14px; }}
    .stat strong {{ display: block; margin-top: 8px; font-size: 30px; color: var(--accent); }}
    section {{ padding: 30px 0; }}
    .section-head {{
      display: flex;
      justify-content: space-between;
      align-items: end;
      gap: 18px;
      margin-bottom: 18px;
    }}
    h2 {{ margin: 0; font-size: 28px; color: #173b35; }}
    .section-head p {{ margin: 6px 0 0; color: var(--muted); }}
    .region-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
    }}
    .region-card {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      min-height: 140px;
    }}
    .region-card h3 {{ margin: 0 0 8px; font-size: 17px; }}
    .region-card p {{ margin: 0; color: var(--muted); font-size: 14px; }}
    .region-card strong {{ color: var(--accent-2); font-size: 24px; }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      box-shadow: 0 10px 28px rgba(32, 37, 43, 0.06);
    }}
    .filters {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 220px;
      gap: 12px;
      margin-bottom: 14px;
    }}
    input, select {{
      width: 100%;
      min-height: 42px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 0 12px;
      background: #fff;
      color: var(--ink);
      font: inherit;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      font-size: 14px;
    }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 12px;
      text-align: left;
      vertical-align: top;
      overflow-wrap: anywhere;
    }}
    th {{ color: #17443e; background: var(--surface-2); }}
    td span {{ display: block; color: var(--muted); margin-top: 4px; font-size: 13px; }}
    .normalization {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 10px;
    }}
    .chip {{
      border: 1px solid var(--line);
      background: var(--surface);
      border-radius: 8px;
      padding: 14px;
      min-height: 96px;
    }}
    .chip span {{ display: block; color: var(--muted); font-size: 13px; }}
    .chip strong {{ display: block; color: var(--accent); margin-top: 8px; }}
    footer {{
      padding: 26px 0 42px;
      color: var(--muted);
      font-size: 14px;
    }}
    @media (max-width: 900px) {{
      .hero {{ grid-template-columns: 1fr; }}
      .stats, .region-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .normalization {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .filters {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 560px) {{
      .shell {{ width: min(100% - 20px, 1180px); }}
      nav {{ align-items: flex-start; flex-direction: column; padding: 14px 0; }}
      .stats, .region-grid, .normalization {{ grid-template-columns: 1fr; }}
      main table {{ min-width: 760px; }}
    }}
  </style>
</head>
<body>
  <header>
    <nav class="shell">
      <div class="brand">Resep Indonesia Preprocessing</div>
      <div class="nav-links">
        <a href="#ringkasan">Ringkasan</a>
        <a href="#daerah">Daerah</a>
        <a href="#contoh">Contoh Data</a>
        <a href="#normalisasi">Normalisasi</a>
      </div>
    </nav>
  </header>

  <main class="shell">
    <section class="hero" id="ringkasan">
      <div>
        <h1>Dashboard hasil preprocessing resep makanan Indonesia</h1>
        <p>Halaman ini menampilkan ringkasan dataset, hasil normalisasi, distribusi daerah, dan contoh sebelum-sesudah preprocessing dalam tampilan website yang lebih mudah dibaca.</p>
        <div class="hero-actions">
          <a class="button" href="laporan_praktikum.html">Buka laporan HTML</a>
          <a class="button secondary" href="hasil_ringkas_mudah_dibaca.csv">Unduh CSV ringkas</a>
        </div>
      </div>
      <div class="hero-visual">
        <img src="jumlah_makanan_per_daerah.png" alt="Grafik jumlah makanan per daerah">
      </div>
    </section>

    <div class="stats">
      <div class="stat"><span>Total resep</span><strong>{total_rows:,}</strong></div>
      <div class="stat"><span>Asal daerah unik</span><strong>{total_regions}</strong></div>
      <div class="stat"><span>Langkah kosong</span><strong>{missing_steps}</strong></div>
      <div class="stat"><span>Daerah terbanyak</span><strong>{escape(str(top_region).title())}</strong><span>{top_region_count} resep</span></div>
    </div>

    <section id="daerah">
      <div class="section-head">
        <div>
          <h2>Daerah dengan resep terbanyak</h2>
          <p>Kartu berikut menampilkan daerah teratas dan contoh judul makanannya.</p>
        </div>
      </div>
      <div class="region-grid">{region_cards_html}</div>
    </section>

    <section>
      <div class="section-head">
        <div>
          <h2>Ringkasan semua daerah</h2>
          <p>Jumlah resep, contoh judul, dan kata yang sering muncul setelah preprocessing.</p>
        </div>
      </div>
      <div class="panel table-wrap">
        <table>
          <thead>
            <tr><th>Asal</th><th>Jumlah</th><th>Contoh judul</th><th>Kata sering muncul</th></tr>
          </thead>
          <tbody>{region_table_rows}</tbody>
        </table>
      </div>
    </section>

    <section id="contoh">
      <div class="section-head">
        <div>
          <h2>Contoh sebelum dan sesudah</h2>
          <p>Gunakan pencarian dan filter asal untuk melihat contoh data ringkas.</p>
        </div>
      </div>
      <div class="panel">
        <div class="filters">
          <input id="searchInput" type="search" placeholder="Cari judul, asal, atau hasil normalisasi">
          <select id="originFilter">
            <option value="">Semua asal</option>
            {origin_options}
          </select>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Judul</th><th>Teks awal</th><th>Sesudah normalisasi</th></tr>
            </thead>
            <tbody id="exampleRows">{example_rows}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="normalisasi">
      <div class="section-head">
        <div>
          <h2>Contoh normalisasi bahan</h2>
          <p>Istilah berbeda disamakan agar analisis kata lebih konsisten.</p>
        </div>
      </div>
      <div class="normalization">
        <div class="chip"><span>cabe, cabe merah, cabai merah keriting</span><strong>cabai</strong></div>
        <div class="chip"><span>sereh</span><strong>serai</strong></div>
        <div class="chip"><span>laos</span><strong>lengkuas</strong></div>
        <div class="chip"><span>bw merah, bamer</span><strong>bawang merah</strong></div>
        <div class="chip"><span>bw putih, baput</span><strong>bawang putih</strong></div>
      </div>
    </section>
  </main>

  <footer class="shell">
    Dibuat otomatis dari <code>main.py</code>. Data lengkap tersedia di file CSV dalam folder <code>outputs/</code>.
  </footer>

  <script>
    const searchInput = document.getElementById('searchInput');
    const originFilter = document.getElementById('originFilter');
    const rows = Array.from(document.querySelectorAll('#exampleRows tr'));

    function applyFilters() {{
      const query = searchInput.value.trim().toLowerCase();
      const origin = originFilter.value;

      rows.forEach((row) => {{
        const matchesQuery = !query || row.dataset.search.includes(query);
        const matchesOrigin = !origin || row.dataset.origin === origin;
        row.style.display = matchesQuery && matchesOrigin ? '' : 'none';
      }});
    }}

    searchInput.addEventListener('input', applyFilters);
    originFilter.addEventListener('change', applyFilters);
  </script>
</body>
</html>
"""
    (OUTPUT_DIR / "index.html").write_text(html, encoding="utf-8")


def validate_outputs(original_df: pd.DataFrame, processed_df: pd.DataFrame) -> None:
    required_columns = {
        "judul",
        "asal",
        "teks_gabungan",
        "tokens",
        "tokens_filtered",
        "tokens_stemmed",
        "teks_normalisasi",
        "tokens_normalisasi",
    }
    missing_columns = required_columns.difference(processed_df.columns)
    if missing_columns:
        raise ValueError(f"Kolom wajib tidak ditemukan: {sorted(missing_columns)}")
    if len(original_df) != len(processed_df):
        raise ValueError("Jumlah data sebelum dan sesudah preprocessing tidak sama.")
    if processed_df["asal"].isna().any():
        raise ValueError("Kolom asal memiliki nilai kosong setelah preprocessing.")

    missing_files = [name for name in OUTPUT_FILE_NAMES if not (OUTPUT_DIR / name).exists()]
    if missing_files:
        raise FileNotFoundError(f"Output belum dibuat: {missing_files}")


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {DATASET_PATH.name}")

    OUTPUT_DIR.mkdir(exist_ok=True)

    original_df = pd.read_excel(DATASET_PATH)
    print_initial_info(original_df)

    processed_df = preprocess_dataset(original_df)
    comparison_df = make_comparison_table(processed_df)
    readable_comparison_df = make_readable_comparison_table(processed_df)
    summary_df = summarize_by_region(processed_df)

    dataset_to_save = processed_df.copy()
    for column in ["tokens", "tokens_filtered", "tokens_stemmed", "tokens_normalisasi"]:
        dataset_to_save[column] = dataset_to_save[column].map(format_tokens)

    dataset_to_save.to_csv(
        OUTPUT_DIR / "dataset_hasil_preprocessing.csv", index=False, encoding="utf-8-sig"
    )
    comparison_df.to_csv(
        OUTPUT_DIR / "hasil_sebelum_sesudah_preprocessing.csv",
        index=False,
        encoding="utf-8-sig",
    )
    readable_comparison_df.to_csv(
        OUTPUT_DIR / "hasil_ringkas_mudah_dibaca.csv",
        index=False,
        encoding="utf-8-sig",
    )
    summary_df.to_csv(
        OUTPUT_DIR / "ringkasan_makanan_berdasarkan_asal.csv",
        index=False,
        encoding="utf-8-sig",
    )

    save_stopwords()
    save_normalization_map()
    make_region_chart(summary_df)
    write_report(original_df, processed_df, readable_comparison_df, summary_df)
    write_html_report(original_df, processed_df, readable_comparison_df, summary_df)
    write_website(original_df, processed_df, readable_comparison_df, summary_df)
    validate_outputs(original_df, processed_df)

    print("\n=== CONTOH 10 DATA RINGKAS SEBELUM DAN SESUDAH PREPROCESSING ===")
    print(readable_comparison_df.head(10).to_string(index=False, max_colwidth=70))

    print("\n=== VALIDASI AKHIR ===")
    print(f"Jumlah data sebelum preprocessing : {len(original_df)}")
    print(f"Jumlah data setelah preprocessing  : {len(processed_df)}")
    print(f"Kolom asal tetap tersedia          : {'asal' in processed_df.columns}")
    print("\nFile output berhasil dibuat di folder outputs/:")
    for path in sorted(OUTPUT_DIR.iterdir()):
        print(f"- {path.name}")

    website_url = start_local_server()
    print("\n=== LINK WEBSITE ===")
    print(f"Buka dashboard website: {website_url}")
    print(f"Link file langsung     : {(OUTPUT_DIR / 'index.html').resolve().as_uri()}")
    print("Catatan: jangan tutup proses Python server jika ingin memakai link localhost.")


if __name__ == "__main__":
    main()
