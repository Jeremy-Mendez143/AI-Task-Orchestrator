async function sendMessage() {
  const input = document.getElementById("input");
  const text = input.value;
  if (!text) return;

  addMessage(text, "user");
  input.value = "";

  // Loading indicator (chatGPT-style)
  const loadingId = addMessage("Thinking...", "bot");

  const res = await fetch("http://127.0.0.1:5000/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input: text }),
  });

  const data = await res.json();

  // remove "Thinking..."
  removeMessage(loadingId);

  // STREAM-STYLE OUTPUT
  if (data.answer) {
    addMessage(data.answer, "bot");
  } else {
    addMessage("No response", "bot");
  }
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function addMessage(text, type) {
  const div = document.createElement("div");
  const id = Date.now() + Math.random();

  div.className = `msg ${type}`;
  div.innerText = text;
  div.id = id;

  document.getElementById("messages").appendChild(div);
  return id;
}

function removeMessage(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}
