
import json
import math
from pathlib import Path
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:1235/v1",
    api_key="lm-studio"
)

EMBEDDING_MODEL = "text-embedding-nomic-embed-text-v1.5"

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"

DOMAIN_FILES = {
    "robotics": "robotics.json",
    "medical": "medical.json",
    "medical_robotics": "medical_robotics.json"
}

knowledge_vectors = []


def load_knowledge():
    global knowledge_vectors

    documents = []

    for domain, filename in DOMAIN_FILES.items():

        file_path = KNOWLEDGE_DIR / filename

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        entries = data.get("knowledge", data.get("instruments", []))

        for entry in entries:

            description = (
                f"Domain: {domain}. "
                f"Name: {entry['name']}. "
                f"Category: {entry['category']}. "
                f"Function: {entry['function']}. "
                f"Characteristics: {entry['characteristics']}. "
                f"Alternative names: "
                f"{', '.join(entry['alternative_names'])}."
            )

            documents.append({
                "domain": domain,
                "name": entry["name"],
                "information": description
            })

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[
            "search_document: " + item["information"]
            for item in documents
        ]
    )

    for item in response.data:
        documents[item.index]["embedding"] = item.embedding

    knowledge_vectors = documents

    print("Knowledge bases loaded successfully!")
    print("Total knowledge entries:", len(knowledge_vectors))


def create_embedding(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input="search_query: " + text
    )

    return response.data[0].embedding


def cosine_similarity(a, b):

    dot = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x * x for x in a))
    magnitude_b = math.sqrt(sum(x * x for x in b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot / (magnitude_a * magnitude_b)


def search_knowledge(query, domains=None, top_k=5):

    query_embedding = create_embedding(query)

    results = []

    for item in knowledge_vectors:

        if domains and item["domain"] not in domains:
            continue

        score = cosine_similarity(
            query_embedding,
            item["embedding"]
        )

        results.append({
            "domain": item["domain"],
            "name": item["name"],
            "score": score,
            "information": item["information"]
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


load_knowledge()
