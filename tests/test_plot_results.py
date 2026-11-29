from search_algorithms.plot_results import (
    load_rows,
    plot_comparison_results,
    plot_time_results,
)


def test_load_rows_converts_numeric_fields(tmp_path):
    csv_path = tmp_path / "benchmark.csv"
    csv_path.write_text(
        "dataset,algorithm,n,time_ms,comparisons\n"
        "synthetic,linear,1000,1.25,1000\n",
        encoding="utf-8",
    )

    rows = load_rows(csv_path)

    assert rows == [{
        "dataset": "synthetic",
        "algorithm": "linear",
        "n": 1000,
        "time_ms": 1.25,
        "comparisons": 1000,
    }]


def test_plot_functions_create_png_files(tmp_path):
    rows = [
        {"dataset": "synthetic", "algorithm": "linear",
         "n": 1000, "time_ms": 0.1, "comparisons": 1000},
        {"dataset": "synthetic", "algorithm": "binary",
         "n": 1000, "time_ms": 0.001, "comparisons": 10},
    ]

    time_path = plot_time_results(rows, tmp_path)
    comparison_path = plot_comparison_results(rows, tmp_path)

    assert time_path.is_file()
    assert comparison_path.is_file()
    assert time_path.stat().st_size > 0
    assert comparison_path.stat().st_size > 0
