from flask import Flask, render_template, request
import json
import re

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Load our FAQ database
with open("data/faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

# Initialize NLP tools
stemmer = PorterStemmer()


# Clean and process user questions
def preprocess(text):
    text = text.lower()

    words = re.findall(r"\b[a-z]+\b", text)

    stemmed_words = [stemmer.stem(word) for word in words]

    return " ".join(stemmed_words)


# Extract questions from our FAQ database
questions = [faq["question"] for faq in faqs]

# Process the stored questions
processed_questions = [preprocess(q) for q in questions]

# Convert questions into numerical representations
vectorizer = TfidfVectorizer()

question_vectors = vectorizer.fit_transform(processed_questions)


# Find the best matching answer
def get_answer(user_question):

    processed_input = preprocess(user_question)

    if not processed_input.strip():
        return "Please enter a question.", 0

    input_vector = vectorizer.transform([processed_input])

    similarities = cosine_similarity(
        input_vector,
        question_vectors
    )

    best_match_index = similarities.argmax()

    confidence = float(similarities[0][best_match_index])

    if confidence < 0.20:
        return "Sorry, I don't know the answer to that question yet.", confidence

    answer = faqs[best_match_index]["answer"]

    return answer, confidence


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Chatbot endpoint
@app.route("/chat", methods=["POST"])
def chat():

    user_question = request.form.get("question", "").strip()

    answer, confidence = get_answer(user_question)

    return render_template(
        "index.html",
        user_question=user_question,
        answer=answer
    )


if __name__ == "__main__":
    app.run(debug=True)