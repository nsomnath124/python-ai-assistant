from datetime import datetime
import json
import os
import random
import secrets
import string

HISTORY_FILE = "chat_history.txt"
MEMORY_FILE = "memory.json"
EXPORT_FILE = "chat_export.txt"


def save_to_history(speaker, message):
  timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  with open(HISTORY_FILE, "a") as file:
    file.write(f"[{timestamp}] {speaker}: {message}\n")


def load_memory():
  if os.path.exists(MEMORY_FILE):
    try:
      with open(MEMORY_FILE, "r") as file:
        data = json.load(file)
        data.setdefault("user_name", None)
        data.setdefault("custom_qa", {})
        data.setdefault("notes", [])
        data.setdefault("active_quiz", None)
        return data
    except json.JSONDecodeError:
      pass
  return {"user_name": None, "custom_qa": {}, "notes": [], "active_quiz": None}


def save_memory(memory):
  with open(MEMORY_FILE, "w") as file:
    json.dump(memory, file, indent=2)


responses = {
    "greetings": [
        "Hello, {name}! How can I help you today?",
        "Hi {name}! What's on your mind?",
        "Hey {name}! Great to chat with you.",
        "Good to see you, {name}! Ready to chat?",
        "Hey there, {name}! Need a joke, quiz, password, or unit conversion?",
    ],
    "how_are_you": [
        "I'm running smoothly in Python! How are you doing, {name}?",
        "Doing great, {name}! Thanks for asking.",
        "All systems green and happy to help, {name}!",
        "Zero bugs so far today, {name}! How about you?",
    ],
    "jokes": [
        "Why do programmers prefer dark mode? Because light attracts bugs!",
        "Why did the Python developer go broke? Because they used up all their cache!",
        "How many programmers does it take to change a light bulb? None—that's a hardware problem.",
        "Why did the computer go to the doctor? Because it caught a virus!",
        "Why was the JavaScript developer sad? Because they didn't know how to 'null' their feelings.",
        "A SQL query walks into a bar, walks up to two tables, and asks: 'Can I join you?'",
        "Why do Java developers wear glasses? Because they don't C#!",
        "What is a computer's favorite snack? Microchips!",
        "Why did the scarecrow win an award? Because he was outstanding in his field!",
        "Why don't skeletons fight each other? They don't have the guts.",
        "What do you call a fake noodle? An impasta!",
        "Why did the bicycle fall over? Because it was two-tired!",
        "What do you call a bear with no teeth? A gummy bear!",
        "Why can't you trust atoms? Because they make up everything!",
        "What did the zero say to the eight? Nice belt!",
    ],
    "facts": [
        "Python was named after the comedy group Monty Python, not the snake!",
        "The first computer bug was an actual moth found stuck inside a computer in 1947.",
        "Honey never spoils—archaeologists have found 3,000-year-old edible honey in Egyptian tombs.",
        "Octopuses have three hearts and blue blood.",
        "The first email was sent by Ray Tomlinson in 1971—he sent it to himself!",
        "A single cloud can weigh more than a million pounds.",
    ],
    "happy": [
        "That's awesome to hear, {name}! Keep that great energy going.",
        "Love that for you, {name}! What's making today so good?",
        "Glad to hear it, {name}! Sounds like a great day.",
    ],
    "sad": [
        "I'm sorry you're feeling down, {name}. Take a short break if you can—you've got this!",
        "Hang in there, {name}. Sometimes a quick walk or a deep breath really helps.",
        "Sending good vibes your way, {name}. Want to hear a joke to cheer you up?",
    ],
}

quiz_questions = [
    {
        "q": "Which keyword is used to define a function in Python?\n  a) func\n  b) def\n  c) function\n  d) define",
        "a": "b",
        "text": "def",
    },
    {
        "q": "Which data type uses curly braces {key: value} in Python?\n  a) list\n  b) tuple\n  c) dictionary\n  d) string",
        "a": "c",
        "text": "dictionary",
    },
    {
        "q": "What does JSON stand for?\n  a) JavaScript Object Notation\n  b) Java System Online Network\n  c) Joined Script Output Name\n  d) None of these",
        "a": "a",
        "text": "JavaScript Object Notation",
    },
    {
        "q": "Which built-in Python module generates cryptographically strong passwords?\n  a) math\n  b) time\n  c) secrets\n  d) os",
        "a": "c",
        "text": "secrets",
    },
    {
        "q": "What is the output of print(2 ** 3) in Python?\n  a) 6\n  b) 8\n  c) 9\n  d) 5",
        "a": "b",
        "text": "8",
    },
]


def convert_units(text):
  parts = text.split()
  if len(parts) < 5 or parts[3] != "to":
    return "Use format: convert <number> <from> to <to>\nExamples: convert 10 km to miles | convert 25 c to f | convert 5 kg to lbs"
  try:
    value = float(parts[1])
  except ValueError:
    return "Please enter a valid number after 'convert'."
  src, dst = parts[2], parts[4]
  conversions = {
      ("km", "miles"): lambda v: v * 0.621371,
      ("miles", "km"): lambda v: v / 0.621371,
      ("c", "f"): lambda v: (v * 9 / 5) + 32,
      ("f", "c"): lambda v: (v - 32) * 5 / 9,
      ("kg", "lbs"): lambda v: v * 2.20462,
      ("lbs", "kg"): lambda v: v / 2.20462,
      ("m", "ft"): lambda v: v * 3.28084,
      ("ft", "m"): lambda v: v / 3.28084,
  }
  if (src, dst) in conversions:
    result = conversions[(src, dst)](value)
    return f"{value} {src} = {result:.2f} {dst}"
  return "Supported conversions: km<->miles, c<->f, kg<->lbs, m<->ft"


def get_reply(user_input, raw_input, user_name, memory):
  # 0. Check if answering an active quiz question
  if memory.get("active_quiz") and user_input in ("a", "b", "c", "d"):
    quiz = memory["active_quiz"]
    memory["active_quiz"] = None
    save_memory(memory)
    if user_input == quiz["a"]:
      return f"Correct! The answer is {quiz['a']}) {quiz['text']}. Type 'quiz' for another!"
    return f"Not quite! The correct answer was {quiz['a']}) {quiz['text']}. Type 'quiz' to try again!"

  # 1. Teach a new Q&A pair
  if user_input.startswith("learn:"):
    content = raw_input.split(":", 1)[1].strip()
    if "->" in content:
      question, answer = content.split("->", 1)
      question = question.strip().lower()
      answer = answer.strip()
      if question and answer:
        memory["custom_qa"][question] = answer
        save_memory(memory)
        return (
            f"Got it! Next time you say '{question}', I'll reply: '{answer}'."
        )
    return "To teach me, use the format: learn: question -> answer"

  # 2. List learned Q&A
  if user_input in ("learned", "list learned", "my qa"):
    if not memory["custom_qa"]:
      return "You haven't taught me any custom answers yet. Use: learn: question -> answer"
    lines = [f"  - {q} -> {a}" for q, a in memory["custom_qa"].items()]
    return "Here is what you've taught me:\n" + "\n".join(lines)

  # 3. Custom learned answers
  if user_input in memory["custom_qa"]:
    return memory["custom_qa"][user_input]

  # 4. Notes / To-Do list (add, view, delete specific, clear all)
  if user_input.startswith("note:"):
    note_text = raw_input.split(":", 1)[1].strip()
    if note_text:
      memory["notes"].append(note_text)
      save_memory(memory)
      return f"Saved note #{len(memory['notes'])}: '{note_text}'"
    return "Please write something after 'note:'. Example: note: Buy milk"

  if user_input.startswith("delete note "):
    try:
      idx = int(user_input.replace("delete note ", "", 1).strip()) - 1
      if 0 <= idx < len(memory["notes"]):
        removed = memory["notes"].pop(idx)
        save_memory(memory)
        return f"Deleted note #{idx + 1}: '{removed}'"
      return f"Invalid note number. You have {len(memory['notes'])} note(s)."
    except ValueError:
      return "Please provide a valid number. Example: delete note 1"

  if user_input in ("notes", "my notes", "todo"):
    if not memory["notes"]:
      return (
          "You don't have any saved notes yet. Add one with: note: your task"
      )
    lines = [f"  {i + 1}. {n}" for i, n in enumerate(memory["notes"])]
    return (
        "Your saved notes:\n"
        + "\n".join(lines)
        + "\n(Remove one with: delete note 1)"
    )

  if user_input == "clear notes":
    memory["notes"] = []
    save_memory(memory)
    return "All your notes have been cleared!"

  # 5. Export chat history
  if user_input == "export":
    if not os.path.exists(HISTORY_FILE):
      return "No chat history to export yet."
    with open(HISTORY_FILE, "r") as src, open(EXPORT_FILE, "w") as dst:
      dst.write(src.read())
    return f"Chat exported successfully to {EXPORT_FILE}! (In the web UI, you can also click the Export button to download it.)"

  # 6. View recent chat history
  if user_input == "history":
    if not os.path.exists(HISTORY_FILE):
      return "No chat history found yet."
    with open(HISTORY_FILE, "r") as file:
      lines = file.readlines()
    recent = "".join(lines[-10:]).strip()
    return f"Last 10 messages:\n{recent}"

  # 7. Password generator
  if user_input.startswith("password"):
    parts = user_input.split()
    length = 12
    if len(parts) > 1 and parts[1].isdigit():
      length = max(6, min(64, int(parts[1])))
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    pwd = "".join(secrets.choice(alphabet) for _ in range(length))
    return f"Generated {length}-character password:\n{pwd}"

  # 8. Coin flip & Dice roll
  if "flip coin" in user_input or user_input == "coin":
    return f"Coin flip result: {random.choice(['Heads', 'Tails'])}!"

  if "roll dice" in user_input or user_input == "dice":
    return f"You rolled a {random.randint(1, 6)}!"

  # 9. Quiz / Trivia game
  if user_input == "quiz":
    quiz = random.choice(quiz_questions)
    memory["active_quiz"] = quiz
    save_memory(memory)
    return f"Quiz Time!\n{quiz['q']}\n(Reply with a, b, c, or d)"

  # 10. Unit converter
  if user_input.startswith("convert "):
    return convert_units(user_input)

  # 11. Word & character counter
  if user_input.startswith("count:"):
    text = raw_input.split(":", 1)[1].strip()
    words = len(text.split())
    chars = len(text)
    return f"That has {words} word(s) and {chars} character(s)."

  # 12. Mood / Sentiment detection
  if any(
      word in user_input for word in ("happy", "great", "awesome", "excited")
  ):
    return random.choice(responses["happy"]).format(name=user_name)

  if any(
      word in user_input for word in ("sad", "tired", "stressed", "upset")
  ):
    return random.choice(responses["sad"]).format(name=user_name)

  # 13. Built-in intents
  if any(word in user_input for word in ("hello", "hi", "hey")):
    return random.choice(responses["greetings"]).format(name=user_name)

  elif "how are you" in user_input:
    return random.choice(responses["how_are_you"]).format(name=user_name)

  elif "joke" in user_input:
    return random.choice(responses["jokes"])

  elif "fact" in user_input:
    return "Fun Fact: " + random.choice(responses["facts"])

  elif "time" in user_input:
    return f"The current time is {datetime.now().strftime('%I:%M %p')}."

  elif "date" in user_input or "day" in user_input:
    return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."

  elif user_input.startswith("calc "):
    expression = user_input.replace("calc ", "", 1)
    try:
      allowed = set("0123456789+-*/(). ")
      if all(char in allowed for char in expression):
        return f"The answer is {eval(expression)}."
      return "Please use only numbers and +, -, *, /."
    except Exception:
      return "Sorry, I couldn't calculate that. Try something like: calc 10 + 5"

  elif user_input.startswith("change name "):
    new_name = raw_input.split(" ", 2)[2].strip().title()
    if new_name:
      memory["user_name"] = new_name
      save_memory(memory)
      return f"No problem! I'll call you {new_name} from now on."
    return "Please provide a name after 'change name '."

  elif "your name" in user_input or "who are you" in user_input:
    return "I'm your Python AI assistant—with jokes, facts, quiz, password generator, unit converter, notes, history, and JSON memory!"

  elif "help" in user_input:
    return (
        "Here is everything I can do:\n"
        "  - Password generator ('password' or 'password 16')\n"
        "  - Coin flip & Dice roll ('flip coin', 'roll dice')\n"
        "  - Quiz game ('quiz')\n"
        "  - Unit converter ('convert 10 km to miles', 'convert 25 c to f')\n"
        "  - Jokes & Fun facts ('joke', 'fact')\n"
        "  - Live time or date ('time', 'date')\n"
        "  - Calculator ('calc 25 * 4')\n"
        "  - Notes ('note: task', 'notes', 'delete note 1', 'clear notes')\n"
        "  - Learning ('learn: q -> a', 'learned')\n"
        "  - Word counter ('count: hello world')\n"
        "  - History & Export ('history', 'export')\n"
        "  - Mood detection (happy/sad/tired) & Change name ('change name Alex')"
    )

  else:
    return (
        f"I don't know that yet, {user_name}. You can teach me with:\n"
        f"  learn: {user_input} -> your answer"
    )


def main():
  print("=== AI Chatbot ===")
  memory = load_memory()

  if not memory["user_name"]:
    name = input("AI: Before we start, what's your name? ").strip()
    memory["user_name"] = name if name else "friend"
    save_memory(memory)
    welcome = (
        f"Nice to meet you, {memory['user_name']}! Type 'help' to see all my"
        " features."
    )
  else:
    welcome = (
        f"Welcome back, {memory['user_name']}! Type 'help' to see all my"
        " features, or 'quit' to exit."
    )

  print(f"AI: {welcome}\n")
  save_to_history("AI", welcome)

  while True:
    user_name = memory["user_name"]
    raw_input = input(f"{user_name}: ").strip()
    user_input = raw_input.lower()

    if not user_input:
      continue

    save_to_history(user_name, raw_input)

    if user_input in ("quit", "exit"):
      reply = (
          f"Goodbye, {user_name}! Everything is saved to {MEMORY_FILE} and"
          f" {HISTORY_FILE}."
      )
      print(f"AI: {reply}")
      save_to_history("AI", reply)
      break

    reply = get_reply(user_input, raw_input, user_name, memory)
    print(f"AI: {reply}")
    save_to_history("AI", reply)


if __name__ == "__main__":
  main()
