from search_algorithms.search_visualization import (
    binary_search_steps,
    linear_search_steps,
)
from search_algorithms.benchmark import measure_live


def test_linear_search_steps_include_found_and_not_found():
    found = linear_search_steps([4, 8, 15, 16], 15)
    missing = linear_search_steps([4, 8, 15, 16], 99)

    assert found[-1]["found"]
    assert found[-1]["index"] == 2
    assert found[-1]["comparisons"] == 3

    assert not missing[-1]["found"]
    assert missing[-1]["result_index"] == -1
    assert missing[-1]["comparisons"] == 4


def test_binary_search_steps_include_mid_and_found():
    steps = binary_search_steps([1, 3, 5, 7, 9], 7)

    assert steps[-1]["found"]
    assert steps[-1]["result_index"] == 3
    assert steps[-1]["comparisons"] == 2
    assert steps[-1]["mid"] == 3


def test_binary_search_steps_not_found():
    steps = binary_search_steps([1, 3, 5, 7, 9], 8)

    assert not steps[-1]["found"]
    assert steps[-1]["direction"] == "not_found"
    assert steps[-1]["result_index"] == -1


def test_live_benchmark_reports_time_and_comparisons():
    results = measure_live(list(range(100)), 100, repeats=3)

    assert results["linear"]["comparisons"] == 100
    assert results["binary"]["comparisons"] <= 8
    assert results["linear"]["time_ms"] >= 0
    assert results["binary"]["time_ms"] >= 0
    assert results["linear"]["repeats"] == 3
