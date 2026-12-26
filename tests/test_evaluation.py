import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from src.evaluation import load_questions, score_answer, run_evaluation, summarize, judge_answer


class EvaluationTests(unittest.TestCase):
    def test_reference_set(self):
        self.assertGreaterEqual(len(load_questions()), 10)

    def test_scoring(self):
        self.assertEqual(score_answer("Scotland.", "Scotland", [["Scotland"]]), (1, 1))
        self.assertEqual(score_answer("12", "2", [["2"]]), (0, 0))
        self.assertEqual(score_answer("Oxford", "Oxford and Cambridge",
                                      [["Oxford"], ["Cambridge"]]), (0, 0.5))

    def test_offline_run_and_summary(self):
        questions = load_questions()[:2]
        generator = SimpleNamespace(model="fake")
        def fake_answer(question, mode, generator):
            return {"answer": "Scotland", "usage": {"promptTokenCount": 4, "totalTokenCount": 6},
                    "retrieval_seconds": 0, "generation_seconds": 0.1}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results.csv"
            run_evaluation(questions, path, generator=generator, answer_fn=fake_answer)
            summary = summarize(path)
            self.assertEqual(summary["llm"]["runs"], 2)
            self.assertEqual(summary["graph"]["total_tokens"], 6)
            with self.assertRaises(FileExistsError):
                run_evaluation(questions, path, generator=generator, answer_fn=fake_answer)

    def test_judge_parsing(self):
        class FakeJudge:
            def generate(self, prompt, instruction=None):
                return {"answer": '{"verdict": "benar", "reason": "Matches"}'}
        self.assertEqual(judge_answer(FakeJudge(), "Q", "A", "A"), (1, "Matches"))


if __name__ == "__main__":
    unittest.main()
