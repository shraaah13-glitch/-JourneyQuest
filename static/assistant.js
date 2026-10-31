document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("message-input");
    const sendButton = document.getElementById("send-button");
    const messagesContainer = document.getElementById("messages");
    const welcome = document.getElementById("welcome");
    const status = document.getElementById("chat-status");
    const newChatButton = document.getElementById("new-chat");
    const clearChatButton = document.getElementById("clear-chat");
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menu-toggle");

    let conversation = [];
    let busy = false;

    function setStatus(message) {
        status.textContent = message;
    }

    function scrollToLatest() {
        requestAnimationFrame(() => {
            window.scrollTo({
                top: document.body.scrollHeight,
                behavior: "smooth"
            });
        });
    }

    function escapeHTML(value) {
        return value.replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[character]);
    }

    // Render a small, safe subset of Markdown without external libraries.
    function renderMarkdown(text) {
        const escaped = escapeHTML(text);
        const lines = escaped.split("\n");
        const fragment = document.createDocumentFragment();

        let list = null;
        let listType = null;
        let paragraph = [];

        function flushParagraph() {
            if (!paragraph.length) return;

            const p = document.createElement("p");
            p.innerHTML = formatInline(paragraph.join(" "));
            fragment.appendChild(p);
            paragraph = [];
        }

        function closeList() {
            if (list) {
                fragment.appendChild(list);
                list = null;
                listType = null;
            }
        }

        function formatInline(value) {
            return value
                .replace(/`([^`]+)`/g, "<code>$1</code>")
                .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
                .replace(/(^|[^\*])\*([^\*]+)\*/g, "$1<em>$2</em>");
        }

        for (const line of lines) {
            const trimmed = line.trim();

            if (!trimmed) {
                flushParagraph();
                closeList();
                continue;
            }

            const heading = trimmed.match(/^#{1,3}\s+(.+)$/);
            if (heading) {
                flushParagraph();
                closeList();

                const h = document.createElement("h3");
                h.innerHTML = formatInline(heading[1]);
                fragment.appendChild(h);
                continue;
            }

            const bullet = trimmed.match(/^[-*]\s+(.+)$/);
            const numbered = trimmed.match(/^\d+[.)]\s+(.+)$/);

            if (bullet || numbered) {
                flushParagraph();

                const desiredType = bullet ? "ul" : "ol";
                if (listType !== desiredType) {
                    closeList();
                    list = document.createElement(desiredType);
                    listType = desiredType;
                }

                const item = document.createElement("li");
                item.innerHTML = formatInline((bullet || numbered)[1]);
                list.appendChild(item);
                continue;
            }

            closeList();
            paragraph.push(trimmed);
        }

        flushParagraph();
        closeList();

        return fragment;
    }

    function addMessage(role, text) {
        const message = document.createElement("article");
        message.className = `message ${role}`;

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = role === "user" ? "YOU" : "JQ";
        avatar.setAttribute("aria-hidden", "true");

        const body = document.createElement("div");
        body.className = "message-body";

        const label = document.createElement("div");
        label.className = "message-role";
        label.textContent = role === "user" ? "You" : "JQ Assistant";

        const textContainer = document.createElement("div");
        textContainer.className = "message-text";

        if (role === "user") {
            textContainer.textContent = text;
        } else {
            textContainer.appendChild(renderMarkdown(text));
        }

        body.append(label, textContainer);
        message.append(avatar, body);
        messagesContainer.appendChild(message);

        return message;
    }

    function showTyping() {
        const message = document.createElement("article");
        message.className = "message assistant";
        message.id = "typing-message";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "JQ";

        const body = document.createElement("div");
        body.className = "message-body";

        const label = document.createElement("div");
        label.className = "message-role";
        label.textContent = "JQ Assistant is thinking";

        const dots = document.createElement("div");
        dots.className = "typing-indicator";
        dots.setAttribute("aria-label", "Generating a response");

        for (let i = 0; i < 3; i++) {
            dots.appendChild(document.createElement("span"));
        }

        body.append(label, dots);
        message.append(avatar, body);
        messagesContainer.appendChild(message);

        scrollToLatest();
    }

    function removeTyping() {
        document.getElementById("typing-message")?.remove();
    }

    function resetChat() {
        if (busy) return;

        conversation = [];
        messagesContainer.replaceChildren();
        welcome.classList.remove("hidden");
        setStatus("");
        input.value = "";
        resizeInput();
        input.focus();
    }

    function resizeInput() {
        input.style.height = "auto";
        input.style.height = `${Math.min(input.scrollHeight, 180)}px`;
    }

    async function sendMessage(message) {
        if (busy || !message.trim()) return;

        const cleanMessage = message.trim();
        if (cleanMessage.length > 4000) {
            setStatus("Please keep your message under 4,000 characters.");
            return;
        }

        welcome.classList.add("hidden");
        addMessage("user", cleanMessage);

        conversation.push({
            role: "user",
            content: cleanMessage
        });

        input.value = "";
        resizeInput();

        busy = true;
        sendButton.disabled = true;
        setStatus("JQ Assistant is preparing a response...");
        showTyping();

        try {
            const response = await fetch("/api/assistant/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    messages: conversation.slice(-12)
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Unable to get a response. Please try again."
                );
            }

            if (typeof data.reply !== "string" || !data.reply.trim()) {
                throw new Error("The assistant returned an empty response.");
            }

            conversation.push({
                role: "assistant",
                content: data.reply
            });

            removeTyping();
            addMessage("assistant", data.reply);
            setStatus("");
            scrollToLatest();
        } catch (error) {
            removeTyping();

            // Remove the failed user message from history so it can be retried.
            conversation.pop();

            setStatus(
                error.message ||
                "Could not connect to JQ Assistant. Check the server and try again."
            );
        } finally {
            busy = false;
            sendButton.disabled = false;
            input.focus();
        }
    }

    form.addEventListener("submit", event => {
        event.preventDefault();
        sendMessage(input.value);
    });

    input.addEventListener("input", resizeInput);

    input.addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    });

    document.querySelectorAll(".suggestion[data-prompt]").forEach(button => {
        button.addEventListener("click", () => {
            sendMessage(button.dataset.prompt);
        });
    });

    newChatButton.addEventListener("click", () => {
        resetChat();
        sidebar.classList.remove("open");
    });

    clearChatButton.addEventListener("click", resetChat);

    menuToggle.addEventListener("click", () => {
        sidebar.classList.toggle("open");
    });

    document.addEventListener("click", event => {
        if (
            window.innerWidth <= 760 &&
            sidebar.classList.contains("open") &&
            !sidebar.contains(event.target) &&
            !menuToggle.contains(event.target)
        ) {
            sidebar.classList.remove("open");
        }
    });
});
