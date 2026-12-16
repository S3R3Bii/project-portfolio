# Banking Intent Atlas | When should support review a request?

James N. Jean IV   /   Independent study   /   November 13, 2026   /   Substantial ChatGPT Codex assistance

Test MiniLM as a second opinion for support agents. On 3,080 banking requests, it sent **604 fewer requests** to manual review than a word-based classifier. It also let **42 more wrong labels** through. A wrong queue can mean another transfer for the customer.

Each model picks the most likely reason for contact. If its confidence meets its own cutoff, it suggests that label. Otherwise, it asks a person to classify the request. Both cutoffs were fixed before testing.

| Official BANKING77 test [1] | TF-IDF | MiniLM |
|---|---|---|
| Confidence cutoff | 0.88 | 0.66 |
| Requests given a label | 2,151 (69.8%) | 2,755 (89.4%) |
| Sent to a person | 929 (30.2%) | 325 (10.6%) |
| Wrong among labeled | 54 (2.51%) | 96 (3.48%) |
| 95% Wilson interval for that error rate | 1.93% to 3.26% | 2.86% to 4.24% |

MiniLM made 96 mistakes among 2,755 suggestions. The 325 referrals are outside that denominator. The study never observed how a human would resolve them.

![Figure 1. Each dot marks a cutoff chosen on separate data. The curves show other possible trade-offs on this test. The dashed line marks the study's illustrative error target.](../showcase/risk_coverage.webp)

**Keep agents in control.** MiniLM even accepted a question about photosynthesis. Test a separate screen for requests outside banking before relying on any suggested route.

## Which requests entered the test?

BANKING77 contains English online-banking questions with 77 possible reasons for contact. A row is one labeled request. The data cannot tell us whether two requests came from the same person or how far apart they occurred. [1]

![Figure 2. The three lower groups come from the eligible training rows. All official test requests stayed separate. Only their text fingerprints were used to check overlap before scoring.](../showcase/data_flow.webp)

### Remove matching training text before fitting

The text audit excluded 62 of 10,003 training rows. Of these, 29 matched official test text. The filter also dropped groups with conflicting training labels and kept the first copy of other duplicates.

For each fingerprint, the code standardized Unicode text with NFKC, folded letter case and kept only letters and digits. This catches differences such as punctuation. A paraphrase can still look like a new request.

### Keep each decision on a separate set of examples

The split preserved the mix of labels using seed 1729. Of 9,941 eligible requests, 6,958 trained the classifiers, 1,491 calibrated confidence and 1,492 determined when to refer. No fingerprint crossed partitions or appeared in both training and test.

### Check whether repeated test questions matter

The official test included 4 repeated rows and one fingerprint with conflicting labels. A later check removed conflicting groups and kept one copy of other texts. MiniLM got 2,821 of 3,075 correct (91.74%), close to 91.72% on the full test. This check did not change the policy.

## MiniLM chose the right label more often

With a label required for every request, MiniLM got 2,825 right and TF-IDF got 2,672 right. The gap was **4.97 percentage points**. This comparison includes the requests that either model would later refer.

![Figure 3. First-choice accuracy on all 3,080 requests. The reference always predicts the most common training label. Short lines at the ends of the two classifier bars mark 95% Wilson intervals.](../showcase/model_comparison.webp)

| Classifier | Correct | Accuracy | Macro F1 | Top three | Log loss |
|---|---|---|---|---|---|
| TF-IDF | 2,672 | 86.75% | 0.8677 | 96.27% | 0.4666 |
| MiniLM | 2,825 | 91.72% | 0.9172 | 97.99% | 0.2910 |

Macro F1 averages each label's balance of precision and recall, giving every label equal weight. Top three counts requests whose correct label appeared in the first three guesses. Log loss penalizes confident errors. Lower is better.

Resampling the same request rows for both models 2,000 times gave a paired 95% interval of **3.86 to 6.07 points** for MiniLM's advantage. It describes these fitted models and omits changes from retraining, customer clustering or future shifts in demand.

### What changed between classifiers?

**TF-IDF** weights words and pairs of words by their frequency within and across requests. The vocabulary came from the fitting set alone. The model kept negations, used logarithmic term counts and required a term to appear in at least two requests, with a 30,000-feature cap.

**MiniLM** encodes the whole sentence into 384 numbers. The pretrained encoder stayed fixed. The ONNX implementation averages token vectors excluding padding and limits text to 256 wordpieces. Both pipelines normalize their vectors to unit length. [2]

## How did 0.66 become the cutoff?

The rule favored the cutoff that labeled the most requests on a separate set of 1,492 examples while allowing for uncertainty about errors. No official test outcome entered the choice.

First, each model used 1,491 different examples to fit one number called a temperature. Dividing its scores by that number changes confidence while preserving the order of the labels. The fit minimized log loss. [3]

The next step tested cutoffs from 0.00 to 0.99 in steps of 0.01. To qualify, at least 200 requests had to receive a label and the upper end of the two-sided 95% Wilson interval for errors among those labels had to stay at or below 5%.

| Before test scoring | TF-IDF | MiniLM |
|---|---|---|
| Fitted temperature | 0.5139 | 0.6095 |
| Selected cutoff | 0.88 | 0.66 |
| Policy requests labeled | 1,010 (67.7%) | 1,338 (89.7%) |
| Wrong labels on policy set | 36 | 49 |
| Upper limit of error interval | 4.90% | 4.81% |

Within a model, the rule picked the greatest qualifying coverage, breaking ties with the higher cutoff. Between models it favored greater coverage, then macro F1. MiniLM won on coverage. The 5% target was illustrative. Selecting from many cutoffs cannot guarantee that rate on new requests.

![Figure 4. Each point compares mean confidence and observed accuracy within one of ten equal-width test bins. Few examples can make a bin unstable. The count-weighted mean absolute gap was 0.0143 for TF-IDF and 0.0129 for MiniLM. These averages can hide individual mistakes.](../showcase/reliability.webp)

## A confident label for photosynthesis

The classifier must choose from banking labels. Its highest probability can be large even when none of those labels fits. MiniLM accepted these two questions from a set of 12 hand-written challenges.

| Non-banking question | Suggested label | Confidence |
|---|---|---|
| How do I reset my television remote? | passcode forgotten | 75.0% |
| Explain photosynthesis to a child. | age limit | 77.0% |

Both scores exceeded MiniLM's 0.66 cutoff. TF-IDF referred all 12 questions. The prompts were chosen before evaluation to look for failures. They cannot tell a supervisor how often non-banking requests arrive or how often either system will accept them.

### An in-scope question can still reach the wrong queue

![Figure 5. Each row runs from the benchmark label to MiniLM's first choice. Counts cover all 3,080 test requests before referral. These six pairs include errors a referral might catch.](../showcase/confusion_pairs.webp)

Six questions about declined transfers were classified as declined card payments. Five about card arrival were classified as requests for a delivery estimate. An agent would need to read the request to distinguish these cases.

**Proposed check.** Show the agent the leading alternatives and let the agent override the suggestion. Separately test whether a screen for unsupported requests catches questions like the two above. Neither control has been evaluated here.

## Trace a decision back to the saved rows

Start in projects/banking-intent-atlas in the [portfolio repository](https://github.com/S3R3Bii/project-portfolio/tree/main/projects/banking-intent-atlas). The public files include two predictions per test request. Their row identifiers let a reviewer compare both models on exactly the same questions.

### Check the release without retraining

```sh
node test_ui.mjs
python -m http.server 8000 --bind 127.0.0.1 --directory showcase
```

Node checks counts and interface events. The second command serves the explorer at http://127.0.0.1:8000/. It replays saved decisions and selected licensed examples.

| Evidence in outputs/ | What the record establishes |
|---|---|
| split_manifest.csv.gz | Row identity, partition and normalized fingerprint for each retained request. |
| predictions.csv.gz | 6,160 model and request pairs with labels, confidence and referral flags. No message text. |
| policy_lock.json and metrics.json | The model and cutoffs were locked before test scoring. The paired comparison uses bootstrap seed 1730. |
| independent_audit.json | All 35 checks passed, including joins to the test rows, F1 and interval calculations, and source hashes. |

The audit uses separate Python and SQLite checks. At cutoff 0 both models accept all 3,080 test requests. At 1.01 both accept none. The file compressed_evidence.json records hashes of the original CSVs.

### Refit both models in a new directory

Activate Python 3.12 and choose a new output folder. The helper downloads public inputs, fits on CPU, scores, audits and builds reports. The last command classifies text locally. No paid inference service is needed.

```sh
python -m pip install -r requirements.txt
python reproduce.py --output ../banking-intent-reproduction
cd ../banking-intent-reproduction
python pipeline.py predict --text "My card has not arrived yet"
```

Both classifiers used L2 logistic regression with C = 4, the lbfgs solver and a 1,000-iteration cap. TF-IDF took 41 iterations and MiniLM took 40. The fixed penalty can act differently across feature sets.

The original run reported 13,021 vectors in 22.5 seconds with four CPU threads and no rows at the token limit. The public files omit that timing log. Treat this as a single reported run. The release review checked the stages separately without a second full run of the wrapper.

## What would justify a routing pilot?

With MiniLM, 325 requests went to review, compared with 929 for TF-IDF. A shorter queue would help only if the extra work from incorrect routes stayed manageable. The benchmark records neither staff time nor rerouting costs.

### Proposed pilot with an agent confirming each route

**Define the boundary first.** Agree which requests belong in each queue and which should be marked unsupported. Record the maximum tolerable error rate and available review capacity before seeing results.

**Collect new evidence.** With permission, sample a later period or a different institution. Have staff label requests independently of the suggestions. Compare the two fixed policies and a separate screen for unsupported requests on those same messages.

**Decide what would change the recommendation.** Track wrong labels among suggestions, unsupported requests that pass the screen and time spent reviewing or rerouting requests. If a reduction in review work comes at an unacceptable cost in wrong routes, retain human classification.

### Where the benchmark stops

No timestamps, customer groups or institution identifiers support a test across time or customers. Exposure to related text during pretraining cannot be excluded. Other languages, changing queues, adversarial messages, live privacy safeguards and deployment costs remain untested. The study supports no automated banking action or claim of realized savings.

### Sources and credits

[1] Casanueva et al. (2020). [Efficient Intent Detection with Dual Sentence Encoders](https://aclanthology.org/2020.nlp4convai-1.5/). [PolyAI BANKING77](https://github.com/PolyAI-LDN/task-specific-datasets), CC BY 4.0. The examples, original labels and derived results use this source. Page 2 documents training exclusions. The authors have not endorsed the study.

[2] Sentence Transformers. [all-MiniLM-L6-v2 model card and ONNX weights](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), Apache 2.0. Model weights are downloaded separately. The source manifest records dataset and model revisions and SHA-256 hashes.

[3] Guo, Pleiss, Sun and Weinberger (2017). [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html). ICML. The calibration step follows the paper's temperature scaling approach.

James N. Jean IV defined the portfolio objective. ChatGPT Codex substantially assisted protocol design, implementation, execution, verification, writing and presentation. This independent portfolio study makes no claim of professional NLP tenure or a new method. Original work follows the portfolio's copyright terms. Third-party rights remain with their owners.
