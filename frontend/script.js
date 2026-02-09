const messagesEl = document.getElementById("messages");
const form = document.getElementById("chatForm");
const promptInput = document.getElementById("prompt");

// Chat functions
function appendMessage(role, text) {
    const wrap = document.createElement("div");
    wrap.className = `msg ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerText = text;

    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
}

function setTyping(on) {
    let el = document.querySelector(".typing");
    if (on) {
        if (!el) {
            el = document.createElement("div");
            el.className = "msg bot typing";
            el.innerHTML = '<div class="bubble">●●●</div>';
            messagesEl.appendChild(el);
            messagesEl.scrollTop = messagesEl.scrollHeight;
        }
    } else {
        if (el) el.remove();
    }
}

async function askBackend(question) {
    setTyping(true);
    try {
        const res = await fetch("http://127.0.0.1:8000/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question })
        });

        if (!res.ok) throw new Error("Network error");
        const data = await res.json();
        return data.answer || "No answer found.";
    } catch (err) {
        console.error(err);
        return "Sorry, something went wrong.";
    } finally {
        setTyping(false);
    }
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const question = promptInput.value.trim();
    if (!question) return;

    appendMessage("user", question);
    promptInput.value = "";

    const answer = await askBackend(question);
    appendMessage("bot", answer);
});

// Ctrl + Enter shortcut
promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        form.requestSubmit();
    }
});

// Welcome message
appendMessage("bot", "Hello! I can search the uploaded PDFs. Ask me anything.");
