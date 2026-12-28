## Stratified random sample

From the repository root with Python 3 and pandas, draw 50 names per label from the search archive.

```sh
python scripts/utils/subset_img_url.py -c 100 -r 42 'validate/output-img-(1000+1000).csv.bz2'
```

The sampler draws half of the positive even count (`-c`, default 1,500) from each of F and M. A label and spelling must have more than 200 search rows by default (`-m`). The same spelling can qualify under both labels.

Within each draw, keep up to `-n` names (default 375) starting at `-s` (default 0). Use the same seed (`-r`) and count across slices to partition one draw. The output keeps all rows for the selected pairs in input order. Use `-o` to change the default `output-img-subset.csv` and `--no-header` to omit column names.

This example makes a new sample. The archived validation uses the existing tag files.

Run the sampler test with `python -m unittest discover -s scripts/utils`.
