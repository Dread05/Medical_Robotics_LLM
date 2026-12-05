
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:1235/v1",
    api_key="lm-studio"
)

response = client.embeddings.create(
    model="text-embedding-nomic-embed-text-v1.5",
    input="A surgical needle holder is used to hold a needle during suturing."
)

embedding = response.data[0].embedding

print("Embedding generated successfully!")
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])
