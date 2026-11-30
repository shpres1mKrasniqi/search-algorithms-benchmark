# search-algorithms-benchmark

Linear search vs. binary search, benchmarked on synthetic data and on entity names
extracted with a Hugging Face NER model and stored in a Stardog knowledge graph.

University project for Advanced Programming / Data Structures and Algorithms.

## Table of contents

1. [Project status](#project-status)
2. [Requirements](#requirements)
3. [Getting the project](#getting-the-project)
4. [Setup](#setup)
5. [Running the code](#running-the-code)
6. [Running the tests](#running-the-tests)
7. [The algorithms](#the-algorithms)
8. [Project structure](#project-structure)
9. [Team workflow](#team-workflow)
10. [Troubleshooting](#troubleshooting)

## Project status

| Component | File | Status |
|---|---|---|
| Linear search (with `verbose`) | `src/search_algorithms/linear_search.py` | Done |
| Binary search (with `verbose`) | `src/search_algorithms/binary_search.py` | Done |
| Tests (algorithms, NER, plots, visualization, KG loader) | `tests/` | Done (43 tests) |
| Benchmark data preparation | `src/search_algorithms/prepare_data.py` | Done |
| Demo | `src/search_algorithms/main.py` | Done |
| Named Entity Recognition (Hugging Face) | `src/search_algorithms/ner_extract.py` | Done |
| Knowledge graph loading (Stardog) | `src/search_algorithms/kg_loader.py` | Done (verified against Stardog Cloud) |
| Synthetic benchmark | `src/search_algorithms/benchmark.py` | Done |
| Knowledge graph benchmark | `src/search_algorithms/benchmark.py` | Done (sizes 500 / 1,000 / 2,000) |
| Plots | `src/search_algorithms/plot_results.py` | Done |
| Interactive visualization (Streamlit) | `src/search_algorithms/app.py` | Done |
| Written report | `docs/report/report.md` | Draft |

This table is updated whenever a component is merged.

## Requirements

- Python 3.12 or newer
- Git
- Around 5 GB of free disk space (`torch` and `transformers` are large packages)
- A Stardog Cloud account (only needed later, for the knowledge graph part)

## Getting the project

```
git clone https://github.com/shpres1mKrasniqi/search-algorithms-benchmark.git
cd search-algorithms-benchmark
```

To get the latest changes later:

```
git checkout main
git pull origin main
```

## Setup

Create a virtual environment and install the dependencies.

**Windows (PowerShell):**

```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

**macOS / Linux:**

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

You should see `(.venv)` at the start of your terminal prompt when the environment
is active. In PyCharm, select the `.venv` interpreter under
Settings > Project > Python Interpreter.

Dependencies (`requirements.txt`):

| Package | Used for |
|---|---|
| `pytest` | Tests |
| `matplotlib` | Plots |
| `transformers`, `torch` | Named Entity Recognition |
| `datasets` | Loading the public AG News dataset |
| `pystardog` | Talking to Stardog |
| `python-dotenv` | Reading credentials from `.env` |
| `streamlit` | The interactive visualization |

## Running the code

Run commands from the project root, the folder containing `pytest.ini`.

### 1. Run the demo

The demo shows a found and a not-found target for both algorithms:

```
search-demo
```

It enables `verbose=True`, so each step is printed in the terminal.

### 2. Run the tests

```
pytest
```

The tests cover the algorithms, the NER helpers, the plots, the step-by-step
visualization data and the Stardog triple builders. None of them needs internet
access or a Stardog connection.

### 3. Test NER on three articles

On Windows PowerShell:

```powershell
$env:NUM_ARTICLES="3"
$env:CHUNK_SIZE="3"
$env:BATCH_SIZE="3"
search-ner
```

This loads three AG News articles, runs the Hugging Face NER model, removes
duplicates, and writes `data/entities.csv`.

The model and dataset require internet access the first time they are downloaded.

### 4. Run NER on the configured article count

Remove the PowerShell test variables if they are still set:

```powershell
Remove-Item Env:NUM_ARTICLES
Remove-Item Env:CHUNK_SIZE
Remove-Item Env:BATCH_SIZE
```

Then run:

```
search-ner
```

The default is 500 articles, unless `.env` overrides it.

### 5. Run the synthetic benchmark

```
search-benchmark
```

This times both algorithms on the synthetic worst-case datasets and writes
`results/benchmark.csv`. Stardog is not needed for this run.

### 6. Run the interactive visualization

Install the project and optional demo dependency:

```powershell
pip install -e ".[demo]"
```

Start Streamlit:

```powershell
search-app
```

The visualizer shows linear and binary search comparisons step by step. It can
use synthetic numbers or the entity list in `data/entities.csv`. The animation
uses deliberate delays and is separate from benchmark timing, so it does not
change measurements stored in `results/benchmark.csv`.

`search-app` starts Streamlit in headless mode, so it does not open a browser by
itself. Open <http://localhost:8501> yourself, or start it with
`streamlit run src/search_algorithms/app.py`, which opens the browser
automatically. Stop it with `Ctrl+C`.

For the live animation use small lists (64 elements or fewer). A target that is
not in a list of 2,000 entities makes linear search take 2,000 animated steps.

### 7. Load the knowledge graph into Stardog

Needs a filled-in `.env` (see [Stardog configuration](#stardog-configuration)).
Check the connection first, then load:

```
search-stardog-check
search-kg
```

`search-kg` runs the NER step, turns every entity into two triples (its type and
its label), **clears the database**, loads the triples, reads the labels back with
one SPARQL query and rewrites `data/entities.csv`. Use `NUM_ARTICLES=2000` for the
full list (about 2 minutes). Running `search-stardog-check` afterwards should show
one `rdf:type` triple per (name, type) pair plus one `rdfs:label` triple per unique
name, for example 4,273 triples for 2,147 pairs and 2,126 unique names.

### 8. Create the plots

```
search-plots
```

Writes `results/time_vs_n.png` (regular and log-log) and `results/comparisons_vs_n.png`
(with the reference curves n and log2(n)) from `results/benchmark.csv`.

Recommended order for a full run: `search-kg`, `search-benchmark`, `search-plots`.

## The algorithms

Both functions return a tuple `(index, comparisons)`. The index is `-1` when the
target is not found. One comparison is counted per loop iteration.

| | Linear search | Binary search |
|---|---|---|
| File | `linear_search.py` | `binary_search.py` |
| Input must be sorted | No | Yes |
| How it works | Checks elements from left to right | Repeatedly halves the search interval |
| Best case | O(1) | O(1) |
| Worst case | O(n) | O(log n) |
| Extra space | O(1) | O(1) |
| Duplicates | Returns the first match | Returns any matching index |

Both accept `verbose=True` to print every step. Verbose mode is off by default so
that printing does not distort the benchmark timings.

## Project structure

```
search-algorithms-benchmark/
├── src/
│   └── search_algorithms/
│       ├── linear_search.py     Linear-search implementation
│       ├── binary_search.py     Binary-search implementation
│       ├── main.py              Algorithm demonstration
│       ├── prepare_data.py      Synthetic and KG benchmark lists
│       ├── ner_extract.py       AG News and Hugging Face NER
│       ├── kg_loader.py         Stardog loading and SPARQL export
│       ├── benchmark.py         Timing and comparison measurements
│       ├── plot_results.py      Benchmark plot generation
│       ├── app.py               Streamlit visualization (search-app)
│       ├── search_visualization.py  Step data for the visualization
│       └── check_stardog_connection.py
├── tests/               Algorithm, NER, plot, visualization and KG loader tests
├── data/                Extracted entity input
├── results/             Benchmark CSV and generated plots
├── docs/
│   ├── report/          Written report
│   └── slides/          Presentation slides
├── pytest.ini
├── requirements.txt
└── README.md
```

## Benchmark design

Two scenarios, both searching for a target that does not exist (the worst case):

1. **Synthetic data:** `list(range(n))` for n = 1,000 / 5,000 / 10,000 / 50,000 /
   100,000 / 500,000 / 1,000,000.
2. **Knowledge graph data:** entity names from `data/entities.csv`, sorted
   alphabetically, in as many sizes as the extracted data allows.

Each measurement uses `time.perf_counter()`, is repeated five times, and the median
is stored. Comparison counts are recorded separately from time. Stardog query time
is not part of the benchmark. Results go to `results/benchmark.csv` with the
columns `dataset, algorithm, n, time_ms, comparisons`.

## Credentials

Stardog credentials must never be written in Python files or committed to Git.
They are read from a local `.env` file, which is listed in `.gitignore`. The
variable names are documented in `.env.example` and in
[Stardog configuration](#stardog-configuration).

## Team workflow

- Each task is developed on its own branch named `task/<short-name>`
  (for example `task/linear-search`).
- Changes reach `main` through a pull request that the other team member reviews.
- Run `pytest` before opening a pull request.
- Tasks are tracked in Jira.

## Troubleshooting

**`ModuleNotFoundError: No module named 'linear_search'` when running pytest**
Run `pytest` from the project root (the folder that contains `pytest.ini`).

**PowerShell refuses to activate the virtual environment**
Run this once, then activate again:
```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**`pytest` or `pip` is not found**
The virtual environment is not active. Activate it (see Setup) and check that
`(.venv)` appears in your prompt.

**`search-demo` (or another `search-...` command) is not recognized**
The project is not installed in the active environment. Run
`python -m pip install -e ".[demo]"` with `(.venv)` active. `python -m pip`
makes sure the package goes into the active environment.

**`StardogException: [403] ... User does not have read permissions for the index`**
The login works, but the Stardog user has no permission on the database. In the
Stardog Cloud security settings add an explicit permission for the user:
action `ALL`, resource type `db`, resource `search-algorithms-benchmark`. `ALL`
is needed because `search-kg` clears the database before loading.

**`pip install` takes very long**
`torch` is several hundred MB. This is normal on the first install.

## Stardog configuration

The knowledge graph part uses a Stardog Cloud database named `search-algorithms-benchmark`.
Credentials are never stored in the repository. They are read from a local `.env` file,
which is ignored by Git.

1. Copy the example file:
   ```
   copy .env.example .env        (Windows)
   cp .env.example .env          (macOS / Linux)
   ```
2. Fill in your own values in `.env`:
   ```
   STARDOG_ENDPOINT=https://<your-instance>.stardog.cloud:5820
   STARDOG_DATABASE=search-algorithms-benchmark
   STARDOG_USERNAME=<your Stardog user>
   STARDOG_PASSWORD=<your password>
   ```
3. Test the connection:
   ```
   search-stardog-check
   ```
   A result containing `'value': '0'` (an empty database) means it works.

Use a dedicated Stardog user with access to this database only. Never commit `.env`.

## Entity extraction (Hugging Face NER)

`ner_extract.py` reads news articles from the public `fancyzhx/ag_news` dataset and
extracts people (PER), organizations (ORG) and locations (LOC) with the pretrained model
`dslim/bert-base-NER`. No model is trained. The first run downloads the model
(about 400 MB) and the dataset into the local Hugging Face cache.

```
python -m search_algorithms.ner_extract
```

Settings (model, dataset, number of articles, confidence threshold) have defaults in the
code and can be overridden in `.env`; see `.env.example`. Entities with a confidence
below 0.90, other types, or names that are very short or do not start with a letter or
digit are dropped. Example result: 2,000 articles give about 2,150 unique (name, type) pairs.