"""Reproduce the historical table and compare image evidence with spelling."""

import argparse
import bz2
import csv
import re
from collections import Counter
from pathlib import Path

ARCHIVES = ("750x50", "500x75", "250x100")
F_TAG = re.compile(r"\bwoman\b|girl|\bwomen\b")
M_TAG = re.compile(r"\bman\b|boy|\bmen\b")


def read_names():
    labels = {}
    tagged = Counter()
    margin = Counter()
    for arm in ARCHIVES:
        path = Path(__file__).with_name(f"output-img-tag-{arm}.csv.bz2")
        # Some historical URLs contain bytes outside UTF-8.
        with bz2.open(
            path, "rt", errors="surrogateescape", newline="", encoding="utf-8"
        ) as stream:
            for row in csv.DictReader(stream):
                name, label = row["name"], row["gender"]
                if (
                    label not in {"F", "M"}
                    or labels.setdefault(name, label) != label
                ):
                    raise ValueError(
                        f"Inconsistent historical label for {name}"
                    )
                if row["clarifai_status"] == "OK":
                    tagged[name] += 1
                    text = row["tags"]
                    margin[name] += int(bool(F_TAG.search(text))) - int(
                        bool(M_TAG.search(text))
                    )
    if labels.keys() != tagged.keys():
        raise ValueError("A benchmark name has no successful image tags")
    names = sorted(labels)
    return (
        names,
        [labels[n] for n in names],
        [margin[n] / tagged[n] for n in names],
    )


def compare(names, labels, margins):
    import numpy as np
    from scipy.sparse import hstack
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss
    from sklearn.model_selection import StratifiedKFold

    names = np.array([f"^{name}$" for name in names])
    target = np.array(labels) == "F"
    images = np.array(margins).reshape(-1, 1)
    splits = StratifiedKFold(n_splits=5, shuffle=True, random_state=2016)
    predictions = {
        k: np.full(len(names), np.nan) for k in ("Spelling", "Images", "Both")
    }
    for train, test in splits.split(names, target):
        letters = TfidfVectorizer(analyzer="char", ngram_range=(1, 3))
        train_text = letters.fit_transform(names[train])
        test_text = letters.transform(names[test])
        features = {
            "Spelling": (train_text, test_text),
            "Images": (images[train], images[test]),
            "Both": (
                hstack((train_text, images[train])),
                hstack((test_text, images[test])),
            ),
        }
        for key, (training, testing) in features.items():
            model = LogisticRegression(C=1, max_iter=1000).fit(
                training, target[train]
            )
            predictions[key][test] = model.predict_proba(testing)[:, 1]

    print(
        "Held-out names       Correct    F matches    M matches    Brier score"
    )
    expected_matches = {
        "Spelling": (572, 570),
        "Images": (554, 618),
        "Both": (584, 624),
    }
    for key, probabilities in predictions.items():
        classified = probabilities > 0.5
        correct = classified == target
        f_matches, m_matches = sum(correct & target), sum(correct & ~target)
        if (f_matches, m_matches) != expected_matches[key]:
            raise SystemExit(
                f"{key} counts differ from the reported comparison."
            )
        brier = brier_score_loss(target, probabilities)
        print(
            f"{key:18} {correct.sum():6} {f_matches:12} "
            f"{m_matches:12} {brier:14.3f}"
        )
    spelling = (predictions["Spelling"] > 0.5) == target
    combined = (predictions["Both"] > 0.5) == target
    print(
        f"Adding images corrected {sum(combined & ~spelling)} spelling errors "
        f"and introduced {sum(spelling & ~combined)}."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare",
        action="store_true",
        help="also run the spelling comparison",
    )
    args = parser.parse_args()
    names, labels, margins = read_names()
    observed = Counter(
        (label, "F" if margin > 0 else "M")
        for label, margin in zip(labels, margins)
    )
    print("Reference    Returned F    Returned M")
    for label in ("F", "M"):
        print(f"{label:9} {observed[label, 'F']:12} {observed[label, 'M']:13}")
    expected = {
        ("F", "F"): 507,
        ("F", "M"): 243,
        ("M", "F"): 103,
        ("M", "M"): 647,
    }
    if observed != expected:
        raise SystemExit("Counts differ from the published validation table.")
    if args.compare:
        compare(names, labels, margins)


if __name__ == "__main__":
    main()
