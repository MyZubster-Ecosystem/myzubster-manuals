import importlib.util
import unittest
from pathlib import Path


class AgentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "assistant.py"
        spec = importlib.util.spec_from_file_location("agent", path)
        cls.agent = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.agent)

    def test_prompt_has_evidence_boundary(self):
        prompt = self.agent.system_prompt().lower()
        self.assertIn("evidence", prompt)
        self.assertIn("external settlement", prompt)

    def test_secret_detection(self):
        self.assertTrue(self.agent.has_secret("-----BEGIN " + chr(80) + "RIVATE " + chr(75) + "EY-----"))
        self.assertFalse(self.agent.has_secret("public documentation"))

    def test_chunks_preserve_text(self):
        data = "first paragraph\n\nsecond paragraph"
        self.assertIn("first paragraph", " ".join(self.agent.chunks(data, 20)))


if __name__ == "__main__":
    unittest.main()
