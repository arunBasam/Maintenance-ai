"""Task 4: retrieval-augmented answers over the maintenance documents in task4/docs."""
import sys
from pathlib import Path

from llm import chat

DOCS = Path(__file__).parent / "docs"
NOT_FOUND = "Not found in the documents."
MAX_DISTANCE = 0.65  # cosine distance; tune this against your own questions

SYSTEM_PROMPT = f"""You are a maintenance assistant. Answer ONLY from the context.
Cite the chunk ids you used in square brackets.
If the context does not contain the answer, reply exactly: {NOT_FOUND}"""


def chunk_documents(folder: Path = DOCS, max_chars: int = 800) -> list[dict]:
    """One chunk per '##' section; long sections are split on paragraph breaks."""
    chunks = []
    for path in sorted(folder.glob("*.md")):
        title, *sections = path.read_text(encoding="utf-8").split("\n## ")
        title = title.lstrip("# ").strip()
        for section in sections:
            heading, _, body = section.partition("\n")
            parts, current = [], ""
            for para in body.strip().split("\n\n"):
                if current and len(current) + len(para) > max_chars:
                    parts.append(current)
                    current = ""
                current = f"{current}\n\n{para}".strip()
            parts.append(current)
            for part in parts:
                chunks.append({"id": f"{path.stem}#{len(chunks)}",
                               "text": f"{title} - {heading.strip()}\n{part}"})
    return chunks


def build_index():
    import chromadb
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

    client = chromadb.PersistentClient(path="chroma_db")
    # Rebuild on each start so that edited or deleted documents never linger.
    if any(getattr(c, "name", c) == "manuals" for c in client.list_collections()):
        client.delete_collection("manuals")
    collection = client.create_collection(
        "manuals",
        embedding_function=SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2"),
        metadata={"hnsw:space": "cosine"})
    chunks = chunk_documents()
    collection.add(ids=[c["id"] for c in chunks], documents=[c["text"] for c in chunks])
    return collection


def retrieve(collection, query: str, k: int = 3) -> list[dict]:
    hits = collection.query(query_texts=[query], n_results=k)
    return [{"id": i, "text": t, "distance": round(d, 3)}
            for i, t, d in zip(hits["ids"][0], hits["documents"][0], hits["distances"][0])]


def answer(collection, query: str, llm=chat) -> dict:
    retrieved = retrieve(collection, query)
    used = [c for c in retrieved if c["distance"] <= MAX_DISTANCE]
    if not used:  # nothing relevant: do not give the model a chance to guess
        return {"question": query, "answer": NOT_FOUND, "retrieved": retrieved, "used": []}
    context = "\n\n".join(f"[{c['id']}]\n{c['text']}" for c in used)
    reply = llm(SYSTEM_PROMPT, f"Context:\n{context}\n\nQuestion: {query}")
    return {"question": query, "answer": reply, "retrieved": retrieved, "used": [c["id"] for c in used]}


def show(result: dict) -> None:
    print("\nRetrieved chunks:")
    for c in result["retrieved"]:
        mark = "USED" if c["id"] in result["used"] else "skipped"
        print(f"  [{c['id']}] distance={c['distance']} ({mark})\n    " + c["text"].replace("\n", "\n    "))
    print(f"\nAnswer: {result['answer']}")


if __name__ == "__main__":
    index = build_index()
    if sys.argv[1:]:
        show(answer(index, " ".join(sys.argv[1:])))
    else:
        while question := input("\nQuestion (blank to quit): ").strip():
            show(answer(index, question))
