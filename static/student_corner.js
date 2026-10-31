
const messagesContainer = document.getElementById("chat-messages");
const emptyState = document.getElementById("empty-state");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const statusElement = document.getElementById("connection-status");
const errorElement = document.getElementById("chat-error");

let socket = null;
let reconnectTimer = null;
let manuallyClosed = false;

function setStatus(status, label) {
    statusElement.textContent = label;
    statusElement.className = "status " + status;
    sendButton.disabled = status !== "online";
}

function showError(message) {
    errorElement.textContent = message;
}

function formatTime(value) {
    if (!value) return "";

    const date = new Date(value.endsWith("Z") ? value : value + "Z");

    if (Number.isNaN(date.getTime())) return "";

    return date.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });
}

function addMessage(message) {
    if (!message || typeof message.message !== "string") return;

    if (emptyState) {
        emptyState.remove();
    }

    const currentName = document.body.dataset.studentName || "";
    const isOwnMessage = message.student_name === currentName;

    const wrapper = document.createElement("article");
    wrapper.className = "message" + (isOwnMessage ? " own" : "");

    const meta = document.createElement("div");
    meta.className = "message-meta";
    meta.textContent = message.student_name || "Student";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = message.message;

    const time = document.createElement("time");
    time.className = "message-time";
    time.textContent = formatTime(message.created_at);

    bubble.appendChild(time);
    wrapper.append(meta, bubble);
    messagesContainer.appendChild(wrapper);

    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function connectChat() {
    manuallyClosed = false;
    clearTimeout(reconnectTimer);

    setStatus("connecting", "Connecting...");
    showError("");

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const socketUrl = `${protocol}//${window.location.host}/ws/student-corner`;

    socket = new WebSocket(socketUrl);

    socket.addEventListener("open", () => {
        setStatus("online", "Connected");
        showError("");
    });

    socket.addEventListener("message", (event) => {
        try {
            const data = JSON.parse(event.data);

            if (data.type === "history" && Array.isArray(data.messages)) {
                messagesContainer.replaceChildren();

                if (data.messages.length === 0) {
                    const empty = document.createElement("p");
                    empty.className = "empty-state";
                    empty.textContent = "No messages yet. Start the conversation!";
                    messagesContainer.appendChild(empty);
                } else {
                    data.messages.forEach(addMessage);
                }
            } else if (data.type === "message") {
                addMessage(data.message);
            }
        } catch (error) {
            console.error("Unable to read chat message:", error);
        }
    });

    socket.addEventListener("close", (event) => {
        if (event.code === 1008) {
            setStatus("offline", "Login required");
            showError("Your session may have expired. Please log in again.");
            return;
        }

        setStatus("offline", "Disconnected");

        if (!manuallyClosed) {
            reconnectTimer = setTimeout(connectChat, 3000);
        }
    });

    socket.addEventListener("error", () => {
        setStatus("offline", "Connection issue");
        showError("Unable to connect to chat. Check that the server is running.");
    });
}

chatForm.addEventListener("submit", (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message || !socket || socket.readyState !== WebSocket.OPEN) {
        return;
    }

    if (message.length > 1000) {
        showError("Messages must be 1000 characters or fewer.");
        return;
    }

    socket.send(JSON.stringify({ message }));
    messageInput.value = "";
    showError("");
    messageInput.focus();
});

window.addEventListener("beforeunload", () => {
    manuallyClosed = true;
    clearTimeout(reconnectTimer);

    if (socket) {
        socket.close();
    }
});

connectChat();
