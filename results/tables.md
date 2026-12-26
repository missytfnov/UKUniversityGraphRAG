# Tabel 1. EM dan Accuracy

| Konfigurasi | EM | Accuracy (judge) |
|---|---|---|
| Tanpa RAG | 3/5 (0,6) | 3/5 (0,6) |
| GraphRAG | 3/5 (0,6) | 5/5 (1,0) |

# Tabel 2. Jumlah token

| No | Masuk (tanpa) | Keluar (tanpa) | Total (tanpa) | Masuk (dengan) | Keluar (dengan) | Total (dengan) | Selisih (%) |
|---|---|---|---|---|---|---|---|
| 1 | 87 | 3 | 90 | 372 | 3 | 375 | +316,7 |
| 2 | 88 | 1 | 89 | 375 | 1 | 376 | +322,5 |
| 3 | 92 | 8 | 100 | 648 | 8 | 656 | +556,0 |
| 4 | 92 | 6 | 98 | 634 | 6 | 640 | +553,1 |
| 5 | 97 | 3 | 100 | 657 | 3 | 660 | +560,0 |
| Rata-rata | 91,2 | 4,2 | 95,4 | 537,2 | 4,2 | 541,4 | +467,5 |
