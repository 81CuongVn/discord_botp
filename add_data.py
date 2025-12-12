import chromadb

# ChromaDB client
client = chromadb.PersistentClient(path="./data")
collection = client.get_or_create_collection(name="knowledge_base")

# Sample data
sample_data = [
    "The weather today is sunny with a high of 25°C.",
    "Python is a programming language.",
    "Discord is a communication platform.",
]

ids = [f"doc_{i}" for i in range(len(sample_data))]

collection.add(documents=sample_data, ids=ids)

print("Sample data added to ChromaDB.")