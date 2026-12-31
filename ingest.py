
import hashlib
from pathlib import Path

from sentence_transformers import SentenceTransformer
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma


PROJECT_ROOT = Path(__file__).resolve().parent
KNOWLEDGE_DIR = PROJECT_ROOT / "docs" / "knowledge"
CHROMA_DB_DIR = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "helpdesk_knowledge"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


class LocalEmbeddings(Embeddings):
    """Generate embeddings locally using Sentence Transformers."""

    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(
            texts,
            show_progress_bar=False
        )
        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        vector = self.model.encode(text)
        return vector.tolist()


def load_documents(
    knowledge_dir: Path = KNOWLEDGE_DIR
) -> list[Document]:
    """Load Markdown knowledge documents with source metadata."""

    if not knowledge_dir.exists():
        raise FileNotFoundError(
            f"Knowledge directory not found: {knowledge_dir}"
        )

    documents = []

    for file_path in sorted(knowledge_dir.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")

        if not content.strip():
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={"source": file_path.name}
            )
        )

    if not documents:
        raise ValueError(
            f"No non-empty Markdown documents found in {knowledge_dir}"
        )

    return documents


def split_documents(
    documents: list[Document]
) -> list[Document]:
    """Split documents into 500-character chunks with 50 overlap."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(documents)

    # Keep chunk indexes separate for each source document.
    indexes: dict[str, int] = {}

    for chunk in chunks:
        source = chunk.metadata["source"]
        chunk.metadata["chunk_index"] = indexes.get(source, 0)
        indexes[source] = chunk.metadata["chunk_index"] + 1

    return chunks


def generate_chunk_id(chunk: Document) -> str:
    """Generate a deterministic ID for each source chunk."""

    source = chunk.metadata["source"]
    content = chunk.page_content

    unique_value = f"{source}\0{content}"

    return hashlib.sha256(
        unique_value.encode("utf-8")
    ).hexdigest()


def create_vector_store(
    persist_directory: Path = CHROMA_DB_DIR,
    embeddings: Embeddings | None = None
) -> Chroma:
    """Create or connect to the persistent Chroma collection."""

    if embeddings is None:
        embeddings = LocalEmbeddings()

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(persist_directory)
    )


def ingest_documents(
    knowledge_dir: Path = KNOWLEDGE_DIR,
    persist_directory: Path = CHROMA_DB_DIR,
    embeddings: Embeddings | None = None
) -> Chroma:
    """Load, split and store documents without duplicating chunks."""

    documents = load_documents(knowledge_dir)
    chunks = split_documents(documents)

    vector_store = create_vector_store(
        persist_directory=persist_directory,
        embeddings=embeddings
    )

    chunk_ids = [
        generate_chunk_id(chunk)
        for chunk in chunks
    ]

    existing = vector_store.get()
    existing_ids = set(existing["ids"])
    desired_ids = set(chunk_ids)

    # Remove chunks that are no longer present in the source documents.
    stale_ids = existing_ids - desired_ids

    if stale_ids:
        vector_store.delete(ids=list(stale_ids))

    # Add only chunks that are not already stored.
    new_chunks = []
    new_ids = []

    for chunk, chunk_id in zip(chunks, chunk_ids):
        if chunk_id not in existing_ids:
            new_chunks.append(chunk)
            new_ids.append(chunk_id)

    if new_chunks:
        vector_store.add_documents(
            documents=new_chunks,
            ids=new_ids
        )

    return vector_store


def search_examples(vector_store: Chroma) -> list[dict]:
    """Run sample searches and collect their results."""

    queries = [
        "how many leave days",
        "reset my password",
        "claim travel expenses"
    ]

    all_results = []

    for query in queries:
        print(f"\nSearch: {query}")
        print("-" * 60)

        results = vector_store.similarity_search(query, k=2)
        query_results = []

        for result in results:
            item = {
                "source": result.metadata["source"],
                "chunk_index": result.metadata["chunk_index"],
                "content": result.page_content
            }

            query_results.append(item)

            print(f"Source: {item['source']}")
            print(f"Chunk: {item['chunk_index']}")
            print(f"Content: {item['content']}")
            print("-" * 60)

        if not query_results:
            print("No matching documents found.")

        all_results.append({
            "query": query,
            "results": query_results
        })

    return all_results

def save_search_results(
    search_results: list[dict],
    output_path: Path = PROJECT_ROOT / "docs" / "retrieval_results.md"
) -> Path:
    """Save sample retrieval results as a Markdown report."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Day 6 - Sample Retrieval Results",
        "",
        "Generated by running `python ingest.py`.",
        ""
    ]

    for item in search_results:
        lines.extend([
            f"## Query: {item['query']}",
            ""
        ])

        if not item["results"]:
            lines.extend(["No matching documents found.", ""])
            continue

        for result in item["results"]:
            lines.extend([
                f"**Source:** `{result['source']}`",
                f"**Chunk:** `{result['chunk_index']}`",
                "",
                "```text",
                result["content"],
                "```",
                ""
            ])

    output_path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    return output_path




def main() -> None:
    print("Starting document ingestion...")

    vector_store = ingest_documents()

    total_chunks = len(vector_store.get()["ids"])

    print("\nIngestion completed successfully.")
    print(f"Total chunks stored: {total_chunks}")

    search_results = search_examples(vector_store)

    report_path = save_search_results(search_results)

    print(f"\nSearch results saved to: {report_path}")


if __name__ == "__main__":
    main()
