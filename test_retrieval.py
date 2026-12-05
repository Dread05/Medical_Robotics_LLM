
from retrieval import search_knowledge

questions = [
    "What is inverse kinematics?",
    "What is a surgical needle holder?",
    "How does a surgical robot work?"
]

for question in questions:

    print("\nQuestion:", question)

    results = search_knowledge(question, top_k=3)

    for result in results:
        print(
            result["domain"],
            "|",
            result["name"],
            "|",
            round(result["score"], 3)
        )
