import argparse

import uvicorn

from portail.http import Dist, create_app


def main():
    parser = argparse.ArgumentParser(description="Portail Boréale, démonstration locale")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--fail-once", action="store_true", help="Simule un échec de sauvegarde.")
    options = parser.parse_args()
    if not (Dist / "index.html").is_file():
        parser.error("Construisez l’interface avec npm --prefix frontend run build.")
    uvicorn.run(create_app(fail_once=options.fail_once), host="127.0.0.1", port=options.port)


if __name__ == "__main__":
    main()
