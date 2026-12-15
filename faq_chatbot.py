"""
FAQ Chatbot using NLP Preprocessing (NLTK) & Cosine Similarity (TF-IDF)
---------------------------------------------------------------------
Features:
1. Built-in FAQ knowledge base (questions & answers).
2. Text preprocessing with NLTK (lowercasing, punctuation removal,
   tokenization, stopword removal, and lemmatization).
3. Question matching using TF-IDF vectorization and cosine similarity.
4. Interactive CLI mode (default) and optional Tkinter Chat UI (--ui).

Requirements:
    pip install nltk scikit-learn

Usage:
    python faq_chatbot.py          # Run in terminal (CLI)
    python faq_chatbot.py --ui     # Launch simple Tkinter chat window
"""

import argparse
import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------------------------------------------
# 1. Collect FAQs (Topic: Online Store / E-Commerce Customer Support)
# ---------------------------------------------------------------------------
FAQS = [
    {
        "question": "How can I track my order?",
        "answer": (
            "You can track your order by logging into your account, going to "
            "'My Orders', and clicking the tracking link next to your shipment."
        ),
    },
    {
        "question": "What is your return and refund policy?",
        "answer": (
            "We offer a 30-day return policy for unused items in their original "
            "packaging. Refunds are processed to your original payment method "
            "within 5-7 business days after we receive the item."
        ),
    },
    {
        "question": "How long does shipping take?",
        "answer": (
            "Standard shipping takes 3-5 business days, while express shipping "
            "delivers within 1-2 business days."
        ),
    },
    {
        "question": "Do you offer international shipping?",
        "answer": (
            "Yes, we ship to over 50 countries worldwide. International "
            "shipping rates and delivery times are calculated at checkout."
        ),
    },
    {
        "question": "What payment methods do you accept?",
        "answer": (
            "We accept major credit and debit cards (Visa, Mastercard, Amex), "
            "UPI, net banking, PayPal, and digital wallets."
        ),
    },
    {
        "question": "Can I cancel or modify my order after placing it?",
        "answer": (
            "You can cancel or modify your order within 1 hour of placing it "
            "from the 'My Orders' page, provided it has not been shipped yet."
        ),
    },
    {
        "question": "What should I do if I receive a damaged or wrong item?",
        "answer": (
            "Please contact our support team within 48 hours of delivery with "
            "your order number and a photo of the item, and we will arrange a "
            "free replacement or full refund."
        ),
    },
    {
        "question": "How do I reset my account password?",
        "answer": (
            "Click 'Forgot Password' on the login page, enter your registered "
            "email address, and follow the reset link sent to your inbox."
        ),
    },
    {
        "question": "Are there any discounts or promo codes available?",
        "answer": (
            "New subscribers get 10% off their first order when signing up for "
            "our newsletter. Seasonal deals are also listed on our Offers page."
        ),
    },
    {
        "question": "How can I contact customer support?",
        "answer": (
            "You can reach our customer support team 24/7 via live chat on our "
            "website or by emailing support@example.com."
        ),
    },
]


# ---------------------------------------------------------------------------
# 2. NLP Setup & Text Preprocessing
# ---------------------------------------------------------------------------
def ensure_nltk_resources() -> None:
    """Download required NLTK corpora if not already present."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
    ]
    for path, name in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(name, quiet=True)


class FAQChatbot:
    """NLP-powered FAQ Chatbot using TF-IDF and Cosine Similarity."""

    def __init__(self, faqs: list[dict[str, str]], similarity_threshold: float = 0.2):
        ensure_nltk_resources()
        self.faqs = faqs
        self.threshold = similarity_threshold
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english"))

        self.questions = [item["question"] for item in self.faqs]
        self.answers = [item["answer"] for item in self.faqs]

        # Preprocess all FAQ questions and fit the TF-IDF vectorizer
        self.processed_questions = [self.preprocess(q) for q in self.questions]
        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = self.vectorizer.fit_transform(self.processed_questions)

    def preprocess(self, text: str) -> str:
        """Lowercase, clean punctuation, tokenize, remove stopwords, and lemmatize."""
        text = text.lower()
        text = re.sub(f"[{re.escape(string.punctuation)}]", " ", text)
        tokens = word_tokenize(text)
        cleaned_tokens = [
            self.lemmatizer.lemmatize(tok)
            for tok in tokens
            if tok.isalpha() and tok not in self.stop_words
        ]
        return " ".join(cleaned_tokens)

    def get_response(self, user_query: str) -> tuple[str, float]:
        """Match the user query to the closest FAQ using cosine similarity."""
        cleaned_query = self.preprocess(user_query)
        if not cleaned_query.strip():
            return (
                "Could you please rephrase your question? I didn't catch any "
                "keywords to match.",
                0.0,
            )

        query_vector = self.vectorizer.transform([cleaned_query])
        similarities = cosine_similarity(query_vector, self.faq_vectors).flatten()

        best_idx = int(similarities.argmax())
        best_score = float(similarities[best_idx])

        if best_score < self.threshold:
            return (
                "I'm sorry, I couldn't find an exact match for that question. "
                "Please try rephrasing or contact support@example.com.",
                best_score,
            )

        return self.answers[best_idx], best_score


# ---------------------------------------------------------------------------
# 3. Terminal (CLI) Interface
# ---------------------------------------------------------------------------
def run_cli(bot: FAQChatbot) -> None:
    print("=" * 55)
    print("  FAQ Chatbot (type 'quit' or 'exit' to stop)")
    print("=" * 55)
    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "bye"}:
            print("Bot: Goodbye! Have a great day.")
            break

        answer, score = bot.get_response(user_input)
        print(f"Bot: {answer}  (confidence: {score:.2f})")


# ---------------------------------------------------------------------------
# 4. Optional Simple Chat UI (Tkinter)
# ---------------------------------------------------------------------------
def run_ui(bot: FAQChatbot) -> None:
    import tkinter as tk
    from tkinter import scrolledtext

    root = tk.Tk()
    root.title("FAQ Chatbot")
    root.geometry("520x560")
    root.configure(bg="#F4F6F9")

    chat_log = scrolledtext.ScrolledText(
        root,
        wrap=tk.WORD,
        state=tk.DISABLED,
        font=("Segoe UI", 10),
        bg="#FFFFFF",
        fg="#1F2937",
        padx=10,
        pady=10,
    )
    chat_log.pack(padx=12, pady=(12, 8), fill=tk.BOTH, expand=True)
    chat_log.tag_config("user", foreground="#1D4ED8", font=("Segoe UI", 10, "bold"))
    chat_log.tag_config("bot", foreground="#047857", font=("Segoe UI", 10, "bold"))

    def append_message(sender: str, text: str, tag: str) -> None:
        chat_log.config(state=tk.NORMAL)
        chat_log.insert(tk.END, f"{sender}: ", tag)
        chat_log.insert(tk.END, f"{text}\n\n")
        chat_log.config(state=tk.DISABLED)
        chat_log.see(tk.END)

    input_frame = tk.Frame(root, bg="#F4F6F9")
    input_frame.pack(padx=12, pady=(0, 12), fill=tk.X)

    entry = tk.Entry(input_frame, font=("Segoe UI", 11))
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=6)

    def send_message(event=None) -> None:
        query = entry.get().strip()
        if not query:
            return
        entry.delete(0, tk.END)
        append_message("You", query, "user")
        answer, score = bot.get_response(query)
        append_message("Bot", f"{answer} (confidence: {score:.2f})", "bot")

    send_btn = tk.Button(
        input_frame,
        text="Send",
        command=send_message,
        bg="#2563EB",
        fg="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padx=16,
        pady=6,
        relief=tk.FLAT,
    )
    send_btn.pack(side=tk.RIGHT)

    entry.bind("<Return>", send_message)
    append_message("Bot", "Hi! Ask me anything about orders, shipping, or returns.", "bot")
    entry.focus()
    root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NLP FAQ Chatbot")
    parser.add_argument("--ui", action="store_true", help="Launch the Tkinter chat UI")
    args = parser.parse_args()

    chatbot = FAQChatbot(FAQS)
    if args.ui:
        run_ui(chatbot)
    else:
        run_cli(chatbot)