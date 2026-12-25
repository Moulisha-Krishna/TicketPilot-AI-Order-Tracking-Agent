
import os
import json
import hashlib
import math
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)

# Project paths
POLICY_FOLDER = Path("policies")
CACHE_FILE = Path("embeddings_cache.json")

EMBEDDING_MODEL = "gemini-embedding-001"


# Split text into smaller chunks
def chunk_text(text, chunk_size=250):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


# Create embedding using Gemini
def create_embedding(text, task_type):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return response.embeddings[0].values


# Load or create embedding cache
def build_policy_index():
    if not POLICY_FOLDER.exists():
        raise FileNotFoundError("Policies folder not found!")

    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            cache = json.load(file)
    else:
        cache = {}

    for policy_file in POLICY_FOLDER.glob("*.txt"):
        with open(policy_file, "r", encoding="utf-8") as file:
            text = file.read()

        chunks = chunk_text(text)

        for chunk in chunks:
            chunk_hash = hashlib.sha256(
                chunk.encode("utf-8")
            ).hexdigest()

            if chunk_hash not in cache:
                print("Creating embedding:", policy_file.name)

                embedding = create_embedding(
                    chunk,
                    "RETRIEVAL_DOCUMENT"
                )

                cache[chunk_hash] = {
                    "text": chunk,
                    "source": policy_file.name,
                    "embedding": embedding
                }
            else:
                print("Using cached embedding:", policy_file.name)

    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file, indent=2)

    print("\nPolicy index ready!")
    return cache


# Calculate cosine similarity
def cosine_similarity(vector_a, vector_b):
    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


# Search relevant policy documents
def search_policy_docs(query: str, top_k=3):
    cache = build_policy_index()

    query_embedding = create_embedding(
        query,
        "RETRIEVAL_QUERY"
    )

    results = []

    for item in cache.values():
        score = cosine_similarity(
            query_embedding,
            item["embedding"]
        )

        results.append({
            "text": item["text"],
            "source": item["source"],
            "score": score
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


# Test the policy search
if __name__ == "__main__":
    print("========== POLICY RAG STARTED ==========")

    question = "Can I get a refund within 7 days?"

    results = search_policy_docs(question, top_k=3)

    print("\nCustomer question:", question)

    for result in results:
        print("\nPolicy source:", result["source"])
        print("Similarity:", round(result["score"], 4))
        print("Policy content:", result["text"])

    print("\n========== POLICY RAG COMPLETED ==========")
