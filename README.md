# Graphic Names

Can the pictures returned by a first-name search tell us something that the spelling alone misses? We tested this with 1,500 names drawn from Indian state-election candidate records. For each name, we have the candidate record's F or M label and the tags that Clarifai assigned to Google Images results in 2016.

## What did the images add?

The spelling model looks at the letters in a name. For *Kiran*, for example, it uses patterns such as `ki`, `ira`, and the ending `an`. It learns which patterns tend to occur in names labeled F or M. The image model uses the difference between the share of tagged search results containing a word such as “woman” or “girl” and the share containing a word such as “man” or “boy.” The combined model gets both clues.

We tested all three models out of sample by name. In each of five rounds, we trained on 1,200 distinct names and predicted the labels of the other 300. Even the vocabulary of letter patterns came from the training names. Each of the 1,500 spellings was held out exactly once, and all three models predicted the same names in each round. All three used logistic regression. [Validation code](validate/replicate.py)

| Evidence used | F labels matched (of 750) | M labels matched (of 750) | Total matched (of 1,500) |
| --- | ---: | ---: | ---: |
| Spelling | 572 | 570 | 1,142 (76.1%) |
| Image tags | 554 | 618 | 1,172 (78.1%) |
| Spelling and image tags | 584 | 624 | 1,208 (80.5%) |

Adding image tags corrected 185 of the spelling model’s errors and introduced 119, for **66 more matches, or 4.4 percentage points**. That measures what the archived tags added to this particular spelling model. An independent sample of names would let us test whether the gain carries over.

The labels come from candidate records. A spelling can occur with either label. For example, the benchmark assigns KIRAN one M label, while the underlying state-election data contain 36 F and 32 M candidate appearances beginning with KIRAN. Search results can also include the same person repeatedly or people from another country. [Candidate data and label construction](https://github.com/in-rolls/indian_politician_bios)

## What the archive contains

- [Search results](validate/output-img-%281000%2B1000%29.csv.bz2) contain 746,191 rows for 1,995 names with at least one result. Each row records the query name, reference label, image URL, and rank. The archive stores the addresses of the photographs. The two PNG files in the repository are word-cloud plots.
- The three compressed tag files contain the URLs considered for 1,500 selected names. Among them are 102,441 successful responses with Clarifai’s original tags and scores. The file names give the number of names and target number of directional image predictions per name. [750 × 50](validate/output-img-tag-750x50.csv.bz2) · [500 × 75](validate/output-img-tag-500x75.csv.bz2) · [250 × 100](validate/output-img-tag-250x100.csv.bz2)
- The historical collection scripts show how the authors retrieved face-filtered Google Images results with PhantomJS and sent image URLs to Clarifai. The original photographs would be needed to try a new image tagger on exactly the same pictures. [Search script](scripts/google_image_search/) · [Tagging script](scripts/get_clarifai_tags/)

## Reproduce the results

The original 2016 rule counts successful images tagged with woman, women, or girl, and those tagged with man, men, or boy, using the text patterns in the original R code. An image can count on both sides. The rule returns F when the first count is higher and M otherwise. It matches 507 of the 750 F labels and 647 of the 750 M labels, or **1,154 of 1,500 (76.9%)**. The newer image-only result above fits a cutoff on the training names in each split. [Original validation and word clouds](validate/valid.md)

Run the historical check from the repository root with Python 3 and its standard library. It reads the compressed files directly and checks all four cells of the original table.

```sh
python3 validate/replicate.py
```

To reproduce the spelling comparison, install the analysis dependency in a Python 3.13 environment and run the same script with the comparison enabled. After installation both analyses run offline.

```sh
python3 -m pip install -r validate/requirements.txt
python3 validate/replicate.py --compare
```

### License

Released under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [appeler/namesexdata](https://github.com/appeler/namesexdata) — Data on international first names and sex of people with that name
- [appeler/naampy](https://github.com/appeler/naampy) — Estimate gender patterns in Indian first names from electoral rolls, with calibrated scores for aggregate research
- [appeler/ethnicolor](https://github.com/appeler/ethnicolor) — Race and Ethnicity based on name using data from census, voter reg. files, etc.
- [appeler/outkast](https://github.com/appeler/outkast) — Look up SC, ST and other caste-group shares for Indian surnames from the 2011 SECC, with disclosure limits
- [appeler/instate](https://github.com/appeler/instate) — Estimate the Indian state and language composition associated with a surname, from electoral rolls

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->
