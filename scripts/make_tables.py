"""Buat results/per_question.csv serta Tabel 1 dan 2 laporan dari log evaluasi.

Hanya memakai pustaka standar dan tidak memanggil API.
Jalankan dari folder proyek: python scripts/make_tables.py
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = (("llm", "Tanpa RAG"), ("graph", "GraphRAG"))


def load(log_path, ids_path):
    ids = [x.strip() for x in ids_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    with log_path.open(encoding="utf-8-sig", newline="") as f:
        rows = {(r["question_id"], r["mode"]): r for r in csv.DictReader(f)}
    for qid in ids:
        for mode, _ in CONFIGS:
            row = rows.get((qid, mode))
            if row is None or row["error"] or row["judge_correct"] == "":
                raise SystemExit(f"Hasil {qid} ({mode}) tidak ada atau galat di {log_path}")
    return ids, rows


def decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def write_per_question(ids, rows, path):
    header = ["question_id", "configuration", "question", "gold_answer", "model_answer", "exact_match",
              "judge_verdict", "judge_reason", "input_tokens", "output_tokens", "total_tokens", "model"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for qid in ids:
            for mode, label in CONFIGS:
                r = rows[(qid, mode)]
                writer.writerow([qid, label, r["question"], r["reference"], r["answer"], r["exact_match"],
                                 "benar" if r["judge_correct"] == "1" else "salah", r["judge_reason"],
                                 r["input_tokens"], r["output_tokens"], r["total_tokens"], r["model"]])


def tables(ids, rows):
    n = len(ids)
    out = ["# Tabel 1. EM dan Accuracy", "", "| Konfigurasi | EM | Accuracy (judge) |", "|---|---|---|"]
    for mode, label in CONFIGS:
        em = sum(int(rows[(q, mode)]["exact_match"]) for q in ids)
        acc = sum(int(rows[(q, mode)]["judge_correct"]) for q in ids)
        out.append(f"| {label} | {em}/{n} ({decimal(em / n)}) | {acc}/{n} ({decimal(acc / n)}) |")
    out += ["", "# Tabel 2. Jumlah token", "",
            "| No | Masuk (tanpa) | Keluar (tanpa) | Total (tanpa) | Masuk (dengan) | Keluar (dengan) "
            "| Total (dengan) | Selisih (%) |", "|---|---|---|---|---|---|---|---|"]
    sums = [0] * 6
    for number, qid in enumerate(ids, 1):
        values = [int(rows[(qid, mode)][field]) for mode, _ in CONFIGS
                  for field in ("input_tokens", "output_tokens", "total_tokens")]
        sums = [a + b for a, b in zip(sums, values)]
        diff = (values[5] - values[2]) / values[2] * 100
        out.append("| " + " | ".join(map(str, [number, *values])) + f" | +{decimal(diff)} |")
    means = [s / n for s in sums]
    diff = (means[5] - means[2]) / means[2] * 100
    out.append("| Rata-rata | " + " | ".join(decimal(m) for m in means) + f" | +{decimal(diff)} |")
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "evaluation" / "results_final3.csv")
    parser.add_argument("--ids", type=Path, default=ROOT / "evaluation" / "selected_questions.txt")
    parser.add_argument("--outdir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    ids, rows = load(args.input, args.ids)
    args.outdir.mkdir(parents=True, exist_ok=True)
    write_per_question(ids, rows, args.outdir / "per_question.csv")
    text = tables(ids, rows)
    (args.outdir / "tables.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
