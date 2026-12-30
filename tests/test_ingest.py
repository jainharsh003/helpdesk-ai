
from pathlib import Path

from langchain_core.embeddings import Embeddings

from ingest import (
    load_documents,
    split_documents,
    ingest_documents,
)


class FakeEmbeddings(Embeddings):
    """Deterministic embeddings for isolated tests."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [
            [float(len(text)), float(sum(ord(c) for c in text) % 100)]
            for text in texts
        ]

    def embed_query(self, text: str) -> list[float]:
        return [
            float(len(text)),
            float(sum(ord(c) for c in text) % 100)
        ]


def create_knowledge_docs(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)

    (directory / "leave_policy.md").write_text(
        "# Leave Policy\n\nEmployees receive 20 annual leave days. "
        * 20,
        encoding="utf-8"
    )

    (directory / "it_help.md").write_text(
        "# IT Help\n\nTo reset your password, open the company portal. "
        * 20,
        encoding="utf-8"
    )


def test_load_documents(tmp_path):
    knowledge_dir = tmp_path / "knowledge"
    create_knowledge_docs(knowledge_dir)

    documents = load_documents(knowledge_dir)

    assert len(documents) == 2

    sources = {doc.metadata["source"] for doc in documents}

    assert sources == {"leave_policy.md", "it_help.md"}


def test_split_documents():
    document = __import__(
        "langchain_core.documents",
        fromlist=["Document"]
    ).Document(
        page_content="A" * 1200,
        metadata={"source": "sample.md"}
    )

    chunks = split_documents([document])

    assert len(chunks) > 1
    assert all(len(chunk.page_content) <= 500 for chunk in chunks)
    assert all(chunk.metadata["source"] == "sample.md" for chunk in chunks)
    assert [chunk.metadata["chunk_index"] for chunk in chunks] == list(
        range(len(chunks))
    )


def test_ingestion_does_not_duplicate_chunks(tmp_path):
    knowledge_dir = tmp_path / "knowledge"
    database_dir = tmp_path / "chroma_db"

    create_knowledge_docs(knowledge_dir)

    embeddings = FakeEmbeddings()

    first_store = ingest_documents(
        knowledge_dir=knowledge_dir,
        persist_directory=database_dir,
        embeddings=embeddings
    )

    first_result = first_store.get()
    first_count = len(first_result["ids"])

    assert first_count > 0

    second_store = ingest_documents(
        knowledge_dir=knowledge_dir,
        persist_directory=database_dir,
        embeddings=embeddings
    )

    second_result = second_store.get()
    second_count = len(second_result["ids"])

    assert second_count == first_count
    assert len(set(second_result["ids"])) == second_count

    sources = {
        metadata["source"]
        for metadata in second_result["metadatas"]
    }

    assert sources == {"leave_policy.md", "it_help.md"}
