(() => {
  /* ----------------------------------------------------------
    Predefined response rules  matched top-to-bottom
  ---------------------------------------------------------- */
  const RULES = [
    {
      match: /\b(hi|hello|hey|howdy|greetings|sup)\b/i,
      reply: "Hello! How can I help you today?",
    },
    {
      match: /\b(contact|reach|email|phone|get in touch|enquir|inquir|support)\b/i,
      reply: 'You can reach our team via our <a href="/contact" class="chat-link">Contact page</a>. We usually respond within one business day.',
    },
    {
      match: /\b(event|conference|summit|webinar|meet|agenda|speaker)\b/i,
      reply: 'Check out our upcoming industrial AI events on the <a href="/events" class="chat-link">Events page</a>.',
    },
    {
      match: /\b(product|pricing|plan|feature|capability|demo|trial|solution)\b/i,
      reply: 'Explore our platform capabilities and pricing on the <a href="/product" class="chat-link">Product page</a>.',
    },
    {
      match: /\b(blog|article|insight|news|research|report|case study)\b/i,
      reply: 'Read our latest technical briefs and industry insights on the <a href="/blog" class="chat-link">Blog</a>.',
    },
    {
      match: /\b(home|homepage|main|start|landing)\b/i,
      reply: 'Head back to our <a href="/" class="chat-link">Home page</a> to see the full platform overview.',
    },
    {
      match: /\b(admin|dashboard|login|portal)\b/i,
      reply: 'The admin panel is restricted. You can access the login at <a href="/admin/login" class="chat-link">Admin Login</a>.',
    },
    {
      match: /\b(who|what|about|company|alinsight|ai.solution)\b/i,
      reply: "AI-Solution is an industrial AI automation company headquartered in Sunderland, UK. We specialise in predictive maintenance, energy optimisation, and real-time operational intelligence.",
    },
    {
      match: /\b(thank|thanks|cheers|appreciate|helpful)\b/i,
      reply: "You're welcome! Is there anything else I can help you with?",
    },
    {
      match: /\b(bye|goodbye|see you|later|done|exit)\b/i,
      reply: "Goodbye! Feel free to chat again anytime. Have a great day!",
    },
  ];

  const FALLBACK =
    "I can help you with our <a href='/product' class='chat-link'>products</a>, <a href='/events' class='chat-link'>events</a>, <a href='/blog' class='chat-link'>blog</a>, or <a href='/contact' class='chat-link'>contact info</a>. What would you like to know?";

  /* ----------------------------------------------------------
     Helpers
  ---------------------------------------------------------- */
  function getNow() {
    const d = new Date();
    return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  }

  function scrollBottom(el) {
    el.scrollTop = el.scrollHeight;
  }

  function appendMessage(container, role, html, time) {
    const wrap = document.createElement("div");
    wrap.className = `msg ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = role === "bot" ? "AI" : "U";

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";

    const textEl = document.createElement("p");
    if (role === "bot") {
      textEl.innerHTML = html;
    } else {
      textEl.textContent = html;
    }

    const timeEl = document.createElement("span");
    timeEl.className = "msg-time";
    timeEl.textContent = time || getNow();

    bubble.appendChild(textEl);
    bubble.appendChild(timeEl);
    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    container.appendChild(wrap);
    scrollBottom(container);
    return wrap;
  }

  function showTyping(container) {
    const wrap = document.createElement("div");
    wrap.className = "msg bot";
    wrap.id = "typing-indicator";

    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = "AI";

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";

    const dots = document.createElement("div");
    dots.className = "typing-indicator";
    for (let i = 0; i < 3; i++) dots.appendChild(document.createElement("span"));

    bubble.appendChild(dots);
    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    container.appendChild(wrap);
    scrollBottom(container);
    return wrap;
  }

  /* ----------------------------------------------------------
     Resolve reply for user input
  ---------------------------------------------------------- */
  function getReply(text) {
    for (const rule of RULES) {
      if (rule.match.test(text)) return rule.reply;
    }
    return FALLBACK;
  }

  /* ----------------------------------------------------------
     Send message
  ---------------------------------------------------------- */
  function sendMessage(container, input) {
    const text = input.value.trim();
    if (!text) return;

    input.value = "";
    input.disabled = true;

    appendMessage(container, "user", text, getNow());

    const typingEl = showTyping(container);

    setTimeout(() => {
      typingEl.remove();
      appendMessage(container, "bot", getReply(text), getNow());
      input.disabled = false;
      input.focus();
    }, 600);
  }

  /* ----------------------------------------------------------
     DOM wiring
  ---------------------------------------------------------- */
  document.addEventListener("DOMContentLoaded", () => {
    const container = document.getElementById("chat-messages");
    const input     = document.getElementById("chat-input");
    const sendBtn   = document.getElementById("send-btn");
    const closeBtn  = document.getElementById("close-assistant");
    const card      = document.getElementById("ai-assistant-card");
    const fab       = document.getElementById("chat-fab");

    if (!container) return;

    // Greeting on load
    appendMessage(
      container,
      "bot",
      "Hello! I'm ALINSIGHT, your AI Solutions Assistant. How can I help you today?",
      getNow()
    );

    // Toggle chat open/close
    fab?.addEventListener("click", () => {
      const isOpen = card.classList.toggle("chat-open");
      fab.classList.toggle("chat-fab-active", isOpen);
      if (isOpen) input?.focus();
    });

    closeBtn?.addEventListener("click", () => {
      card.classList.remove("chat-open");
      fab?.classList.remove("chat-fab-active");
    });

    const send = () => sendMessage(container, input);
    sendBtn?.addEventListener("click", send);
    input?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) send();
    });
  });
})();
