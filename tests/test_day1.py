"""Day 1 smoke tests. Run: python -m unittest discover -s tests -v"""
import unittest

from app.llm import MockLLM
from app.prompts import SYSTEM_PROMPT


class TestMockLLM(unittest.TestCase):
    def test_mock_echoes_last_user_message(self):
        llm = MockLLM()
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "周六去武功山"},
        ]
        result = llm.chat(messages)
        self.assertIn("武功山", result.text)
        self.assertIn("2 条历史消息", result.text)

    def test_history_grows_each_turn(self):
        llm = MockLLM()
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for text in ["你好", "我刚才说了什么"]:
            messages.append({"role": "user", "content": text})
            result = llm.chat(messages)
            messages.append({"role": "assistant", "content": result.text})
        self.assertEqual(len(messages), 5)  # system + 2*(user+assistant)


if __name__ == "__main__":
    unittest.main()
