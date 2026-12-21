import importlib.util
import os
import unittest
from unittest.mock import patch

HAS_STREAMLIT = importlib.util.find_spec("streamlit") is not None


@unittest.skipUnless(HAS_STREAMLIT, "Install requirements-app.txt to test the UI.")
class ChatbotUITests(unittest.TestCase):
    def test_mode_selection_and_chat(self):
        from streamlit.testing.v1 import AppTest
        from pathlib import Path

        def fake_answer(question, mode, limit, top_k):
            return {"answer": f"Answer in {mode}", "usage": {"totalTokenCount": 12},
                    "retrieval_seconds": 0.1, "generation_seconds": 0.2}

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-value"}), \
             patch("src.generation.answer_question", side_effect=fake_answer) as answer:
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
            self.assertFalse(app.exception)
            app.radio[0].set_value("Graph RAG").run()
            app.chat_input[0].set_value("Where is University of Oxford?").run()
            self.assertFalse(app.exception)
            self.assertEqual(answer.call_args.kwargs["mode"], "graph")
            app.radio[0].set_value("LLM Only").run()
            self.assertEqual(app.session_state["histories"]["llm"], [])
            self.assertEqual(len(app.session_state["histories"]["graph"]), 2)


if __name__ == "__main__":
    unittest.main()
