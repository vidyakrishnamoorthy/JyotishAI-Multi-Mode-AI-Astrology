# JyotishAI
Interactive Streamlit app that blends Vedic-inspired astrology, compatibility readings, and numerology insights with OpenAI’s `gpt-4o-mini`. Everything runs locally in your browser while API calls happen through the OpenAI Python SDK.

## Features
- Personal birth-chart reflections, compatibility readings, and numerology guidance
- Warm UI with persistent in-session chat history
- Prompt builders that structure details for OpenAI’s `responses` API

## Prerequisites
- Python 3.10+ (matching the version you used to create `venv`)
- An OpenAI API key with access to `gpt-4o-mini`

## Setup & Run
1. **Clone or open the repo**
   ```bash
   git clone <repo-url>
   cd JyotishAI-Multi-Mode-AI-Astrology
   ```
2. **Create & activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure environment variables**  
   Create a `.env` file (or edit the existing one) and add:
   ```
   OPENAI_API_KEY=sk-...
   ```
   `ai_client.py` loads this via `python-dotenv`, so no other code changes are needed.
5. **Launch the Streamlit app**
   ```bash
   streamlit run app.py
   ```
   Streamlit prints a local URL (usually `http://localhost:8501`) — open it in your browser to interact with the app.

## Logic Flow
1. User enters details in Streamlit forms (personal, compatibility, or numerology).
2. `app.py` builds a structured prompt string based on those fields.
3. `model_client` in `ai_client.py` sends the prompt to OpenAI’s `responses.create`.
4. The assistant’s reply and the original question are appended to `st.session_state.history`.
5. History renders below the active tool so you can revisit prior readings in the same session.

## Handy Commands
- `streamlit run app.py` — start the local dev server.
- `pip install -r requirements.txt` — install/update Python dependencies.
- `deactivate` — exit the virtual environment when you’re done.

Feel free to customize the prompts, default form values, or UI styling in `app.py` to suit your use case. Happy star-gazing! ✨
