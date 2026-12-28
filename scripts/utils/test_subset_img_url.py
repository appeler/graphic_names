import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SampleTest(unittest.TestCase):
    def test_keep_only_eligible_pairs_in_input_order(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            output = Path(directory) / "output.csv"
            source.write_text(
                "gender,name,image_url\n" "F,X,a\nM,X,b\nM,Y,c\nF,X,d\nM,Y,e\n"
            )
            subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("subset_img_url.py")),
                    str(source),
                    "-o",
                    str(output),
                    "-c",
                    "2",
                    "-m",
                    "1",
                ],
                check=True,
            )
            with output.open() as stream:
                urls = [row["image_url"] for row in csv.DictReader(stream)]
            self.assertEqual(urls, ["a", "c", "d", "e"])
