# Paper III · Revision 3

**Behavior of aerosol particles during dust- and pollen-affected time periods in southern Finland**

[**Launch the verified analysis on Binder**](https://mybinder.org/v2/gh/sujaibanerji/PM-Mass-and-AOPs-at-SMEAR-II/b89f0a12779c7f7e65f3d430a0b6f748176b167d?urlpath=voila/render/One_click.ipynb)

Keep the tab open. The notebook starts automatically and retrieves the two published archives from Zenodo. When **Verification finished** appears, select **Download results.zip**. Extract the ZIP and open **index.html** to browse the figures and tables. Download your results before leaving the session.

The verified run took 4 min 25 s for the analysis, plus build, startup and download time. Run times vary with server availability. If a launch fails, try the same link later or use the local instructions below.

This notebook runs the revised Python analysis using two specific Zenodo deposits.

| Archive | DOI | File size |
| --- | --- | ---: |
| [data.zip](https://zenodo.org/records/25583934/files/data.zip?download=1) | [10.5281/zenodo.25583934](https://doi.org/10.5281/zenodo.25583934) | 455,308,859 bytes |
| [codes.zip](https://zenodo.org/records/25583890/files/codes.zip?download=1) | [10.5281/zenodo.25583890](https://doi.org/10.5281/zenodo.25583890) | 3,153,442 bytes |

The launcher first looks for each ZIP in the extracted Binder directory and its parent. It downloads missing files from the links above unless you select offline mode or explicitly set an archive directory. A mismatched local file stops the run. Each fresh run downloads any missing archives again. To save bandwidth, keep both matching ZIPs beside the extracted folder. The manuscript PDF files are unnecessary for execution.

## Run locally

Start in a short, writable folder with several GB of temporary space. Place binder.zip there and activate a fresh Python 3.13 environment. For offline analysis, also place data.zip and codes.zip in this folder and leave them intact.

    python -m zipfile -e binder.zip binder
    python -m pip install -r binder/.binder/requirements.txt

To open the interactive view, install the interface packages and start the local server.

    python -m pip install -r binder/.binder/ui-requirements.txt -r binder/.binder/security-requirements.txt
    python -m pip check
    python binder/start.py

Keep the tab open. The notebook runs automatically, once per kernel. Download results.zip after verification, then stop the server with Ctrl+C. The local interface serves only the generated download files through its file endpoint. If memory permits, use the option `--workers 4` to run multiple steps concurrently. The default is one worker. If the run fails, read the log, resolve the error and select **Retry failed run**.

For a command-line run, only the six scientific packages in requirements.txt are needed. Choose a new output directory each time.

To use the configured Zenodo downloads when local files are missing, run

    python binder/launcher.py --workers 4 --output-dir review

To use only the two local archives, run

    python binder/launcher.py --offline --archive-dir . --workers 4 --output-dir review

A successful run ends with a zero exit code and writes **review/results.zip**. Open **review/results/index.html** to browse the figures and tables. The verification report is in **review/results/verification.json**. The optional `--historical-recompute` flag repeats the earlier r6 Python analysis in addition to the revision. It takes longer and produces separate outputs. Do not rely on partial output from a failed run.

## What the run verifies

* The launcher checks both archive sizes and SHA-256 digests against binder_release.json. It rejects a mismatch and uses a new workspace for each run.
* The driver in codes.zip reconstructs the collection metrics from processed hourly measurements. The checks cover 216,715 rows, including missing values. The six earlier sensitivity tables contain 4,510 rows in total. The nine current exports contain 6,463 rows. See the table checks in verification.json for numeric tolerances and byte comparisons.
* For sample P1, the revised PM₁₀ light scattering coefficient at 550 nm is calculated from hourly measurements. The July value of 5.73 Mm⁻¹ is an archived comparison. Its underlying daily series and full screening history are unavailable.
* The focal absorption and mass absorption efficiency use 520 nm. Scattering, mass scattering efficiency and single-scattering albedo use 550 nm. The albedo calculation uses the derived absorption coefficient at 550 nm.
* Figures 1–4 show whiskers at the 5th and 95th percentiles. Figures 5–7 use the numerical inputs of archived Figures 6–8. The earlier workflow diagram is omitted. Supplementary Figures S1–S3 retain their numbering. Plots precede final manuscript typesetting.
* The run starts from processed measurements, eligibility flags and archived inputs. It cannot independently verify calibration, original note classification or particle origin. The microscopy check covers arithmetic. Historical reconstruction has the limits described in the README inside codes.zip. No separate Julia run is claimed.

## Hosted verification

On 24 December 2026, MyBinder built the [tested commit](https://github.com/sujaibanerji/PM-Mass-and-AOPs-at-SMEAR-II/tree/b89f0a12779c7f7e65f3d430a0b6f748176b167d), passed all 23 build tests and launched the revised analysis in Voilà on a Linux server. The link above always requests this commit. All ten analysis jobs finished successfully. The browser displayed seven main figures and three supplementary figures. The downloaded archive contained the verified results.

We compared all 68 CSV tables with the local run, including four compressed tables. After decompression, 23 files were byte identical, 40 differed only in line endings and five contained rounding differences. The largest absolute numerical difference was 1.78 × 10⁻¹⁵, within the comparison tolerance of 10⁻¹². The ten PNG figures matched pixel for pixel.

[Hosted verification](HOSTED-VERIFICATION.json) documents the browser run and the independent output comparison. The launcher writes the same default cloud flag on every platform because it cannot verify its own hosting environment. The separate [Zenodo check](ZENODO-VERIFICATION.json) and [local check](LOCAL-VERIFICATION.json) document earlier tests. The hosted check covers the complete revised Python workflow from processed measurements. The optional earlier r6 recalculation was excluded.

## Run the launcher tests

After installing the interface packages, run `python -B -m unittest discover -v` from the extracted Binder directory. The tests cover the user interface state, filenames, download routes, selected safety checks and figure numbering. The full scientific check requires the paired archives and is separate from the unit tests.
