# UK University GraphRAG

Proyek akhir mata kuliah **Graf Pengetahuan**: sistem tanya-jawab GraphRAG untuk dataset universitas di United Kingdom, dibandingkan dengan LLM tanpa RAG.

- Video demo: https://youtu.be/tFS7BmoFtkw?is=d4KcnmTkCWLvxzZ6
- Generator: `gemini-3.5-flash-lite` (temperature 0)
- Judge: `gemini-3.1-flash-lite` (temperature 0)

## Pipeline

```mermaid
flowchart TD
    A[CSV Kaggle: 131 universitas] --> B[Praproses dan build_graph]
    B --> C[(Graf properti: 143 simpul, 131 relasi located_in)]
    Q[Pertanyaan] --> L[Tanpa RAG: LLM]
    Q --> M[Pencocokan entitas dan pola peringkat]
    C --> S[Penelusuran subgraf, maksimal 10 universitas]
    M --> S
    S --> T[Serialisasi ke teks konteks]
    T --> G[GraphRAG: LLM]
    L --> E[Evaluasi: EM, LLM-as-judge, token]
    G --> E
```

Selain dua konfigurasi wajib, ada mode tambahan `community` (Louvain) yang tidak masuk tabel laporan.

## Dataset

[Best Universities in the United Kingdom](https://www.kaggle.com/datasets/mayureshkoli/best-universities-in-the-united-kingdom) (Kaggle), 131 baris dan 21 kolom, tersimpan di `data/uk_universities.csv`. Peringkat, biaya, dan wilayah mengikuti isi dataset dan belum tentu sesuai kondisi nyata.

## Instalasi

Eksperimen dijalankan dengan Python 3.14.7.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-community.txt
```

Buat berkas `.env` di folder proyek berisi `GEMINI_API_KEY=...`. Berkas ini tidak ikut di-commit.

## Membangun graf dan indeks

```bash
python -c "from src.retrieval import load_dataset, build_graph, save_graph; rows, _ = load_dataset(); save_graph(build_graph(rows))"
python -m src.community_retrieval build    # hanya untuk mode community
```

Retrieval GraphRAG mencocokkan nama simpul di memori, sehingga tidak perlu indeks vektor.

## Bertanya

```bash
python -m src.generation "Which region is University of Oxford in?" --mode llm
python -m src.generation "Which region is University of Oxford in?" --mode graph
```

Tambahkan `--context-only` pada mode `graph` untuk melihat konteks tanpa memanggil API.

## Menjalankan evaluasi

```bash
GEMINI_MODEL=gemini-3.5-flash-lite python -m src.evaluation --run \
  --judge-model gemini-3.1-flash-lite --output evaluation/results_rerun.csv
python scripts/make_tables.py --input evaluation/results_rerun.csv --outdir results_rerun
```

Untuk membuat ulang tabel laporan dari log asli tanpa API:

```bash
python scripts/make_tables.py
```

## Hasil (5 pertanyaan)

ID: Q01, Q03 (satu hop), Q07, Q09 (pemeringkatan per wilayah, pengganti multi-hop), Q10 (perbandingan). Kategori `two_hop` di `questions.csv` menelusuri satu relasi lalu mengurutkan.

| Konfigurasi | EM | Accuracy (judge) | Rata-rata total token |
|---|---|---|---|
| Tanpa RAG | 3/5 | 3/5 | 95,4 |
| GraphRAG | 3/5 | 5/5 | 541,4 |

Hasil bersifat indikatif karena hanya lima pertanyaan.

## Isi repositori

| Path | Isi |
|---|---|
| `src/` | Graf, retrieval, generasi, evaluasi, dan prompt generator serta judge |
| `scripts/make_tables.py` | Pembuat `per_question.csv` dan Tabel 1 serta 2 |
| `results/` | Keluaran untuk laporan |
| `evaluation/questions.csv` | 12 kandidat pertanyaan |
| `evaluation/selected_questions.txt` | ID 5 pertanyaan uji |
| `evaluation/results_final3.csv` | Log pemanggilan yang dipakai laporan (termasuk token) |
| `evaluation/evaluation_results.csv` | Log percobaan awal yang gagal karena galat API, tidak dipakai |
| `data/`, `notebooks/`, `tests/` | Data, notebook, pengujian |

## Pengujian

```bash
python -m unittest discover -s tests -v
```

## Keterbatasan

- Graf hanya memiliki relasi universitas ke wilayah, sehingga multi-hop sejati tidak diuji.
- Pencocokan entitas berbasis aturan dapat melewatkan variasi nama.
- Generator dan judge sama-sama dari keluarga Gemini.

## Lisensi

Kode berlisensi MIT (lihat `LICENSE`). Dataset mengikuti ketentuan sumbernya di Kaggle.
