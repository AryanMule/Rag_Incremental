from src.ingestion.loaders import load_documents
from src.ingestion.metadata import validate_metadata
from src.ingestion.chunking import chunk_documents
from src.ingestion.indexer import index_documents, get_vector_store


def main():

    # Step 1: Load documents
    documents = load_documents()
    print("Documents loaded:", len(documents))

    # Step 2: Validate and attach metadata
    valid_documents = validate_metadata(documents)
    print("Documents with valid metadata:", len(valid_documents))

    # Step 3: Chunk documents
    chunks = chunk_documents(valid_documents)
    print("Chunks created:", len(chunks))

    if not chunks:
        print("No chunks available for indexing")
        return

    # Step 4: Index documents
    result = index_documents(chunks)
    print("Indexing result:", result)

    # Step 5: Verify ChromaDB
    vector_store = get_vector_store()

    print(
        "Total chunks stored:",
        vector_store._collection.count()
    )


if __name__ == "__main__":
    main()