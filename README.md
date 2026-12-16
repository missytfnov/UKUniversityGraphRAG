# UK University GraphRAG

Final Project mata kuliah **Graf Pengetahuan**. Proyek ini mengimplementasikan pendekatan **Graph Retrieval-Augmented Generation (GraphRAG)** untuk membangun sistem tanya jawab berbasis informasi universitas di United Kingdom (UK).

Sistem dirancang agar pengguna dapat mengajukan pertanyaan mengenai universitas, peringkat, lokasi, dan informasi terkait lainnya. Jawaban dihasilkan oleh Large Language Model (LLM) dengan memanfaatkan informasi dan hubungan antar-entitas yang direpresentasikan dalam Knowledge Graph.

Proyek ini juga membandingkan performa dua pendekatan:
1. **LLM without RAG** — LLM menjawab pertanyaan tanpa mengambil informasi dari dataset.
2. **GraphRAG** — LLM menjawab pertanyaan berdasarkan informasi yang diambil dari Knowledge Graph.

## Contoh Pertanyaan

- Universitas apa yang memiliki peringkat tertinggi di United Kingdom?
- Di kota mana University of Oxford berada?
- Universitas mana yang memiliki peringkat lebih baik dibandingkan University of Cambridge?
- Universitas apa saja yang berada di kota tertentu?
- Bagaimana perbandingan informasi antara dua universitas berdasarkan data yang tersedia?

*Pertanyaan akhir akan disesuaikan dengan kolom dan relasi yang tersedia pada dataset.*

## Cara Kerja Sistem

Secara umum, sistem GraphRAG bekerja melalui beberapa tahapan:

1. **Data Preparation**  
   Dataset universitas dibaca dan diproses untuk memastikan data siap digunakan.

2. **Knowledge Graph Construction**  
   Informasi dari dataset diekstraksi menjadi entitas dan relasi. Contohnya, entitas universitas dapat dihubungkan dengan informasi lokasi dan peringkatnya.

3. **Graph Retrieval**  
   Ketika pengguna mengajukan pertanyaan, sistem mengidentifikasi entitas dan relasi yang relevan untuk mengambil informasi dari Knowledge Graph.

4. **Answer Generation**  
   Informasi hasil retrieval diberikan kepada LLM sebagai konteks untuk menghasilkan jawaban yang relevan dengan pertanyaan pengguna.

5. **Evaluation**  
   Hasil GraphRAG dibandingkan dengan LLM tanpa RAG menggunakan pertanyaan pengujian yang sama.

## Dataset

**Best Universities in the United Kingdom**

Sumber dataset: [Kaggle – Best Universities in the United Kingdom](https://www.kaggle.com/datasets/mayureshkoli/best-universities-in-the-united-kingdom)

Dataset ini berfokus pada informasi universitas di United Kingdom dan dapat digunakan untuk menganalisis serta membandingkan universitas berdasarkan atribut yang tersedia.

Informasi yang akan digunakan dalam Knowledge Graph mengikuti kolom aktual pada dataset, seperti:

- Nama universitas.
- Peringkat universitas.
- Lokasi universitas.
- Informasi tambahan mengenai universitas, apabila tersedia.

Dataset yang saat ini tersedia di `data/uk_universities.csv` berisi 131 universitas dan 20 kolom. Atributnya mencakup peringkat UK/dunia, skor CWUR, biaya kuliah, jumlah mahasiswa, tingkat kepuasan, tipe kontrol, kalender akademik, lokasi, koordinat, dan situs web. Nama kolom mentah dipertahankan sebagai properti node agar tidak kehilangan informasi dari dataset.

Graf awal memakai node `University` dan `Region`, serta relasi `located_in` dari universitas ke wilayah. Atribut numerik dan rentang jumlah mahasiswa disimpan sebagai teks pada tahap ini supaya format sumber tetap utuh; konversi bertipe dapat ditambahkan saat membangun retrieval dan perbandingan.

## Metodologi Evaluasi

Proyek ini melakukan perbandingan antara LLM tanpa RAG dan GraphRAG untuk mengetahui pengaruh penggunaan Knowledge Graph terhadap kualitas jawaban.

Pengujian dilakukan menggunakan lima pertanyaan yang terdiri atas:

| Jenis Pertanyaan | Jumlah | Deskripsi |
|---|---:|---|
| One-hop | 2 | Pertanyaan yang membutuhkan satu relasi dalam Knowledge Graph. |
| Two-hop | 2 | Pertanyaan yang membutuhkan penelusuran dua relasi. |
| Multi-hop / Entity Comparison | 1 | Pertanyaan yang membutuhkan tiga atau lebih relasi atau perbandingan entitas. |
| **Total** | **5** | |

### Evaluation Metrics

Evaluasi dilakukan menggunakan metrik berikut:

| Metrik | Deskripsi |
|---|---|
| Exact Match (EM) | Mengukur kesesuaian jawaban sistem dengan jawaban referensi. |
| Accuracy (LLM-as-a-Judge) | Mengukur ketepatan jawaban menggunakan model LLM sebagai evaluator. |
| Input Tokens | Jumlah token yang digunakan sebagai input model. |
| Output Tokens | Jumlah token yang dihasilkan model. |
| Total Tokens | Total penggunaan token selama proses pengujian. |

Kedua pendekatan menggunakan model generator yang sama agar perbandingan lebih konsisten. Model evaluator dibedakan dari model generator.

## Struktur Folder

Struktur folder berikut merupakan rancangan awal dan perlu disesuaikan dengan implementasi repository.

```text
UKUniversityGraphRAG/
│
├── data/
│   └── uk_universities.csv
│
├── notebooks/
│   ├── 01_graph_construction.ipynb
│   ├── 02_graphrag_retrieval.ipynb
│   └── 03_evaluation.ipynb
│
├── src/
│   ├── retrieval.py (planned)
│   └── generation.py (planned)
│
├── evaluation/
│   ├── questions.csv
│   └── evaluation_results.csv
│
├── app.py
├── requirements.txt
├── .env.example
└── README.md
```

## Teknologi yang Digunakan

*Daftar berikut merupakan bagian yang perlu disesuaikan dengan teknologi yang benar-benar digunakan dalam implementasi.*

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Pandas | Data preprocessing dan manipulasi dataset |
| Knowledge Graph Database | Penyimpanan entitas dan relasi |
| LLM | Menghasilkan jawaban berdasarkan konteks |
| GraphRAG | Mengambil informasi berdasarkan relasi dalam graf |
| LLM-as-a-Judge | Mengevaluasi kualitas jawaban |
| Jupyter Notebook | Eksperimen dan pengujian |

## Cara Menjalankan Proyek

1. Clone repository.

```bash
git clone <repository-url>
cd UKUniversityGraphRAG
```

2. Install dependencies and launch Jupyter.

```bash
pip install -r requirements.txt
jupyter lab
```

3. Open and run `notebooks/01_graph_construction.ipynb` from top to bottom. It inspects the dataset, builds the graph, saves `data/universities.graphml`, and demonstrates basic retrieval.

4. Siapkan file environment berdasarkan `.env.example`, kemudian masukkan API key dan konfigurasi yang diperlukan.

5. Jalankan notebook lanjutan untuk mengembangkan retrieval serta generasi jawaban.

6. Jalankan proses evaluasi untuk membandingkan hasil LLM without RAG dan GraphRAG.

7. Jalankan aplikasi demo jika antarmuka pengguna telah diimplementasikan.

## Hasil dan Pembahasan

Bagian ini digunakan untuk menampilkan hasil eksperimen dan analisis perbandingan kedua pendekatan.

Hasil yang akan dibahas meliputi:

- Perbandingan Exact Match antara LLM without RAG dan GraphRAG.
- Perbandingan Accuracy berdasarkan evaluasi LLM-as-a-Judge.
- Perbandingan penggunaan input, output, dan total tokens.
- Analisis kemampuan sistem dalam menjawab pertanyaan one-hop, two-hop, dan multi-hop.
- Analisis kelebihan serta keterbatasan GraphRAG berdasarkan hasil pengujian.

## Keterbatasan

Beberapa keterbatasan yang perlu diperhatikan dalam proyek ini:

- Kualitas jawaban bergantung pada kelengkapan dan kualitas informasi dalam dataset.
- GraphRAG hanya dapat mengambil informasi yang direpresentasikan dalam Knowledge Graph.
- Pertanyaan yang membutuhkan informasi di luar dataset berpotensi menghasilkan jawaban yang tidak lengkap.
- Kualitas retrieval bergantung pada ketepatan pembentukan entitas dan relasi.
- Hasil evaluasi dapat dipengaruhi oleh kemampuan model generator dan evaluator.



**Final Project – Graf Pengetahuan**

**Topic:** Graph Retrieval-Augmented Generation (GraphRAG) for UK Universities

