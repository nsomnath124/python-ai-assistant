from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from chatbot import get_reply, load_memory, save_memory, save_to_history

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Somnath's AI Chatbot</title>
  <style>
    :root {
      --bg: #0f172a;
      --box: #1e293b;
      --header: #334155;
      --text: #f8fafc;
      --ai-bg: #334155;
      --ai-text: #f1f5f9;
      --input-bg: #0f172a;
      --chip-bg: #334155;
    }
    body.light {
      --bg: #e2e8f0;
      --box: #ffffff;
      --header: #f1f5f9;
      --text: #0f172a;
      --ai-bg: #f1f5f9;
      --ai-text: #1e293b;
      --input-bg: #f8fafc;
      --chip-bg: #e2e8f0;
    }
    body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: var(--bg); color: var(--text); display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; transition: 0.2s; }
    .chat-box { width: 480px; max-width: 94vw; height: 660px; background: var(--box); border-radius: 16px; display: flex; flex-direction: column; overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.3); }
    .header { background: var(--header); padding: 14px 18px; font-weight: 600; font-size: 15px; display: flex; justify-content: space-between; align-items: center; }
    .header-actions { display: flex; align-items: center; gap: 8px; }
    .badge { font-size: 10px; background: #22c55e; color: #052e16; padding: 3px 8px; border-radius: 99px; font-weight: 700; }
    .icon-btn { background: transparent; border: 1px solid rgba(148,163,184,0.4); color: var(--text); padding: 4px 8px; border-radius: 6px; font-size: 11px; cursor: pointer; }
    .icon-btn:hover { opacity: 0.8; }
    .messages { flex: 1; padding: 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; }
    .msg { max-width: 82%; padding: 10px 14px; border-radius: 14px; font-size: 14px; line-height: 1.45; white-space: pre-wrap; }
    .user { align-self: flex-end; background: #3b82f6; color: #fff; border-bottom-right-radius: 4px; }
    .ai { align-self: flex-start; background: var(--ai-bg); color: var(--ai-text); border-bottom-left-radius: 4px; }
    .quick-bar { display: flex; gap: 6px; padding: 8px 12px; background: var(--box); border-top: 1px solid rgba(148,163,184,0.15); overflow-x: auto; }
    .chip { background: var(--chip-bg); color: var(--text); border: none; padding: 5px 10px; border-radius: 99px; font-size: 12px; cursor: pointer; white-space: nowrap; }
    .chip:hover { background: #3b82f6; color: #fff; }
    .input-area { display: flex; padding: 12px; background: var(--input-bg); gap: 8px; }
    input { flex: 1; padding: 10px 14px; border-radius: 10px; border: 1px solid rgba(148,163,184,0.2); outline: none; background: var(--box); color: var(--text); font-size: 14px; }
    button.send-btn { padding: 10px 18px; border: none; border-radius: 10px; background: #3b82f6; color: #fff; font-weight: 600; cursor: pointer; }
    button.send-btn:hover { background: #2563eb; }
  </style>
</head>
<body>
  <div class="chat-box">
    <div class="header">
      <span>Python AI Assistant</span>
      <div class="header-actions">
        <button class="icon-btn" onclick="toggleTheme()">Theme</button>
        <button class="icon-btn" onclick="clearChat()">Clear</button>
        <span class="badge">ONLINE</span>
      </div>
    </div>
    <div class="messages" id="messages">
      <div class="msg ai">Hi! I'm connected to your Python chatbot. Click a quick button below or type <b>help</b>!</div>
    </div>
    <div class="quick-bar">
      <button class="chip" onclick="quickSend('joke')">Joke</button>
      <button class="chip" onclick="quickSend('fact')">Fun Fact</button>
      <button class="chip" onclick="quickSend('time')">Time</button>
      <button class="chip" onclick="quickSend('date')">Date</button>
      <button class="chip" onclick="quickSend('notes')">My Notes</button>
      <button class="chip" onclick="quickSend('history')">History</button>
      <button class="chip" onclick="quickSend('help')">Help</button>
    </div>
    <form class="input-area" onsubmit="sendMessage(event)">
      <input type="text" id="userInput" placeholder="Type a message..." autocomplete="off" />
      <button class="send-btn" type="submit">Send</button>
    </form>
  </div>
  <script>
    const messagesDiv = document.getElementById('messages');
    const inputEl = document.getElementById('userInput');

    function addMsg(text, sender) {
      const div = document.createElement('div');
      div.className = 'msg ' + sender;
      div.textContent = text;
      messagesDiv.appendChild(div);
      messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }

    function toggleTheme() {
      document.body.classList.toggle('light');
    }

    function clearChat() {
      messagesDiv.innerHTML = '<div class="msg ai">Chat cleared! How can I help you next?</div>';
    }

    async function sendText(text) {
      if (!text) return;
      addMsg(text, 'user');
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      });
      const data = await res.json();
      addMsg(data.reply, 'ai');
    }

    async function sendMessage(e) {
      e.preventDefault();
      const text = inputEl.value.trim();
      inputEl.value = '';
      await sendText(text);
    }

    async function quickSend(cmd) {
      await sendText(cmd);
    }
  </script>
</body>
</html>
"""


class ChatHandler(BaseHTTPRequestHandler):

  def do_GET(self):
    self.send_response(200)
    self.send_header("Content-type", "text/html")
    self.end_headers()
    self.wfile.write(HTML_PAGE.encode("utf-8"))

  def do_POST(self):
    if self.path == "/chat":
      length = int(self.headers.get("Content-Length", 0))
      body = self.rfile.read(length).decode("utf-8")
      data = json.loads(body)
      raw_input = data.get("message", "").strip()
      user_input = raw_input.lower()

      memory = load_memory()
      user_name = memory["user_name"] or "friend"

      save_to_history(user_name, raw_input)
      reply = get_reply(user_input, raw_input, user_name, memory)
      save_to_history("AI", reply)

      self.send_response(200)
      self.send_header("Content-type", "application/json")
      self.end_headers()
      self.wfile.write(json.dumps({"reply": reply}).encode("utf-8"))

  def log_message(self, format, *args):
    pass


if __name__ == "__main__":
  server = HTTPServer(("localhost", 8000), ChatHandler)
  print("Web Chatbot running! Open this link in your browser:")
  print("  http://localhost:8000")
  print("(Press Ctrl + C in this terminal to stop the server)")
  server.serve_forever()
