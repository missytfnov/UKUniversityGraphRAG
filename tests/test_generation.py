import os
import unittest
from unittest.mock import patch, Mock
from src.generation import GeminiGenerator, prepare_context, answer_question


class GenerationTests(unittest.TestCase):
    def test_context_both_modes(self):
        for mode in ("graph", "community"):
            context, result = prepare_context("Which universities are in Scotland?", mode)
            self.assertIn("Scotland", context)
            self.assertTrue(result["truncated"])

    def test_no_evidence_skips_model(self):
        generator = Mock()
        result = answer_question("Unknown institution", generator=generator)
        generator.generate.assert_not_called()
        self.assertIn("No matching evidence", result["answer"])

    def test_generation_with_fake_model(self):
        generator = Mock()
        generator.generate.return_value = {"answer": "Oxford is in South East England.",
                                           "usage": {"totalTokenCount": 12}}
        result = answer_question("Where is University of Oxford?", generator=generator)
        self.assertIn("Oxford", result["answer"])
        self.assertEqual(result["usage"]["totalTokenCount"], 12)
        self.assertIn("South East England", generator.generate.call_args.args[1])

    def test_llm_only_skips_retrieval(self):
        generator = Mock()
        generator.generate.return_value = {"answer": "An answer", "usage": {}}
        with patch("src.generation.load_graph", side_effect=AssertionError("Graph loaded")):
            result = answer_question("Where is University of Oxford?", mode="llm", generator=generator)
        generator.generate.assert_called_once_with("Where is University of Oxford?")
        self.assertIsNone(result["retrieval"])
        self.assertEqual(result["retrieval_seconds"], 0)

    def test_llm_only_request_has_no_context(self):
        import io, json
        response = {"candidates": [{"content": {"parts": [{"text": "Answer"}]}}]}
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-value"}), \
             patch("src.generation.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as send:
            GeminiGenerator().generate("A question")
        body = json.loads(send.call_args.args[0].data)
        self.assertEqual(body["contents"][0]["parts"][0]["text"], "A question")
        self.assertNotIn("Dataset context", json.dumps(body))

    def test_missing_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "GEMINI_API_KEY"):
                GeminiGenerator().generate("Question", "Context")

    def test_api_response_parsing(self):
        import io, json
        response = {"candidates": [{"content": {"parts": [{"text": "Answer"}]},
                                    "finishReason": "STOP"}],
                    "usageMetadata": {"totalTokenCount": 9}}
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-value"}), \
             patch("src.generation.urlopen", return_value=io.BytesIO(json.dumps(response).encode())):
            result = GeminiGenerator().generate("Question", "Context")
        self.assertEqual(result["answer"], "Answer")
        self.assertEqual(result["usage"]["totalTokenCount"], 9)


if __name__ == "__main__":
    unittest.main()
