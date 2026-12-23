"""Configure the two immutable HTTPS sources once the paired releases are public."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse
from release_io import HERE, configuration


def fixed_link(link, filename):
    parsed = urlparse(link)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.fragment or "latest" in parsed.path.lower().split("/")
            or parsed.path.rsplit("/", 1)[-1] != filename
            or parsed.query not in ("", "download=1")):
        raise ValueError(f"Expected a direct version-specific public HTTPS link ending in {filename}.")
    return link


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", help="Versioned directory containing both public assets")
    parser.add_argument("--data-url", help="Version-specific URL for data.zip")
    parser.add_argument("--codes-url", help="Version-specific URL for codes.zip")
    args = parser.parse_args()
    if args.base_url and (args.data_url or args.codes_url):
        parser.error("Choose either --base-url or both separate URLs.")
    if not args.base_url and not (args.data_url and args.codes_url):
        parser.error("Supply both URLs, or one version-specific base URL.")
    cfg = configuration()
    for kind, entry in cfg["archives"].items():
        url = (args.base_url.rstrip("/") + "/" + entry["filename"] if args.base_url
               else getattr(args, kind + "_url"))
        entry["url"] = fixed_link(url, entry["filename"])
    cfg["publication_state"] = "urls_configured_unverified"
    cfg["cloud_execution_verified"] = False
    cfg["binder_url"] = None
    target = HERE / "binder_release.json"
    temporary = target.with_suffix(".json.new")
    with temporary.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
        f.write("\n")
    temporary.replace(target)
    print("Both URLs configured locally. The launcher will verify the downloaded archives against the original pins.")


if __name__ == "__main__":
    main()
