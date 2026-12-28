#!/usr/bin/env python3
import argparse

import pandas as pd

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sample names by label")
    parser.add_argument("input", help="Input file name")
    parser.add_argument("-o", "--output", default="output-img-subset.csv")
    parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=1500,
        help="Total draw before slicing",
    )
    parser.add_argument("-r", "--random-state", type=int, default=None)
    parser.add_argument(
        "-m",
        "--min-url",
        type=int,
        default=200,
        help="Require more than this many search rows",
    )
    parser.add_argument(
        "-s",
        "--start",
        type=int,
        default=0,
        help="Start index within each label",
    )
    parser.add_argument(
        "-n",
        "--n",
        type=int,
        default=375,
        help="Maximum names to keep per label",
    )
    parser.add_argument("--no-header", dest="header", action="store_false")
    args = parser.parse_args()
    if args.count <= 0 or args.count % 2:
        parser.error("count must be positive and even")

    df = pd.read_csv(args.input, keep_default_na=False, dtype=str)
    if set(df["gender"]) != {"F", "M"}:
        parser.error("expected both F and M labels only")

    keys = ["gender", "name"]
    counts = df.groupby(keys).size()
    eligible = counts[counts > args.min_url].reset_index()
    selected = []
    for label in ("F", "M"):
        pool = eligible[eligible.gender == label]
        draw = pool.sample(args.count // 2, random_state=args.random_state)
        start, stop = args.start, args.start + args.n
        selected.append(draw.iloc[start:stop])

    # A spelling may qualify under only one label.
    pairs = pd.concat(selected).set_index(keys).index
    subset = df[df.set_index(keys).index.isin(pairs)]
    subset.to_csv(args.output, index=False, header=args.header)
