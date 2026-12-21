# UK University GraphRAG

Proyek akhir mata kuliah **Graf Pengetahuan** untuk membandingkan tiga cara menjawab pertanyaan tentang universitas di United Kingdom menggunakan Gemini.

## Metode yang dibandingkan

| Mode | Cara kerja |
|---|---|
| `llm` | Gemini menjawab berdasarkan pengetahuan model tanpa retrieval. |
| `graph` | Sistem mengambil fakta universitas dan relasi wilayah dari graf, lalu mengirimkannya ke Gemini. |
| `community` | Louvain mengelompokkan graf. Sistem mengambil ringkasan komunitas dan fakta anggota untuk diberikan kepada Gemini. |

Ketiga mode memakai model generator yang sama. Mode graf menggunakan data lokal dari dataset dan tidak mengubah graf saat menjawab.

## Dataset dan graf

Sumber dataset ialah [Best Universities in the United Kingdom di Kaggle](https://www.kaggle.com/datasets/mayureshkoli/best-universities-in-the-united-kingdom). Berkas `data/uk_universities.csv` berisi 131 universitas dan 20 kolom.

Graf tersimpan di `data/universities_graph.json` dengan 131 node `University`, 12 node `Region`, dan 131 relasi `located_in`. Contoh hubungan

```text
University of Oxford --located_in--> South East England
```

Peringkat, tahun berdiri, IELTS, biaya, dan atribut lain disimpan sebagai properti universitas. Nilai sumber dipertahankan dan sejumlah atribut juga memiliki representasi numerik pada bagian `typed`. Peringkat dan biaya mengikuti dataset yang disimpan. Nilai tersebut belum tentu mencerminkan kondisi terbaru.

Louvain dijalankan pada proyeksi graf tak berarah. Hasil disimpan terpisah di `data/university_communities.json` beserta seed, resolusi, modularitas, dan fingerprint graf. Struktur graf saat ini berpusat pada wilayah sehingga komunitas cenderung mengikuti wilayah.

## Struktur proyek

```text
UKUniversityGraphRAG/
├── data/
│   ├── uk_universities.csv
│   ├── universities_graph.json
│   └── university_communities.json
├── src/
│   ├── retrieval.py
│   ├── graph_retrieval.py
│   ├── community_retrieval.py
│   ├── generation.py
│   └── evaluation.py
├── notebooks/
│   ├── 01_graph_construction.ipynb
│   ├── 02_graphrag_retrieval.ipynb
│   ├── 02a_graph_retrieval.ipynb
│   ├── 02b_louvain_communities.ipynb
│   ├── 02c_answer_generation.ipynb
│   └── 03_evaluation.ipynb
├── evaluation/
│   ├── questions.csv
│   └── evaluation_results.csv
├── tests/
├── requirements.txt
└── requirements-community.txt
```

## Persiapan

Jalankan perintah PowerShell dari folder proyek.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-community.txt
```

Untuk membuka notebook, instal JupyterLab jika belum tersedia.

```powershell
python -m pip install jupyterlab
jupyter lab
```

## Menjalankan retrieval tanpa API

Pratinjau konteks lokal untuk kedua metode retrieval

```powershell
python -m src.generation "Where is University of Oxford?" --mode graph --context-only
python -m src.generation "Which universities are in Scotland?" --mode community --context-only
```

Untuk membangun ulang komunitas setelah graf berubah

```powershell
python -m src.community_retrieval build
```

Notebook `01` membangun ulang graf dari CSV dan menyimpan hasilnya. Notebook `02a` membahas retrieval graf, sedangkan `02b` membahas Louvain. Router pertanyaan menggunakan pencocokan nama dan pola terbatas. Retrieval komunitas saat ini membutuhkan nama universitas atau wilayah yang dikenali.

## Menjalankan generasi jawaban

Simpan `GEMINI_API_KEY=...` di berkas `.env` pada folder proyek. Aplikasi memuat berkas itu secara otomatis. Jaga nilai key tetap privat dan jangan masukkan ke repository. Jika `.env` belum ada, salin pola variabel dari konfigurasi lokal Anda.

Permintaan langsung mengirim pertanyaan dan, untuk mode retrieval, konteks ke Google serta dapat menimbulkan biaya.

Model default adalah `gemini-3.8-flash`. Untuk memilih model yang tersedia di akun Anda, atur `GEMINI_MODEL` ke ID model tersebut.

```powershell
python -m src.generation "Where is University of Oxford?" --mode llm
python -m src.generation "Where is University of Oxford?" --mode graph
python -m src.generation "Where is University of Oxford?" --mode community
```

Perintah menampilkan jawaban, metadata token jika tersedia, serta waktu retrieval dan generasi. Notebook `02c` menyediakan pratinjau lokal dan contoh panggilan langsung yang perlu diaktifkan secara manual.

## Evaluasi

Berkas `evaluation/questions.csv` memuat 12 pertanyaan beserta jawaban referensi dan kelompok alias fakta. Pertanyaan mencakup pencarian langsung, wilayah, perbandingan, dan peringkat.

Pratinjau pertanyaan tanpa permintaan API

```powershell
python -m src.evaluation
```

Jalankan evaluasi langsung setelah API key tersedia

```powershell
python -m src.evaluation --run
python -m src.evaluation --summary
```

Satu putaran dapat menghasilkan hingga 36 panggilan generasi. Urutan mode diacak dengan seed 42. Hasil per pertanyaan disimpan di `evaluation/evaluation_results.csv`. Jika berkas sudah berisi hasil, pilih `--output` lain atau gunakan `--overwrite` untuk menggantinya.

```powershell
python -m src.evaluation --run --repeats 3 --output evaluation/results_3_runs.csv
```

LLM-as-a-Judge bersifat opsional. Ganti `MODEL_ID_JUDGE` dengan ID model Gemini lain yang tersedia di akun Anda. Setiap penilaian menambah satu panggilan API.

```powershell
python -m src.evaluation --run --judge-model MODEL_ID_JUDGE --output evaluation/results_judge.csv
```

Metrik yang dicatat meliputi Exact Match setelah normalisasi, proporsi kelompok fakta referensi yang disebut, penilaian judge jika diaktifkan, token, dan waktu. Fact recall dapat memberi skor tinggi walaupun jawaban mengandung klaim keliru. Tinjau jawaban secara manual, terutama untuk perbandingan dan daftar. Token pemikiran dicatat terpisah jika tersedia. Total token mengikuti metadata penyedia.

Hasil eksperimen langsung belum tersedia sampai evaluasi dijalankan. Untuk laporan, gunakan pertanyaan dan model yang sama pada ketiga mode, catat batas retrieval, serta laporkan kegagalan dan hasil yang terpotong.

## Pengujian

```powershell
python -m unittest discover -s tests -v
```

Pengujian menggunakan data lokal dan model tiruan sehingga tidak memerlukan API key. Kualitas jawaban Gemini pada layanan langsung memerlukan evaluasi tersendiri.

## Keterbatasan

- Graf hanya memodelkan hubungan universitas dengan wilayah.
- Pencocokan pertanyaan berbasis aturan dapat melewatkan variasi nama atau pertanyaan umum.
- Ringkasan komunitas dibuat dari templat fakta. Batas jumlah anggota yang dikirim dapat memotong konteks.
- Perbandingan bergantung pada cakupan dataset, pilihan model, dan batas retrieval. Skor modularitas tidak mengukur akurasi jawaban.
