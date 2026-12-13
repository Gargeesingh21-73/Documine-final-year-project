from retriever import retrieve

CHUNKS = [
    {"text": "Python is a programming language used for data analysis", "page": 1},
    {"text": "Mangoes are sweet summer fruit", "page": 2},
    {"text": "Python snakes live in forests", "page": 3},
]


def test_best_match_is_ranked_first():
    results = retrieve("python programming language", CHUNKS)
    assert results[0]["page"] == 1
    assert [r["score"] for r in results] == sorted((r["score"] for r in results), reverse=True)


def test_unrelated_or_empty_input_returns_nothing():
    assert retrieve("quantum physics", CHUNKS) == []
    assert retrieve("", CHUNKS) == []
    assert retrieve("python", []) == []
