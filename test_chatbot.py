import unittest
from chatbot import convert_units, get_reply

class TestChatbot(unittest.TestCase):
    def setUp(self):
        self.memory = {
            "user_name": "Somnath",
            "custom_qa": {},
            "notes": [],
            "active_quiz": None,
        }

    def test_calculator(self):
        reply = get_reply("calc 25 * 4", "calc 25 * 4", "Somnath", self.memory)
        self.assertIn("100", reply)

    def test_unit_converter(self):
        self.assertIn("6.21 miles", convert_units("convert 10 km to miles"))
        self.assertIn("77.00 f", convert_units("convert 25 c to f"))

    def test_password_generator(self):
        reply = get_reply("password 16", "password 16", "Somnath", self.memory)
        self.assertIn("16-character password", reply)

    def test_word_counter(self):
        reply = get_reply("count: hello world", "count: hello world", "Somnath", self.memory)
        self.assertIn("2 word(s)", reply)

    def test_notes_lifecycle(self):
        add = get_reply("note: buy coffee", "note: Buy coffee", "Somnath", self.memory)
        self.assertIn("Saved note #1", add)
        view = get_reply("notes", "notes", "Somnath", self.memory)
        self.assertIn("Buy coffee", view)
        delete = get_reply("delete note 1", "delete note 1", "Somnath", self.memory)
        self.assertIn("Deleted note #1", delete)

    def test_learning_mode(self):
        learn = get_reply(
            "learn: my team -> engineering",
            "learn: my team -> Engineering",
            "Somnath",
            self.memory,
        )
        self.assertIn("Got it!", learn)
        ask = get_reply("my team", "my team", "Somnath", self.memory)
        self.assertEqual(ask, "Engineering")

    def test_coin_and_dice(self):
        coin = get_reply("flip coin", "flip coin", "Somnath", self.memory)
        self.assertTrue("Heads" in coin or "Tails" in coin)
        dice = get_reply("roll dice", "roll dice", "Somnath", self.memory)
        self.assertIn("You rolled a", dice)

if __name__ == "__main__":
    unittest.main()
