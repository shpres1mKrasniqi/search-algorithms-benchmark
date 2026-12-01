import pytest

from search_algorithms.kg_loader import (
    BASE,
    build_turtle,
    entity_iri,
    turtle_literal,
)


def test_entity_iri_encodes_spaces_and_quotes():
    assert entity_iri("Angela Merkel") == f"<{BASE}Angela%20Merkel>"
    assert entity_iri('Say "Hi"') == f"<{BASE}Say%20%22Hi%22>"


def test_entity_iri_encodes_slash_and_ampersand():
    assert entity_iri("AT&T/Co") == f"<{BASE}AT%26T%2FCo>"


def test_entity_iri_encodes_non_ascii_names():
    assert entity_iri("Z\u00fcrich") == f"<{BASE}Z%C3%BCrich>"


def test_turtle_literal_escapes_quotes_and_backslashes():
    assert turtle_literal("Reuters") == '"Reuters"'
    assert turtle_literal('He said "hi"') == '"He said \\"hi\\""'
    assert turtle_literal("a\\b") == '"a\\\\b"'


def test_build_turtle_starts_with_prefixes():
    turtle = build_turtle([("Reuters", "ORG")])
    lines = turtle.splitlines()

    assert lines[0] == f"@prefix : <{BASE}> ."
    assert lines[1].startswith("@prefix rdfs:")


def test_build_turtle_writes_one_line_per_entity():
    turtle = build_turtle([("Reuters", "ORG"), ("Baghdad", "LOC")])
    entity_lines = [line for line in turtle.splitlines() if " a :" in line]

    assert len(entity_lines) == 2
    assert turtle.endswith("\n")


def test_build_turtle_uses_the_right_class_for_each_type():
    turtle = build_turtle([
        ("Angela Merkel", "PER"),
        ("Reuters", "ORG"),
        ("Baghdad", "LOC"),
    ])

    assert "Angela%20Merkel> a :Person ; rdfs:label \"Angela Merkel\" ." in turtle
    assert "Reuters> a :Organization ; rdfs:label \"Reuters\" ." in turtle
    assert "Baghdad> a :Location ; rdfs:label \"Baghdad\" ." in turtle


def test_build_turtle_with_no_entities_has_only_prefixes():
    turtle = build_turtle([])

    assert " a :" not in turtle
    assert turtle.count("@prefix") == 2


def test_build_turtle_rejects_unknown_entity_type():
    with pytest.raises(KeyError):
        build_turtle([("Something", "MISC")])
