import os
import json
import torch
import pandas as pd

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from google import genai

from sklearn.metrics.pairwise import cosine_similarity
import joblib


# =====================================
# 1. LOAD ENVIRONMENT
# =====================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_ID = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

if not API_KEY:
    raise ValueError("Gemini API Key not found!")


# =====================================
# 2. INITIALIZE GEMINI
# =====================================

client = genai.Client(api_key=API_KEY)


# =====================================
# 3. LOAD DISTILBERT
# =====================================

DEVICE = torch.device("cpu")

MODEL_PATH = "distilbert_model"

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    local_files_only=True
)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_PATH,
    local_files_only=True
)

model.to(DEVICE)
model.eval()


# =====================================
# 4. LOAD RAG FILES
# =====================================

knowledge_base = pd.read_csv("knowledge_base.csv")

vectorizer = joblib.load("rag_vectorizer.pkl")

kb_matrix = joblib.load("rag_matrix.pkl")

with open("labels.json", "r", encoding="utf-8") as f:
    labels = json.load(f)

id2label = {
    int(k): v
    for k, v in labels["id2label"].items()
}


# =====================================
# 5. CREATE FASTAPI APP
# =====================================

app = FastAPI(
    title="Customer Support Chatbot",
    description="Bilingual AI Customer Support System",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


# =====================================
# 6. LANGUAGE DETECTION
# =====================================

def is_arabic(text):

    return any(
        '\u0600' <= char <= '\u06FF'
        for char in text
    )


# =====================================
# 7. TRANSLATION
# =====================================

def translate_to_english(question):

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=f"""
        Translate this customer question
        into English.

        Return only the translation.

        Question: {question}
        """
    )

    if not response.text:
        raise ValueError("Translation returned empty response.")

    return response.text.strip()


# =====================================
# 8. INTENT PREDICTION
# =====================================

def predict_intent(question):

    inputs = tokenizer(
        question,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.inference_mode():

        outputs = model(**inputs)

        probabilities = torch.softmax(
            outputs.logits,
            dim=1
        )

        confidence, prediction = probabilities.max(dim=1)

    intent = id2label[prediction.item()]

    return intent, confidence.item()


# =====================================
# 9. RAG RETRIEVAL
# =====================================

def retrieve_documents(question, intent, top_k=3):

    query_vector = vectorizer.transform([question])

    matching_indices = knowledge_base.index[
        knowledge_base["intent"] == intent
    ].to_numpy()

    if len(matching_indices) == 0:
        return pd.DataFrame()

    matching_matrix = kb_matrix[matching_indices]

    similarities = cosine_similarity(
        query_vector,
        matching_matrix
    ).flatten()

    top_positions = similarities.argsort()[::-1][:top_k]

    selected_indices = matching_indices[top_positions]

    results = knowledge_base.iloc[selected_indices].copy()

    results["similarity"] = similarities[top_positions]

    return results


# =====================================
# 10. GEMINI ANSWER GENERATION
# =====================================

def generate_answer(question, search_question, intent, results, arabic):

    context = ""

    for i, row in enumerate(
        results.to_dict("records"), 1
    ):

        context += f"""
        Example {i}

        Question: {row['instruction']}

        Answer: {row['response']}

        Similarity: {row['similarity']:.3f}
        """

    language = "Arabic" if arabic else "English"

    prompt = f"""
    You are a professional customer support chatbot.

    Customer Question:
    {question}

    English Search Question:
    {search_question}

    Predicted Intent:
    {intent}

    Retrieved Knowledge:
    {context}

    Instructions:

    1. Answer in {language}.
    2. Use only information supported by Retrieved Knowledge.
    3. Never invent payment methods.
    4. Never invent order status.
    5. Never invent refund policies.
    6. Never invent phone numbers or website links.
    7. If information is unavailable, say that clearly.
    8. Keep the answer short and professional.

    Final Answer:
    """

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty answer.")

    return response.text.strip()


# =====================================
# 11. CHAT ENDPOINT
# =====================================

@app.get("/")
def home():

    return {
        "message": "Customer Support Chatbot API is running!"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model": "DistilBERT",
        "rag": "loaded",
        "gemini": "initialized"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        arabic = is_arabic(question)

        # Translate Arabic Questions
        if arabic:
            search_question = translate_to_english(
                question
            )
        else:
            search_question = question

        # Intent Prediction
        intent, confidence = predict_intent(
            search_question
        )

        # RAG Retrieval
        results = retrieve_documents(
            search_question,
            intent,
            top_k=3
        )

        if results.empty:
            answer = (
                "عذراً، لا توجد معلومات كافية."
                if arabic else
                "Sorry, no relevant information was found."
            )

        else:

            # Payment evidence check
            payment_methods = [
                "paypal",
                "visa",
                "mastercard",
                "master card",
                "american express",
                "amex",
                "apple pay",
                "google pay"
            ]

            query_lower = search_question.lower()

            context_answers = " ".join(
                results["response"].astype(str)
            ).lower()

            requested_methods = [
                method for method in payment_methods
                if method in query_lower
            ]

            unsupported = [
                method for method in requested_methods
                if method not in context_answers
            ]

            if intent == "check_payment_methods" and unsupported:

                if arabic:
                    answer = (
                        "عذراً، لا تتوفر لدينا معلومات مؤكدة "
                        f"تثبت دعم {', '.join(unsupported)} حالياً."
                    )
                else:
                    answer = (
                        "Sorry, our available knowledge base "
                        f"does not confirm whether "
                        f"{', '.join(unsupported)} is supported."
                    )

            else:

                answer = generate_answer(
                    question,
                    search_question,
                    intent,
                    results,
                    arabic
                )

        return {
            "question": question,
            "intent": intent,
            "confidence": round(confidence * 100, 2),
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=503,
            detail=f"Chatbot processing failed: {type(e).__name__}"
        )


print("Customer Support Backend Loaded Successfully!")