# Kiwi AI (NLP + Cosine Similarity)

Kiwi is a Gemini-powered AI chat assistant with a dark, responsive interface. It keeps recent conversation context and can answer general questions, while the original NLP FAQ engine remains available through the terminal and Tkinter interfaces.

## Project Structure
- `app.py` — Kiwi's responsive Streamlit chat interface
- `faq_chatbot.py` — NLP preprocessing, TF-IDF + cosine similarity engine, CLI, and Tkinter UI
- `requirements.txt` — Python dependencies

## Setup

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your Gemini API key:
   ```bash
   $env:GEMINI_API_KEY = "your-api-key"
   ```

3. Launch the **Streamlit Web UI** (recommended):
   ```bash
   streamlit run app.py
   ```

4. Or run in terminal / Tkinter mode:
   ```bash
   python faq_chatbot.py          # Terminal (CLI)
   python faq_chatbot.py --ui     # Tkinter desktop window
   ```
