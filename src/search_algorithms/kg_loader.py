"""Load the NER entities into Stardog and export them to data/entities.csv.

Steps:
  1. Get unique (name, type) pairs from ner_extract.py
  2. Turn each pair into triples, for example:
       :Paris a :Location ; rdfs:label "Paris" .
  3. Load the triples into the Stardog database (replacing old data)
  4. Run one SPARQL query to read the labels back
  5. Save them to data/entities.csv (column: label)

After this, the benchmark only reads the csv and never calls Stardog.
Credentials come from .env (see .env.example), never from this file.
"""

import csv
import os
from urllib.parse import quote

import stardog
from dotenv import load_dotenv

from .ner_extract import build_ner_pipeline, extract_entities, load_articles

load_dotenv()

ENTITIES_CSV = "data/entities.csv"
MAX_LABELS = 10_000  # the LIMIT of the SPARQL query
BASE = "http://example.org/search#"
CLASSES = {"PER": "Person", "ORG": "Organization", "LOC": "Location"}

QUERY = f"""
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?label WHERE {{ ?e rdfs:label ?label }}
LIMIT {MAX_LABELS}
"""


def entity_iri(name):
    """A safe IRI for a name: 'Angela Merkel' -> <...#Angela%20Merkel>."""
    return f"<{BASE}{quote(name, safe='')}>"


def turtle_literal(text):
    """Put text in quotes, escaping backslashes and quotes."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_turtle(entities):
    """Turn (name, type) pairs into Turtle text, one entity per line."""
    lines = [
        f"@prefix : <{BASE}> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "",
    ]
    for name, entity_type in entities:
        lines.append(f"{entity_iri(name)} a :{CLASSES[entity_type]} ; "
                     f"rdfs:label {turtle_literal(name)} .")
    return "\n".join(lines) + "\n"


def connect():
    variable_names = (
        "STARDOG_ENDPOINT",
        "STARDOG_DATABASE",
        "STARDOG_USERNAME",
        "STARDOG_PASSWORD",
    )
    missing = [name for name in variable_names if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing Stardog configuration: " + ", ".join(missing)
            + ". Copy .env.example to .env and fill in your credentials."
        )

    details = {
        "endpoint": os.environ["STARDOG_ENDPOINT"],
        "username": os.environ["STARDOG_USERNAME"],
        "password": os.environ["STARDOG_PASSWORD"],
    }
    return stardog.Connection(os.environ["STARDOG_DATABASE"], **details)


def load_triples(conn, turtle):
    """Replace everything in the database with our triples."""
    conn.begin()
    conn.clear()
    conn.add(stardog.content.Raw(turtle, content_type="text/turtle"))
    conn.commit()


def query_labels(conn):
    result = conn.select(QUERY)
    return [row["label"]["value"] for row in result["results"]["bindings"]]


def save_labels(labels, path=ENTITIES_CSV):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["label"])
        for label in labels:
            writer.writerow([label])


def main():
    entities = extract_entities(load_articles(), build_ner_pipeline())
    turtle = build_turtle(entities)
    print(f"\nBuilt triples for {len(entities)} entities")

    with connect() as conn:
        load_triples(conn, turtle)
        print("Loaded the triples into Stardog")
        labels = query_labels(conn)

    save_labels(labels)
    print(f"Saved {len(labels)} labels to {ENTITIES_CSV}")


if __name__ == "__main__":
    main()
