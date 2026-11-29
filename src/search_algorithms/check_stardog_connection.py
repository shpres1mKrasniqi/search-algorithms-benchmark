import os

import stardog
from dotenv import load_dotenv

load_dotenv()

STARDOG_VARIABLES = (
    "STARDOG_ENDPOINT",
    "STARDOG_DATABASE",
    "STARDOG_USERNAME",
    "STARDOG_PASSWORD",
)


def get_connection_details():
    missing = [name for name in STARDOG_VARIABLES if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing Stardog configuration: " + ", ".join(missing)
            + ". Copy .env.example to .env and fill in your credentials."
        )

    return {
        "database": os.environ["STARDOG_DATABASE"],
        "details": {
            "endpoint": os.environ["STARDOG_ENDPOINT"],
            "username": os.environ["STARDOG_USERNAME"],
            "password": os.environ["STARDOG_PASSWORD"],
        },
    }


def main():
    config = get_connection_details()

    with stardog.Connection(config["database"], **config["details"]) as conn:
        result = conn.select("SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }")
        print(result)


if __name__ == "__main__":
    main()