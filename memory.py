from contextlib import contextmanager
from datetime import datetime, timezone

import ollama
import weaviate
from weaviate.classes.config import Configure
from weaviate.classes.query import MetadataQuery

EMBED_MODEL = "qwen3-embedding:0.6b"
COLLECTION = "Memory"
DUPLICATE_DISTANCE = 0.08      # ближче за це — такий факт уже є


def _embed(text: str) -> list[float]:
    return ollama.embed(model=EMBED_MODEL, input=text)["embeddings"][0]


@contextmanager
def _collection():             # підключитися, віддати колекцію, закрити з'єднання
    with weaviate.connect_to_local() as client:
        if not client.collections.exists(COLLECTION):
            client.collections.create(COLLECTION, vector_config=Configure.Vectors.self_provided())
        yield client.collections.get(COLLECTION)


def save_memory(text: str) -> str:
    """Save a lasting fact, preference or completed task to long-term memory."""
    text = str(text).strip()
    if not text:
        return "Nothing to save."
    vector = _embed(text)
    with _collection() as collection:
        found = collection.query.near_vector(
            near_vector=vector, limit=1, return_metadata=MetadataQuery(distance=True))
        if found.objects and found.objects[0].metadata.distance < DUPLICATE_DISTANCE:
            return f"Already remembered: {found.objects[0].properties['text']}"
        collection.data.insert(
            properties={"text": text, "created_at": datetime.now(timezone.utc)}, vector=vector)
    return f"Remembered: {text}"


def recall(message: str, limit: int = 3, max_distance: float = 0.7) -> list[dict]:
    query = f"Instruct: Retrieve facts about the user relevant to the message\nQuery:{message}"
    vector = _embed(query)
    with _collection() as collection:
        result = collection.query.near_vector(
            near_vector=vector, 
            limit=limit, 
            return_metadata=MetadataQuery(distance=True)
        )
        memories = []
        for item in result.objects:                     
            distance = item.metadata.distance
            if distance > max_distance:                 
                continue                                

            memory = {
                "text": item.properties["text"],
                "distance": round(distance, 3),         
            }
            memories.append(memory)

        return memories

def all_memories() -> list[dict]:
    memories = []
    with _collection() as collection:
        for item in collection.iterator():          
            memory = dict(item.properties)          
            memories.append(memory)

        return memories