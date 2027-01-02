
from traceweave.nlp.semantic_search import (
    generate_embeddings,
    semantic_search
)


def test_embedding_generation():
    embeddings = generate_embeddings([
        "Microsoft acquired a company.",
        "Google partnered with NASA."
    ])

    assert embeddings.shape == (2, 384)


def test_semantic_search_returns_results():
    documents = [
        "Microsoft acquired Activision Blizzard.",
        "The weather is pleasant today."
    ]

    embeddings = generate_embeddings(documents)

    results = semantic_search(
        "What did Microsoft buy?",
        documents,
        embeddings,
        top_k=1
    )

    assert len(results) == 1
    assert results[0]["text"] == documents[0]


def test_results_are_ranked():
    documents = [
        "The weather is pleasant today.",
        "Microsoft purchased a gaming company.",
        "Microsoft acquired Activision Blizzard."
    ]

    embeddings = generate_embeddings(documents)

    results = semantic_search(
        "What did Microsoft buy?",
        documents,
        embeddings,
        top_k=3
    )

    scores = [result["similarity"] for result in results]

    assert scores == sorted(scores, reverse=True)


def test_top_k_limits_results():
    documents = [
        "Microsoft acquired Activision Blizzard.",
        "Google partnered with NASA.",
        "The weather is pleasant today."
    ]

    embeddings = generate_embeddings(documents)

    results = semantic_search(
        "Tell me about companies.",
        documents,
        embeddings,
        top_k=2
    )

    assert len(results) == 2
