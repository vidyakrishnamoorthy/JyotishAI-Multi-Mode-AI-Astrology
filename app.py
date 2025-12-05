import base64
from pathlib import Path

import streamlit as st
from datetime import date, datetime, time

from ai_client import model_client


def load_background_data() -> str:
    """Return base64 string for the hero background image."""
    image_path = Path(__file__).parent / "bgpicforjyothishAI.png"
    if not image_path.exists():
        return ""
    return base64.b64encode(image_path.read_bytes()).decode("utf-8")

st.set_page_config(
    page_title="JyotishAI",
    page_icon="🔮",
    layout="centered",
)

BG_IMAGE_DATA = load_background_data()
DEFAULT_NAME = "First Name and Last Name"
DEFAULT_PLACE = "Kerala, India"
DEFAULT_DATE = date.today()
DEFAULT_TIME = datetime.now().time().replace(microsecond=0)

STYLE_TEMPLATE = """
<style>
.stApp {
    background-image: url("data:image/png;base64,BG_IMAGE_PLACEHOLDER");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: #f5f7ff;
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
    min-height: 100vh;
}
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background: linear-gradient(180deg, rgba(3, 7, 22, 0.65) 0%, rgba(8, 24, 54, 0.75) 45%, rgba(10, 34, 72, 0.85) 100%);
    z-index: -1;
    pointer-events: none;
}
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    background-image:
        radial-gradient(circle at 20% 20%, rgba(255, 255, 255, 0.18) 1px, transparent 1px),
        radial-gradient(circle at 80% 10%, rgba(255, 255, 255, 0.12) 1px, transparent 1px),
        radial-gradient(circle at 40% 70%, rgba(255, 255, 255, 0.1) 1px, transparent 1px),
        linear-gradient(120deg, rgba(255, 255, 255, 0.08) 1px, transparent 1px),
        linear-gradient(60deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
    background-size: 120px 120px, 180px 180px, 140px 140px, 280px 280px, 320px 320px;
    opacity: 0.35;
    z-index: -1;
    animation: twinkle 12s linear infinite;
    pointer-events: none;
}
@keyframes twinkle {
    0% { transform: translateY(0px); opacity: 0.25; }
    50% { transform: translateY(-8px); opacity: 0.4; }
    100% { transform: translateY(0px); opacity: 0.25; }
}
[data-testid="stHeader"], footer {visibility: hidden;}
.astro-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 1.5rem;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.35);
}
.bubble {
    border-radius: 18px;
    padding: 1rem 1.5rem;
    margin-top: 1rem;
    border: 1px solid rgba(9, 30, 63, 0.08);
}
.bubble.user {
    background: rgba(255, 255, 255, 0.25);
    color: #f6f7fb;
}
.bubble.assistant {
    background: #ffffff;
    color: #0b1f3a;
}
div.stButton > button {
    background: #ffffff;
    color: #0b1f3a;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.25);
    font-weight: 600;
    box-shadow: none;
    width: 100%;
}
.stForm button[kind="primary"] {
    background: #fdd835;
    color: #0b1f3a;
    border-radius: 999px;
    border: none;
    font-weight: 600;
}
</style>
"""

st.markdown(
    STYLE_TEMPLATE.replace("BG_IMAGE_PLACEHOLDER", BG_IMAGE_DATA),
    unsafe_allow_html=True,
)


if "history" not in st.session_state:
    st.session_state.history = []

if "screen" not in st.session_state:
    st.session_state.screen = "home"


def go_to(screen: str):
    st.session_state.screen = screen


def format_html(text: str) -> str:
    """Convert text to HTML-friendly content."""
    return text.replace("\n", "<br>")


def build_personal_prompt(name, birth_date, birth_time, birth_place, focus, question):
    date_str = birth_date.strftime("%d %B %Y") if birth_date else "Unknown date"
    time_str = birth_time.strftime("%H:%M") if birth_time else "Unknown time"
    location = birth_place or "Unknown location"
    persona = (
        "You are JyotishAI, a warm Indian astrologer blending Vedic traditions "
        "with accessible language. Stay focused strictly on astrology insights. "
        "Give grounded, specific guidance without promising certainty. "
        "Always close with a gentle reminder that astrology offers guidance, not guarantees."
    )
    prompt = f"""
{persona}

Person details:
- Name: {name or "Seeker"}
- Birth date: {date_str}
- Birth time: {time_str}
- Birth place: {location}
- Focus area: {focus}

Question from seeker:
{question.strip()}

Construct a response that feels like a short consultation, referencing planetary or house influences when relevant.
"""
    return prompt.strip()


def build_compatibility_prompt(person_a, person_b, intention, question):
    """Compose prompt for two-person compatibility readings."""
    def fmt_person(person):
        date_str = person["birth_date"].strftime("%d %B %Y") if person["birth_date"] else "Unknown date"
        time_str = person["birth_time"].strftime("%H:%M") if person["birth_time"] else "Unknown time"
        location = person["birth_place"] or "Unknown location"
        return f"""- Name: {person["name"] or "Seeker"}
- Birth date: {date_str}
- Birth time: {time_str}
- Birth place: {location}"""

    persona = (
        "You are JyotishAI, an Indian astrologer who reads synastry and relationships "
        "through Vedic lenses like planetary rulers, houses, nakshatras, and dashas. "
        "Stay positive but honest, and never promise certainty."
    )
    prompt = f"""
{persona}

Person A:
{fmt_person(person_a)}

Person B:
{fmt_person(person_b)}

Relationship intention: {intention}

Question or context:
{question.strip()}

Offer a concise yet soulful compatibility reading. Highlight key planetary harmonies or tensions, offer grounded guidance, and end with a reminder that astrology offers guidance, not guarantees.
"""
    return prompt.strip()


def build_numerology_prompt(name, birth_date, birth_time, birth_place, theme, question):
    date_str = birth_date.strftime("%d %B %Y") if birth_date else "Unknown date"
    time_str = birth_time.strftime("%H:%M") if birth_time else "Unknown time"
    location = birth_place or "Unknown location"
    persona = (
        "You are JyotishAI, weaving Vedic numerology with modern warmth. "
        "Ground insights in life-path, destiny, expression, and personal year numbers. "
        "Keep things uplifting yet realistic and never promise certainty."
    )
    prompt = f"""
{persona}

Seeker details:
- Name: {name or "Seeker"}
- Birth date: {date_str}
- Birth time: {time_str}
- Birth place: {location}
- Numerology focus: {theme}

Question or intention:
{question.strip()}

Share a concise numerology reading that decodes the key numbers involved, how they shape personality or cycles, and offer one practical suggestion. Close reminding them that numerology is guidance, not fate.
"""
    return prompt.strip()


def log_history(entry_type, user_text, assistant_text):
    st.session_state.history.append(
        {"type": entry_type, "user": user_text, "assistant": assistant_text}
    )


def render_home():
    st.title("JyotishAI")
    st.caption("A playful guide blending Vedic inspiration, numerology, and OpenAI magic.")
    st.markdown(
        """
        **What JyotishAI can do**

        - Offer quick personal astrology check-ins based on birth details
        - Explore compatibility between two people using synastry vibes
        - Decode numerology themes like life-path or personal year cycles

        > Built purely for fun. Astrology and numerology are interpretive arts—no guaranteed outcomes here.
        """
    )
    st.markdown(
        'Powered by `gpt-4o-mini` via OpenAI. Your details stay in this session and are only used to craft the reading.',
    )

    st.markdown("### Choose a cosmic path")
    cols = st.columns(3, gap="large")
    options = [
        ("Personal Guidance", "personal"),
        ("Compatibility Reading", "compatibility"),
        ("Numerology Insights", "numerology"),
    ]
    for col, (label, screen_name) in zip(cols, options):
        with col:
            if st.button(label, key=f"nav_{screen_name}"):
                go_to(screen_name)
                st.rerun()


def render_personal_reading():
    st.button("← Back to home", key="back_personal", on_click=go_to, kwargs={"screen": "home"})
    st.title("Personal Guidance")
    st.caption("Single-person astrology reflections grounded in your birth chart.")
    with st.container():
        st.markdown('<div class="astro-card">', unsafe_allow_html=True)
        with st.form("personal_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Your Name", placeholder=DEFAULT_NAME)
                birth_date = st.date_input("Birth Date", value=DEFAULT_DATE)
            with col2:
                birth_time = st.time_input("Birth Time", value=DEFAULT_TIME)
                birth_place = st.text_input("Birth Place", placeholder=DEFAULT_PLACE)

            focus = st.selectbox(
                "What area would you like to focus on?",
                [
                    "Life purpose",
                    "Relationships & compatibility",
                    "Career & finance",
                    "Spiritual growth",
                    "Health & wellbeing",
                    "General guidance",
                ],
            )
            question = st.text_area(
                "Share your question or context",
                placeholder="Tell me how the coming months look for my career switches.",
            )

            submitted = st.form_submit_button("Read my stars ✨")

        if submitted:
            if not question.strip():
                st.error("Please share a question so JyotishAI knows where to focus.")
            else:
                prompt = build_personal_prompt(
                    name=name,
                    birth_date=birth_date,
                    birth_time=birth_time,
                    birth_place=birth_place,
                    focus=focus,
                    question=question,
                )
                with st.spinner("Consulting ancient charts..."):
                    try:
                        reply = model_client(prompt)
                        log_history(
                            "Personal",
                            f"{question.strip()} (Focus: {focus})",
                            reply,
                        )
                    except Exception:
                        st.error("Something cosmic went wrong. Please try again.")
                        st.stop()
        st.markdown("</div>", unsafe_allow_html=True)


def render_compatibility_reading():
    st.button("← Back to home", key="back_compat", on_click=go_to, kwargs={"screen": "home"})
    st.title("Compatibility Reading")
    st.caption("See how two charts mingle through a Jyotish lens.")
    with st.container():
        st.markdown('<div class="astro-card">', unsafe_allow_html=True)
        with st.form("compat_form"):
            st.markdown("**Person A**")
            col1a, col2a = st.columns(2)
            with col1a:
                name_a = st.text_input("Name A", value=DEFAULT_NAME)
                birth_date_a = st.date_input("Birth Date A", value=DEFAULT_DATE)
            with col2a:
                birth_time_a = st.time_input("Birth Time A", value=DEFAULT_TIME)
                birth_place_a = st.text_input("Birth Place A", value=DEFAULT_PLACE)

            st.markdown("**Person B**")
            col1b, col2b = st.columns(2)
            with col1b:
                name_b = st.text_input("Name B", value=DEFAULT_NAME)
                birth_date_b = st.date_input("Birth Date B", value=DEFAULT_DATE)
            with col2b:
                birth_time_b = st.time_input("Birth Time B", value=DEFAULT_TIME)
                birth_place_b = st.text_input("Birth Place B", value=DEFAULT_PLACE)

            intention = st.selectbox(
                "What do you want to explore?",
                [
                    "Romantic partnership potential",
                    "Marriage compatibility",
                    "Business partnership",
                    "Friendship dynamics",
                    "Family harmony",
                ],
            )
            question = st.text_area(
                "Share your question or context for the pair",
                placeholder="How do our energies align for marriage over the next few years?",
            )

            submitted = st.form_submit_button("Read our stars 💞")

        if submitted:
            if not question.strip():
                st.error("Share a question so JyotishAI can tune the synastry reading.")
            else:
                person_a = {
                    "name": name_a,
                    "birth_date": birth_date_a,
                    "birth_time": birth_time_a,
                    "birth_place": birth_place_a,
                }
                person_b = {
                    "name": name_b,
                    "birth_date": birth_date_b,
                    "birth_time": birth_time_b,
                    "birth_place": birth_place_b,
                }
                prompt = build_compatibility_prompt(person_a, person_b, intention, question)
                with st.spinner("Mapping shared constellations..."):
                    try:
                        reply = model_client(prompt)
                        log_history(
                            "Compatibility",
                            f"{person_a['name'] or 'Person A'} + {person_b['name'] or 'Person B'} — {question.strip()}",
                            reply,
                        )
                    except Exception:
                        st.error("The synastry scrolls slipped away. Please try again.")
                        st.stop()
        st.markdown("</div>", unsafe_allow_html=True)


def render_numerology_reading():
    st.button("← Back to home", key="back_num", on_click=go_to, kwargs={"screen": "home"})
    st.title("Numerology Insights")
    st.caption("Decode life-path patterns using classic number lore.")
    with st.container():
        st.markdown('<div class="astro-card">', unsafe_allow_html=True)
        with st.form("numerology_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Your Name", value=DEFAULT_NAME)
                birth_date = st.date_input("Birth Date", value=DEFAULT_DATE)
            with col2:
                birth_time = st.time_input("Birth Time", value=DEFAULT_TIME)
                birth_place = st.text_input("Birth Place", value=DEFAULT_PLACE)

            theme = st.selectbox(
                "What would you like to decode?",
                [
                    "Life path & destiny numbers",
                    "Personal year cycle",
                    "Career & abundance vibrations",
                    "Relationship numerology",
                    "Spiritual growth numbers",
                ],
            )
            question = st.text_area(
                "Share your numerology question",
                placeholder="What do my numbers say about starting a creative business this year?",
            )

            submitted = st.form_submit_button("Decode my numbers 🔢")

        if submitted:
            if not question.strip():
                st.error("Share a question so JyotishAI can highlight the right numbers.")
            else:
                prompt = build_numerology_prompt(
                    name=name,
                    birth_date=birth_date,
                    birth_time=birth_time,
                    birth_place=birth_place,
                    theme=theme,
                    question=question,
                )
                with st.spinner("Calculating life-path grids..."):
                    try:
                        reply = model_client(prompt)
                        log_history(
                            "Numerology",
                            f"{question.strip()} (Focus: {theme})",
                            reply,
                        )
                    except Exception:
                        st.error("Numbers got scrambled. Please try again.")
                        st.stop()
        st.markdown("</div>", unsafe_allow_html=True)


def render_history_panel():
    if st.session_state.history:
        st.subheader("Your celestial thread")
        for exchange in reversed(st.session_state.history):
            st.markdown(
                f'<div class="bubble user"><strong>{exchange["type"]} — You:</strong><br>{format_html(exchange["user"])}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="bubble assistant"><strong>JyotishAI:</strong><br>{format_html(exchange["assistant"])}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("No readings yet. Head back home to start a session.")


screen = st.session_state.screen

if screen == "home":
    render_home()
else:
    if screen == "personal":
        render_personal_reading()
    elif screen == "compatibility":
        render_compatibility_reading()
    elif screen == "numerology":
        render_numerology_reading()
    render_history_panel()
