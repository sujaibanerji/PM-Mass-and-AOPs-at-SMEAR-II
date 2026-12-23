"""Revision-specific contracts for downloads, configuration and figure numbering."""
import re
import unittest
from pathlib import Path
from configure_release import fixed_link
from launcher import FIGURES, figure_source
from start import DOWNLOADS


class RevisionTests(unittest.TestCase):
    def test_figures_match_revision(self):
        self.assertEqual(len(FIGURES), 10)
        expected = ["figures_1_to_4/figure_" + str(i) for i in range(1, 5)]
        expected += ["replay/python/main_manuscript/figure_" + str(i) for i in (6, 7, 8)]
        expected += ["replay/python/supplementary_information/figure_S" + str(i) for i in (1, 2, 3)]
        self.assertEqual([figure_source(Path("."), f).as_posix() for f in FIGURES], expected)

    def test_download_routes(self):
        root = "outputs/20261223T224010123456Z/"
        for item in ["results.zip", "results/verification.json"] + [
                f"results/figures/figure_{k}.{ext}" for k in FIGURES for ext in ["pdf", "png"]]:
            for sep in ("/", "\\"):
                self.assertTrue(any(re.fullmatch(p, (root+item).replace("/", sep)) for p in DOWNLOADS))
        for item in ["data.zip", "codes.zip", "../data.zip", "launcher.log", "results/figures/figure_8.pdf"]:
            self.assertFalse(any(re.fullmatch(p, root+item) for p in DOWNLOADS))

    def test_release_links(self):
        for kind in ("data", "codes"):
            link = f"https://example.org/records/1234/files/{kind}.zip?download=1"
            self.assertEqual(fixed_link(link, kind+".zip"), link)
        for link in ("http://example.org/r/data.zip", "https://example.org/latest/data.zip",
                     "https://example.org/v1/codes.zip", "https://example.org/data.zip?token=abc"):
            with self.assertRaises(ValueError):
                fixed_link(link, "data.zip")


if __name__ == "__main__":
    unittest.main()
