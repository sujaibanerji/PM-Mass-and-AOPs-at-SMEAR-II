# Paper III · Revision 3

**Behavior of aerosol particles during dust- and pollen-affected time periods in southern Finland**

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

## Verification and hosted deployment

ZENODO-VERIFICATION.json documents the public archive check. The launcher fetched both files into an empty working directory. Their hashes matched the pair used for the earlier offline analysis in LOCAL-VERIFICATION.json. The two records cover different tests. Hosted Binder execution remains unverified.

1. Put the **contents** of this directory at the root of the Binder repository. Include the hidden .binder folder. Preserve Unix line endings and the executable bit on .binder/postBuild. If needed, use `git update-index --chmod=+x .binder/postBuild`. Exclude input archives, generated results and local environments.
2. Build from the new immutable commit. In the Binder launch form, choose URL and enter `voila/render/One_click.ipynb` as described in the [Voilà deployment guide](https://voila.readthedocs.io/en/stable/deploy.html#deployment-on-binder). In a regular Jupyter session, open One_click.ipynb and run the code cell once. The default download links assume the notebook is at the Jupyter server root. For standalone local use, start.py selects the appropriate file route.
3. Verify a fresh hosted run, the two archive digests, the downloaded report and all figures before distributing a new launch link. A local verification record alone cannot establish that the hosting service has enough memory, disk space or running time.

## Run the launcher tests

From the extracted Binder directory, run `python -B -m unittest discover -v`. The tests cover the user interface state, filenames, download routes, selected safety checks and figure numbering. The full scientific check requires the paired archives and is separate from the unit tests.
