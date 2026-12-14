import textwrap
import time
import requests
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Customer Support",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_URL = "http://127.0.0.1:8000/chat"
HEALTH_URL = "http://127.0.0.1:8000/health"


# =========================================================
# 2. SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# 3. HTML HELPER
# =========================================================

def html_block(content):
    clean = textwrap.dedent(content).strip()

    clean = "\n".join(
        line for line in clean.splitlines()
        if line.strip()
    )

    st.markdown(
        clean,
        unsafe_allow_html=True
    )

# =========================================================
# 4. GLASSMORPHISM DESIGN
# =========================================================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Cairo:wght@400;500;600;700;800&display=swap');

    :root {
        --blue-900: #12366f;
        --blue-800: #174b9b;
        --blue-700: #1d5fc2;
        --blue-600: #2878df;
        --blue-100: #eaf3ff;
        --text-main: #17365f;
        --text-muted: #6c7f99;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', 'Cairo', sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(
                circle at 8% 12%,
                rgba(96,165,250,.15),
                transparent 28%
            ),
            radial-gradient(
                circle at 92% 42%,
                rgba(147,197,253,.18),
                transparent 30%
            ),
            linear-gradient(
                180deg,
                #f7fbff 0%,
                #eef5ff 52%,
                #f9fcff 100%
            );
    }

    [data-testid="stHeader"] {
        background: rgba(255,255,255,0);
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .main .block-container {
        max-width: 1180px;
        padding-top: 1.2rem;
        padding-bottom: 3rem;
    }


    /* TOP NAVIGATION */

    .brand-wrap {
        display: flex;
        align-items: center;
        gap: 11px;
        min-height: 48px;
    }

    .brand-mark {
        width: 42px;
        height: 42px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        color: white;
        font-size: 22px;
        font-weight: 800;
        background: linear-gradient(
            145deg,
            #1e64c8,
            #65b4ff
        );
        box-shadow: 0 8px 22px rgba(37,99,235,.24);
    }

    .brand-name {
        color: var(--blue-900);
        font-size: 17px;
        font-weight: 800;
        letter-spacing: -.3px;
    }

    .brand-caption {
        color: #8292a8;
        font-size: 10px;
        margin-top: 2px;
        letter-spacing: 1.1px;
        text-transform: uppercase;
    }

    .top-links {
        min-height: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 28px;
        color: #71839c;
        font-size: 12px;
        font-weight: 600;
    }

    .top-links span:first-child {
        color: #1d5fc2;
    }


    /* STATUS */

    .status-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 9px 13px;
        border-radius: 30px;
        background: rgba(255,255,255,.72);
        border: 1px solid rgba(255,255,255,.95);
        box-shadow: 0 5px 18px rgba(35,83,145,.07);
        color: #54708f;
        font-size: 11px;
        font-weight: 700;
        white-space: nowrap;
    }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 0 4px rgba(34,197,94,.13);
    }

    .status-dot.offline {
        background: #ef4444;
        box-shadow: 0 0 0 4px rgba(239,68,68,.12);
    }


    /* LANGUAGE */

    div[data-testid="stRadio"] > label {
        display: none;
    }

    div[data-testid="stRadio"] > div {
        gap: 5px;
        justify-content: flex-end;
    }

    div[data-testid="stRadio"] label {
        background: rgba(255,255,255,.75);
        border: 1px solid rgba(190,215,246,.75);
        border-radius: 12px;
        padding: 5px 10px;
    }


    /* HERO SECTION */

    .hero-shell {
        position: relative;
        overflow: hidden;
        isolation: isolate;
        min-height: 300px;
        margin-top: 18px;
        padding: 54px 28px 78px;
        border-radius: 30px;
        color: white;
        text-align: center;

        background: linear-gradient(
            118deg,
            #104da9 0%,
            #176bd0 48%,
            #4b9de9 100%
        );

        box-shadow: 0 22px 55px rgba(28,91,176,.22);
    }

    .hero-shell::before {
        content: "";
        position: absolute;
        z-index: -1;
        inset: -35%;

        background: repeating-radial-gradient(
            ellipse at 18% 48%,
            transparent 0 27px,
            rgba(255,255,255,.075) 28px 30px,
            transparent 31px 53px
        );

        transform: rotate(-12deg);
        animation: wave-drift 34s linear infinite;
    }

    .hero-shell::after {
        content: "";
        position: absolute;
        z-index: -1;
        width: 360px;
        height: 360px;
        right: -90px;
        top: -150px;
        border-radius: 50%;
        background: rgba(180,220,255,.20);
        filter: blur(5px);
        animation: float-orb 8s ease-in-out infinite;
    }

    .hero-orb {
        position: absolute;
        z-index: -1;
        width: 210px;
        height: 210px;
        left: -65px;
        bottom: -125px;
        border-radius: 50%;
        background: rgba(255,255,255,.13);
        filter: blur(2px);
        animation: float-orb 10s ease-in-out infinite reverse;
    }

    .hero-kicker {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 15px;
        margin-bottom: 20px;
        border-radius: 30px;
        border: 1px solid rgba(255,255,255,.28);
        background: rgba(255,255,255,.13);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        color: rgba(255,255,255,.94);
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.5px;
    }

    .hero-title {
        color: #fff !important;
        font-size: clamp(30px, 4vw, 47px) !important;
        line-height: 1.16 !important;
        font-weight: 800 !important;
        letter-spacing: -1.5px;
        margin: 0 0 13px 0 !important;
    }

    .hero-subtitle {
        max-width: 650px;
        margin: 0 auto;
        color: rgba(240,247,255,.88);
        font-size: 15px;
        line-height: 1.8;
    }


    /* CHAT INPUT */

    div[data-testid="stChatInput"] {
        border: 1px solid rgba(255,255,255,.98) !important;
        border-radius: 20px !important;
        background: rgba(255,255,255,.88) !important;
        backdrop-filter: blur(22px);
        -webkit-backdrop-filter: blur(22px);
        box-shadow: 0 15px 38px rgba(26,77,145,.13);
        padding: 5px 8px;
    }

    div[data-testid="stChatInput"] textarea {
        color: #17365f !important;
        background: transparent !important;
    }

    .empty-chat {
        padding: 24px 22px;
        margin: 10px 0 16px;
        border: 1px solid rgba(255,255,255,.95);
        border-radius: 19px;
        color: #6c7f99;
        background: rgba(255,255,255,.66);
        box-shadow: 0 8px 24px rgba(36,83,145,.06);
        line-height: 1.8;
    }


    /* SECTION HEADINGS */

    .section-heading {
        color: #173b70;
        font-size: 21px;
        font-weight: 800;
        letter-spacing: -.4px;
        margin: 28px 0 5px;
    }

    .section-caption {
        color: #8191a8;
        font-size: 12px;
        margin-bottom: 17px;
    }


    /* BUTTONS */

    div[data-testid="stButton"] button {
        border: 1px solid rgba(180,207,240,.85);
        border-radius: 13px;
        color: #2865b4;
        background: rgba(255,255,255,.72);
        font-weight: 600;
        min-height: 40px;
        transition: all .22s ease;
    }

    div[data-testid="stButton"] button:hover {
        border-color: #70a9ed;
        color: #174b9b;
        background: rgba(224,239,255,.95);
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(37,99,235,.09);
    }


    /* GLASS CARDS */

    .feature-card {
        position: relative;
        min-height: 184px;
        margin: 8px 0 8px;
        padding: 23px 22px 20px;
        overflow: hidden;
        border-radius: 22px;
        border: 1px solid rgba(255,255,255,.95);

        background: linear-gradient(
            145deg,
            rgba(255,255,255,.88),
            rgba(239,247,255,.66)
        );

        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);

        box-shadow:
            0 10px 28px rgba(36,83,145,.075),
            inset 0 1px 0 rgba(255,255,255,.95);

        transition:
            transform .28s ease,
            box-shadow .28s ease,
            border-color .28s ease;
    }

    .feature-card::after {
        content: "";
        position: absolute;
        width: 120px;
        height: 120px;
        right: -55px;
        top: -58px;
        border-radius: 50%;
        background: rgba(113,177,246,.11);
        transition: transform .35s ease;
    }

    .feature-card:hover {
        transform: translateY(-6px);
        border-color: rgba(115,174,239,.7);
        box-shadow: 0 18px 38px rgba(36,83,145,.13);
    }

    .feature-card:hover::after {
        transform: scale(1.45);
    }

    .feature-icon {
        width: 53px;
        height: 53px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 17px;
        margin-bottom: 17px;
        color: #1d5fc2;
        font-size: 25px;

        background: linear-gradient(
            145deg,
            #e8f3ff,
            #d4e8ff
        );

        box-shadow:
            inset 0 1px 0 white,
            0 6px 15px rgba(42,105,185,.08);
    }

    .feature-title {
        color: #173b70;
        font-size: 16px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .feature-description {
        color: #7b8da5;
        font-size: 12px;
        line-height: 1.65;
    }


    /* CHAT MESSAGES */

    [data-testid="stChatMessage"] {
        border: 1px solid rgba(255,255,255,.95);
        border-radius: 19px;
        background: rgba(255,255,255,.76);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        box-shadow: 0 8px 24px rgba(36,83,145,.07);
        padding: 14px 17px;
        margin-bottom: 12px;
    }

    [data-testid="stChatMessage"] p {
        color: #294563;
        line-height: 1.75;
    }

    .meta-chip {
        display: inline-block;
        padding: 6px 10px;
        margin: 5px 5px 0 0;
        border-radius: 20px;
        background: #edf5ff;
        border: 1px solid #d9eaff;
        color: #4775ad;
        font-size: 10px;
        font-weight: 700;
    }


    /* FOOTER */

    .footer {
        margin-top: 44px;
        padding: 23px 10px;
        text-align: center;
        color: #9aa9bb;
        font-size: 11px;
        border-top: 1px solid rgba(190,211,237,.45);
    }


    /* ANIMATIONS */

    @keyframes wave-drift {
        from {
            transform: rotate(-12deg) translateX(0);
        }

        to {
            transform: rotate(-12deg) translateX(70px);
        }
    }

    @keyframes float-orb {
        0%, 100% {
            transform: translateY(0) translateX(0);
        }

        50% {
            transform: translateY(18px) translateX(-12px);
        }
    }


    /* RESPONSIVE */

    @media (max-width: 700px) {

        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .hero-shell {
            min-height: 260px;
            padding: 42px 18px 65px;
            border-radius: 23px;
        }

        .hero-subtitle {
            font-size: 13px;
        }

        .top-links {
            display: none;
        }

        .feature-card {
            min-height: 165px;
            padding: 18px;
        }

    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 5. LANGUAGE
# =========================================================

top_left, top_middle, top_right = st.columns(
    [1.5, 2.4, 1.2]
)

with top_left:

    html_block(
        """
        <div class="brand-wrap">

            <div class="brand-mark">✦</div>

            <div>
                <div class="brand-name">
                    Customer Support
                </div>

                <div class="brand-caption">
                    AI CUSTOMER CARE
                </div>
            </div>

        </div>
        """
    )


with top_middle:

    html_block(
        """
        <div class="top-links">
            <span>HELP CENTER</span>
            <span>HOW IT WORKS</span>
            <span>CONTACT</span>
        </div>
        """
    )


with top_right:

    language = st.radio(
        "Language",
        ["EN", "عربي"],
        horizontal=True,
        label_visibility="collapsed",
    )


is_ar = language == "عربي"

direction = "rtl" if is_ar else "ltr"


if is_ar:

    st.markdown(
        """
        <style>

        .main .block-container {
            direction: rtl;
        }

        .section-heading,
        .section-caption {
            text-align: right;
        }

        .feature-card {
            text-align: right;
        }

        .feature-icon {
            margin-right: 0;
            margin-left: auto;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 6. BACKEND STATUS
# =========================================================

@st.cache_data(ttl=8)
def check_backend():

    try:

        response = requests.get(
            HEALTH_URL,
            timeout=3
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException:

        return None


health = check_backend()

backend_online = bool(
    health and health.get("status") == "healthy"
)


with st.container():

    if is_ar:

        status_text = (
            "المساعد متصل"
            if backend_online
            else "جاري إعادة الاتصال"
        )

    else:

        status_text = (
            "ASSISTANT ONLINE"
            if backend_online
            else "RECONNECTING..."
        )

    status_class = "" if backend_online else "offline"

    html_block(
        f"""
        <div style="
            display:flex;
            justify-content:flex-end;
            margin-top:5px;
        ">

            <div class="status-pill">

                <span class="status-dot {status_class}"></span>

                {status_text}

            </div>

        </div>
        """
    )


# =========================================================
# 7. HERO SECTION
# =========================================================

if is_ar:

    hero_kicker = "مركز خدمة العملاء الذكي"

    hero_title = "كيف يمكننا مساعدتك اليوم؟"

    hero_subtitle = (
        "اسأل عن طلبك أو المدفوعات أو الإلغاء والاسترداد. "
        "مساعدك الذكي جاهز لمساعدتك بالعربية أو الإنجليزية."
    )

else:

    hero_kicker = "AI POWERED CUSTOMER CARE"

    hero_title = "How can we help you today?"

    hero_subtitle = (
        "Find answers, track orders, manage payments, "
        "and get the support you need — all in one place."
    )


html_block(
    f"""
    <section class="hero-shell" dir="{direction}">

        <div class="hero-orb"></div>

        <div class="hero-kicker">
            ✧ &nbsp; {hero_kicker}
        </div>

        <h1 class="hero-title">
            {hero_title}
        </h1>

        <p class="hero-subtitle">
            {hero_subtitle}
        </p>

    </section>
    """
)


# =========================================================
# 8. QUESTION ROUTING
# =========================================================

question_to_send = None


# =========================================================
# 9. POPULAR QUESTIONS
# =========================================================

if is_ar:

    popular_title = "أسئلة شائعة"

    popular_questions = [

        ("📦 تتبع الطلب", "إزاي أتابع طلبي؟"),

        ("💳 طرق الدفع", "إيه طرق الدفع المتاحة؟"),

        ("↩️ استرداد الأموال", "إزاي أطلب استرداد فلوسي؟"),

        ("✕ إلغاء الطلب", "عايز ألغي طلبي"),

    ]

else:

    popular_title = "POPULAR SEARCHES"

    popular_questions = [

        ("📦 Track an order", "How can I track my order?"),

        ("💳 Payment methods", "What payment methods do you accept?"),

        ("↩️ Get a refund", "How can I get a refund?"),

        ("✕ Cancel an order", "I want to cancel my order"),

    ]


html_block(
    f"""
    <div class="section-caption"
         style="text-align:center; margin-top:18px;">

        {popular_title}

    </div>
    """
)


popular_cols = st.columns(4)


for index, (label, prompt) in enumerate(popular_questions):

    with popular_cols[index]:

        if st.button(
            label,
            key=f"popular_{index}",
            use_container_width=True
        ):

            question_to_send = prompt


# =========================================================
# 10. HELP CATEGORY CARDS
# =========================================================

if is_ar:

    category_heading = "استكشف مركز المساعدة"

    category_caption = (
        "اختر الموضوع الذي تحتاج المساعدة فيه أو اكتب سؤالك مباشرة."
    )

    card_button = "اسأل عن الموضوع  →"

    cards = [

        (
            "📦",
            "تتبع الطلبات",
            "تابع حالة طلبك واعرف آخر التحديثات.",
            "إزاي أتابع طلبي؟"
        ),

        (
            "✕",
            "إلغاء الطلب",
            "تحتاج إلى إلغاء طلب قمت بإنشائه؟",
            "عايز ألغي طلبي"
        ),

        (
            "↩️",
            "الاسترداد والاسترجاع",
            "اعرف معلومات طلب استرداد الأموال.",
            "إزاي أطلب استرداد فلوسي؟"
        ),

        (
            "💳",
            "طرق الدفع",
            "تعرف على طرق الدفع المتاحة.",
            "إيه طرق الدفع المتاحة؟"
        ),

        (
            "👤",
            "إنشاء حساب",
            "ابدأ باستخدام حسابك بسهولة.",
            "إزاي أعمل حساب جديد؟"
        ),

        (
            "💬",
            "مساعدة أخرى",
            "اسأل المساعد الذكي عن أي استفسار آخر.",
            "I need help with something else."
        ),

    ]

else:

    category_heading = "Explore help topics"

    category_caption = (
        "Choose a category to get started, or ask your question directly."
    )

    card_button = "Ask about this  →"

    cards = [

        (
            "📦",
            "Track an order",
            "Check your order status and the latest updates.",
            "How can I track my order?"
        ),

        (
            "✕",
            "Cancel an order",
            "Need to cancel an order you have placed?",
            "I want to cancel my order."
        ),

        (
            "↩️",
            "Refunds & returns",
            "Find help with refund and return requests.",
            "How can I get a refund?"
        ),

        (
            "💳",
            "Payment methods",
            "Learn about the payment options available.",
            "What payment methods do you accept?"
        ),

        (
            "👤",
            "Create an account",
            "Get started and set up your customer account.",
            "How can I create an account?"
        ),

        (
            "💬",
            "Other questions",
            "Ask our AI assistant about anything else.",
            "I need help with something else."
        ),

    ]


html_block(
    f"""
    <div class="section-heading">
        {category_heading}
    </div>

    <div class="section-caption">
        {category_caption}
    </div>
    """
)


card_cols = st.columns(3)


for index, (icon, title, description, prompt) in enumerate(cards):

    with card_cols[index % 3]:

        html_block(
            f"""
            <div class="feature-card" dir="{direction}">

                <div class="feature-icon">
                    {icon}
                </div>

                <div class="feature-title">
                    {title}
                </div>

                <div class="feature-description">
                    {description}
                </div>

            </div>
            """
        )

        if st.button(
            card_button,
            key=f"card_{index}",
            use_container_width=True,
        ):

            question_to_send = prompt


# =========================================================
# 11. SEND QUESTION TO FASTAPI
# =========================================================

def send_question(question):

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    for attempt in range(2):

        try:

            with st.spinner(
                "جاري تجهيز الرد..."
                if is_ar
                else "Preparing your answer..."
            ):

                response = requests.post(
                    API_URL,
                    json={"question": question},
                    timeout=150,
                )

                response.raise_for_status()

                data = response.json()


            st.session_state.messages.append(
                {
                    "role": "assistant",

                    "content": data.get(
                        "answer",
                        "No answer returned."
                    ),

                    "intent": data.get("intent", ""),

                    "confidence": float(
                        data.get("confidence", 0)
                    ),
                }
            )

            return


        except requests.exceptions.RequestException:

            if attempt == 0:

                time.sleep(1)

                continue

            break


    friendly_message = (

        "حصلت مشكلة مؤقتة أثناء تجهيز الرد. "
        "من فضلك حاول إرسال سؤالك مرة أخرى بعد لحظات."

        if is_ar

        else

        "I couldn't prepare a reply right now. "
        "Please try sending your question again in a moment."

    )


    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": friendly_message,
        }
    )


if question_to_send:

    send_question(question_to_send)

    st.rerun()


# =========================================================
# 12. CONVERSATION + SINGLE CHAT INPUT
# =========================================================

conversation_title = (
    "المحادثة"
    if is_ar
    else "CUSTOMER SUPPORT CHAT"
)

chat_placeholder = (
    "اكتب رسالتك هنا..."
    if is_ar
    else "Type your message here..."
)


html_block(
    f"""
    <div class="section-heading">
        {conversation_title}
    </div>
    """
)


if not st.session_state.messages:

    empty_message = (

        "أهلاً بك! اكتب سؤالك هنا وسنساعدك."

        if is_ar

        else

        "Welcome! Type your question below and we'll be happy to help."

    )

    html_block(
        f"""
        <div class="empty-chat" dir="{direction}">
            {empty_message}
        </div>
        """
    )


else:

    for message in st.session_state.messages:

        if message["role"] == "user":

            with st.chat_message(
                "user",
                avatar="👤"
            ):

                st.markdown(message["content"])


        else:

            with st.chat_message(
                "assistant",
                avatar="🤖"
            ):

                st.markdown(message["content"])

                if message.get("intent"):

                    intent = message.get("intent", "")

                    confidence = message.get(
                        "confidence",
                        0
                    )

                    if is_ar:

                        st.caption(
                            f"تصنيف السؤال: {intent}  •  "
                            f"نسبة الثقة: {confidence:.2f}%"
                        )

                    else:

                        st.caption(
                            f"Intent: {intent}  •  "
                            f"Confidence: {confidence:.2f}%"
                        )


    if st.button(
        "🗑️ مسح المحادثة"
        if is_ar
        else "🗑️ Clear conversation",

        key="clear_conversation",
    ):

        st.session_state.messages = []

        st.rerun()


# ONE INPUT FOR THE WHOLE CHAT

chat_question = st.chat_input(chat_placeholder)


if chat_question and chat_question.strip():

    send_question(chat_question.strip())

    st.rerun()


# =========================================================
# 13. FOOTER
# =========================================================

footer_text = (

    "مساعد خدمة العملاء الذكي • مدعوم بالذكاء الاصطناعي"

    if is_ar

    else

    "AI Customer Support • Built with DistilBERT, RAG & Gemini"

)


html_block(
    f"""
    <div class="footer">

        <strong style="color:#6482a8;">
            Customer Support
        </strong>

        <br><br>

        {footer_text}

    </div>
    """
)