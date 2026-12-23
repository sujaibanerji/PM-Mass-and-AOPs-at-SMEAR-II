"""Run the pinned Paper III analysis and package only the review outputs."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event, Thread
from time import monotonic
import zipfile

from release_io import HERE, configuration, prepare, sha

TITLE = "Behavior of aerosol particles during dust- and pollen-affected time periods in southern Finland"
FIGURES = [str(n) for n in range(1, 8)] + ["S1", "S2", "S3"]


def figure_source(results, label):
    saved = results / "replay/python"
    if label.startswith("S"):
        return saved / "supplementary_information" / ("figure_" + label)
    if int(label) <= 4:
        return results / "figures_1_to_4" / ("figure_" + label)
    return saved / "main_manuscript" / f"figure_{int(label) + 1}"


def write_gallery(folder):
    figures = []
    for label in FIGURES:
        path = f"figures/figure_{label}"
        figures.append(f'<section><h2>Figure {label}</h2><a href="{path}.pdf">Vector PDF</a> · '
                       f'<a href="{path}.png">PNG</a><img loading="lazy" src="{path}.png" '
                       f'alt="Figure {label}"></section>')
    links = ''.join(f'<li><a href="absorption520/current/{p.name}">{escape(p.stem.replace("_", " "))}</a></li>'
                    for p in sorted((folder / "absorption520/current").glob("*.csv")))
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Paper III | Results</title><style>
body{{font:17px/1.5 system-ui,sans-serif;color:#142930;max-width:970px;margin:3em auto;padding:0 4%}}
h1,h2{{font:600 1.8em/1.15 Georgia,serif}}a{{color:#004bad}} section{{border-top:1px solid #acb7bd;margin-top:2em}}
img{{display:block;max-width:100%;margin:1em auto}} small{{letter-spacing:1px;color:#0c5d58}}
</style><small>PAPER III &nbsp; / &nbsp; REVISION 3</small>
<h1>{escape(TITLE)}</h1>
<p>Figures 1–4 use the revised 5th and 95th percentiles. Figures 5–7 correspond to archived
Figures 6–8. The earlier workflow schematic is omitted. The figure exports precede final manuscript typesetting.</p>
<p><a href="verification.json">Verification record</a> ·
<a href="figures/boxplot_percentiles.csv">52 distributions</a> ·
<a href="hourly/hourly_qa.json">Hourly checks and sample P1</a> ·
<a href="dust/category_counts.csv">Dust counts</a></p>
<h2>Current results</h2>
<p>The focal absorption and mass absorption efficiency use 520 nm. Scattering, mass scattering efficiency
and single-scattering albedo use 550 nm. Unavailable confidence intervals remain missing.
Check each table's contrast direction before comparing estimates. The separate Evidence-Resolution
folder contains the earlier sensitivity calculations.</p><ul>{links}</ul>
<p>These results start from processed observations and saved inputs. They do not validate instrument calibration
or independently establish particle origin. The figures retain saved estimates where applicable.</p>
{''.join(figures)}</html>"""
    (folder / "index.html").write_text(body, encoding="utf-8")


def export(results, output, historical, progress):
    cfg = configuration()
    receipt = json.loads((results / "verification.json").read_bytes())
    if (receipt["status"] != "passed" or receipt["package"] != cfg["release_id"]
            or receipt["historical_requested"] != historical
            or any(receipt[k+"_sha256"] != cfg["archives"][k]["sha256"] for k in ("codes", "data"))):
        raise ValueError("The verification report does not match the requested analysis.")
    for name, count, rows in [("regenerated", 6, 4510), ("current", 9, 6463)]:
        tables = receipt[name]
        if len(tables) != count or sum(x["rows"] for x in tables) != rows:
            raise ValueError("Analysis table inventory is incomplete.")
    folder = output / "results"
    (folder / "figures").mkdir(parents=True)
    for label in FIGURES:
        for ext in (".pdf", ".png"):
            src = figure_source(results, label).with_suffix(ext)
            shutil.copyfile(src, folder / "figures" / ("figure_" + label + ext))
    shutil.copyfile(results / "figures_1_to_4/boxplot_percentiles.csv", folder / "figures/boxplot_percentiles.csv")
    shutil.copyfile(results / "verification.json", folder / "verification.json")
    for group in ("absorption520", "Evidence-Resolution", "hourly", "s15_1", "s15_2", "pollen"):
        shutil.copytree(results / group, folder / group)
    dust = results / "replay/python/supporting_figures_supplementary_information/dust_audit"
    shutil.copytree(dust, folder / "dust", ignore=shutil.ignore_patterns("*.log"))
    if historical:
        src = results / "replay/historical_recomputed"
        shutil.copytree(src, folder / "historical_recomputed", ignore=shutil.ignore_patterns(
            "*.log", ".run.lock", "_render", "matplotlib_cache", "__pycache__", "saved_input_work"))
    write_gallery(folder)
    report = dict(package=cfg["release_id"], status="passed", historical_recomputed=historical,
                  raw_instrument_reprocessing=False, cloud_verification=False, main_figures=7,
                  supplementary_figures=3, current_rows=6463, earlier_sensitivity_rows=4510,
                  data_sha256=receipt["data_sha256"], codes_sha256=receipt["codes_sha256"])
    (folder / "launcher_verification.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    progress("Packaging results and checking the download.")
    part = output / "results.zip.part"
    with zipfile.ZipFile(part, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(folder).as_posix())
    with zipfile.ZipFile(part) as z:
        if z.testzip() is not None:
            raise ValueError("The results archive failed verification.")
    part.rename(output / "results.zip")
    report.update(results_sha256=sha(output / "results.zip"), results_zip="results.zip")
    (output / "launcher_verification.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


def run(output=None, archive_dir=None, allow_network=True, historical=False, progress=print, workers=1):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = Path(output).resolve() if output else HERE / "outputs" / stamp
    if workers not in (1, 2, 3, 4):
        raise ValueError("Choose between one and four workers.")
    output.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PYTHONOPTIMIZE="0", PYTHONDONTWRITEBYTECODE="1",
               MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OMP_NUM_THREADS="1", PYTHONIOENCODING="utf8", PYTHONNOUSERSITE="1")
    env.pop("PYTHONPATH", None)
    # Keep temporary paths short on Windows. The driver validates and unpacks data.zip.
    with tempfile.TemporaryDirectory(prefix="p3_") as tmp:
        base = Path(tmp).resolve()
        source = base / "src"
        archives = prepare(source, archive_dir, allow_network, progress)
        results = base / "r"
        cmd = [sys.executable, "-B", "-u", str(source / "codes/run_revision.py"),
               "--data-zip", str(archives["data"]), "--codes-zip", str(archives["codes"]),
               "--workers", str(workers), "--output-dir", str(results)]
        if historical:
            cmd.append("--historical-recompute")
        start, done = monotonic(), Event()
        def heartbeat():
            while not done.wait(45):
                progress(f"Running · {int(monotonic()-start)} seconds elapsed")
        watch = Thread(target=heartbeat, daemon=True)
        watch.start()
        try:
            with (output / "launcher.log").open("x", encoding="utf-8") as log:
                with subprocess.Popen(cmd, cwd=source, env=env, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                      errors="replace") as proc:
                    for line in proc.stdout:
                        log.write(line)
                        log.flush()
                        if not line.startswith("Verification passed. See"):
                            progress(line.rstrip())
                if proc.returncode:
                    if (results / "logs").exists():
                        shutil.copytree(results / "logs", output / "logs")
                    if (results / "failure.json").is_file():
                        shutil.copyfile(results / "failure.json", output / "failure.json")
                    raise RuntimeError(f"Analysis failed. Inspect launcher.log in {output}.")
        finally:
            done.set()
            watch.join()
        export(results, output, historical, progress)
    progress("Verification passed. Seven manuscript figures and three supplementary figures are ready.")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--historical-recompute", action="store_true")
    parser.add_argument("--workers", type=int, default=1, choices=(1, 2, 3, 4))
    a = parser.parse_args()
    saved = run(a.output_dir, a.archive_dir, not a.offline, a.historical_recompute, workers=a.workers)
    print(saved / "results.zip")
