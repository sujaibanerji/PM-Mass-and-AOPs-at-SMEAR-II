"""Start the Paper III notebook locally with downloads restricted to the results."""
import argparse
import os
from pathlib import Path
import sys

# Tornado passes platform-specific path separators to the file handler.
DOWNLOADS = [
    r"outputs[\\/]\d{8}T\d{12}Z[\\/]results\.zip",
    r"outputs[\\/]\d{8}T\d{12}Z[\\/]results[\\/]verification\.json",
    r"outputs[\\/]\d{8}T\d{12}Z[\\/]results[\\/]figures[\\/]figure_(?:[1-7]|S[1-3])\.(?:png|pdf)",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--port", type=int, default=8866)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")
    os.environ["PAPER_III_FILES"] = "/voila/files"
    os.environ["PAPER_III_WORKERS"] = str(args.workers)
    from voila.app import Voila
    app = Voila.instance()
    argv = ["One_click.ipynb", "--Voila.ip=127.0.0.1", f"--port={args.port}"]
    if args.no_browser:
        argv.append("--no-browser")
    app.initialize(argv)
    app.voila_configuration.file_allowlist = DOWNLOADS
    app.start()


if __name__ == "__main__":
    main()
