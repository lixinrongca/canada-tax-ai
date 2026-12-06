import streamlit as st
def thinking_spinner(message: str = "Thinking..."):
    """Custom styled spinner matching the dark gold tax UI theme."""
    return st.markdown(f"""
    <style>
    @keyframes spin {{
        0%   {{ transform: rotate(0deg);   }}
        100% {{ transform: rotate(360deg); }}
    }}
    @keyframes pulse {{
        0%, 100% {{ opacity: 1;   }}
        50%       {{ opacity: 0.4; }}
    }}
    .custom-spinner-wrap {{
        display:         flex;
        align-items:     center;
        gap:             14px;
        padding:         16px 24px;
        background:      #0d1f33;
        border:          1px solid rgba(196,163,95,0.25);
        border-radius:   12px;
        margin:          12px 0;
    }}
    .custom-spinner-ring {{
        width:        20px;
        height:       20px;
        border:       2px solid rgba(196,163,95,0.2);
        border-top:   2px solid #c4a35f;
        border-radius: 50%;
        animation:    spin 0.8s linear infinite;
        flex-shrink:  0;
    }}
    .custom-spinner-text {{
        font-family:     'DM Mono', monospace;
        font-size:       13px;
        color:           #c4a35f;
        letter-spacing:  1.5px;
        animation:       pulse 1.5s ease-in-out infinite;
    }}
    </style>
    <div class="custom-spinner-wrap">
        <div class="custom-spinner-ring"></div>
        <span class="custom-spinner-text">{message}</span>
    </div>
    """, unsafe_allow_html=True)

def scroll_to_bottom():
    """Inject a bottom anchor and scroll to it."""
    st.markdown("""
    <div id="chat-bottom"></div>
    <script>
        // Small delay ensures DOM is fully rendered before scrolling
        setTimeout(() => {
            const el = window.parent.document.getElementById("chat-bottom");
            if (el) {
                el.scrollIntoView({ behavior: "smooth", block: "end" });
            } else {
                window.parent.scrollTo({
                    top: window.parent.document.body.scrollHeight,
                    behavior: "smooth"
                });
            }
        }, 100);
    </script>
    """, unsafe_allow_html=True)

def attach_enter_scroll():
    """Call once at the top of your Streamlit app."""
    st.markdown("""
    <script>
    (function() {
        function scrollToBottom() {
            const selectors = [
                '[data-testid="stChatMessageContainer"]',
                '[data-testid="stAppViewContainer"]',
                '.main > div',
                'section.main',
            ];
            for (const sel of selectors) {
                const el = window.parent.document.querySelector(sel);
                if (el) el.scrollTop = el.scrollHeight;
            }
            window.parent.scrollTo({
                top:      window.parent.document.body.scrollHeight,
                behavior: "smooth"
            });
        }

        function attachEnterListener() {
            const input = window.parent.document.querySelector(
                '[data-testid="stChatInput"] textarea'
            );
            if (!input) { setTimeout(attachEnterListener, 300); return; }
            if (input.dataset.scrollListenerAttached) return;
            input.dataset.scrollListenerAttached = "true";

            input.addEventListener("keydown", (e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                    setTimeout(scrollToBottom, 300);
                    setTimeout(scrollToBottom, 800);
                }
            });
        }

        attachEnterListener();

        new MutationObserver(() => attachEnterListener())
            .observe(window.parent.document.body, { childList: true, subtree: true });
    })();
    </script>
    """, unsafe_allow_html=True)