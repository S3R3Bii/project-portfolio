# Banking Intent Atlas | Which requests should go to a reviewer?

<a id="banking-intent-atlas"></a>

Test MiniLM as a routing aid while support staff keep control of the queue. On 3,080 BANKING77 requests, it suggested a label for 2,755 and sent 325 to review. Compared with a word-based classifier, MiniLM left **604 fewer requests for review** but accepted **42 more wrong labels**.

<a id="result-and-decision"></a>

## What gets through the filter?

A label describes the customer’s request, such as a question about a card delivery. At or above the cutoff, the model suggests its highest-scoring label. Below it, the request goes to a person without a suggestion.

| On the same 3,080 requests | TF-IDF | MiniLM |
| --- | ---: | ---: |
| Confidence cutoff | 0.88 | 0.66 |
| Labels accepted | 2,151 (69.8%) | 2,755 (89.4%) |
| Requests referred | 929 (30.2%) | 325 (10.6%) |
| Wrong labels accepted | 54 | 96 |
| Errors among accepted labels | 2.51% | 3.48% |
| 95% Wilson interval for that rate | 1.93%–3.26% | 2.86%–4.24% |

*Each column uses its own cutoff. MiniLM’s error rate is 96 divided by 2,755. The benchmark does not tell us how reviewers would resolve the other 325 requests.*

![Test error among accepted labels plotted against the percentage of requests labeled. The marked MiniLM cutoff covers more requests than TF-IDF and lets more mistakes through.](showcase/risk_coverage.webp)

*The dots mark choices fixed before testing. The curves show what other cutoffs would have done on these same requests. The dashed line marks an illustrative error target.*

## Why higher accuracy can leave more wrong labels

Before applying either cutoff, MiniLM’s first choice was correct on 2,825 requests (91.72%). TF-IDF got 2,672 right (86.75%). The difference was 4.97 percentage points, with a paired bootstrap 95% interval of 3.86 to 6.07 points. After referral, the models suggest labels for different sets of requests. The word-based model holds back more of its predictions.

TF-IDF weights individual words and word pairs. MiniLM represents a sentence with a vector learned during pretraining. Each feeds a logistic regression classifier trained on the same examples. The comparison covers both complete systems.

<a id="what-is-implemented"></a>

## How did MiniLM qualify at 0.66?

The [protocol](PROTOCOL.md) set a rule before testing. On a separate set of 1,492 requests, an eligible cutoff had to accept at least 200 labels and keep the upper end of the 95% Wilson error interval at or below 5%. The rule favored the greatest coverage. MiniLM qualified at 0.66 and covered 89.7% of that set, versus 67.7% for TF-IDF at 0.88. The [policy record](outputs/policy_lock.json) froze both cutoffs and the MiniLM choice. A support team would need to set its own tolerance.

<a id="important-limits"></a>

## A confident answer to the wrong question

Asked to explain photosynthesis to a child, MiniLM suggested `age_limit` with 77.0% confidence. It also treated a television remote reset as a forgotten passcode. Those were the two requests MiniLM accepted among [12 hand-written non-banking questions](outputs/ood_probes.json). TF-IDF accepted none. These examples expose a failure mode without estimating how often it occurs in a live queue.

Before a pilot, test a separate screen for unsupported requests on newly labeled messages. Track wrong suggestions, missed unsupported requests and staff review time together. If a wrong queue is costly, compare TF-IDF’s lower accepted error count against the extra workload. Keep account actions outside the pilot.

[Interactive case study](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/banking-intent-atlas/index.html) · [Seven-page report](showcase/Banking_Intent_Atlas.pdf) · [Text version](outputs/paper_text.md) · [Independent audit](outputs/independent_audit.json)

<a id="evidence-map"></a>

<details>
<summary>Training, uncertainty and the evidence files</summary>

The official English benchmark has 77 labels. The [text audit](outputs/data_audit.json) excluded 62 of 10,003 training rows, including 29 that matched test text after normalization. It removed conflicting training groups and kept one row per remaining fingerprint. This catches exact normalized matches, while paraphrases can remain.

The [split manifest](outputs/split_manifest.csv.gz) records 6,958 fitting, 1,491 calibration and 1,492 policy rows. Each classifier learned only from the fitting set. A separate temperature adjustment rescaled its confidence on the calibration set. MiniLM’s 384-dimensional encoder stayed frozen. See [training settings](outputs/training.json) and [implementation](pipeline.py).

The official test retained four repeated rows and one fingerprint with conflicting labels. A separate check on 3,075 unique, unambiguous requests gave MiniLM 91.74% accuracy. The [metrics](outputs/metrics.json) include calibration and the paired comparison using 2,000 resamples of the same query rows. The intervals condition on these fitted models and this benchmark. They omit retraining variability and hidden customer grouping. No customer, institution or time holdout was possible. Exposure to related text during pretraining remains unknown.

The [6,160 predictions](outputs/predictions.csv.gz) omit raw messages. [Compression receipts](outputs/compressed_evidence.json) identify the uncompressed files. See the [independent calculation](audit.py), [SQL checks](queries.sql) and [report builder](build_artifacts.py). The original release used a Node harness because desktop browser inspection was unavailable. Those checks do not establish accessibility conformance.

</details>

<a id="sources-attribution-and-authorship"></a>

<details>
<summary>Sources, licenses and assistance</summary>

- [Casanueva et al. (2020)](https://aclanthology.org/2020.nlp4convai-1.5/) and [PolyAI’s BANKING77](https://github.com/PolyAI-LDN/task-specific-datasets), CC BY 4.0, revision `57ec275d8078af65b7731c2a98be812d844a6d6b`. The examples, labels and derived results use this source with the filtering described above.
- [Sentence Transformers all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), Apache 2.0, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Weights are downloaded separately. [Source hashes](outputs/source_manifest.json) · [Download script](fetch_sources.py) · [Rights notice](NOTICE.md).
- [Guo et al. (2017)](https://proceedings.mlr.press/v70/guo17a.html) describe temperature scaling.

Third-party rights remain with their owners. The parent portfolio’s copyright terms cover original source and prose. No broader license is granted.

</details>

James N. Jean IV defined the portfolio objective. ChatGPT Codex substantially assisted design, implementation, execution, verification, writing and presentation. This independent study makes no claim of prior professional NLP tenure, deployment, savings or a new method.

<a id="reproduce-without-overwriting-evidence"></a>

## Check the saved decisions

From `projects/banking-intent-atlas`, use Node.js and Python 3.12. The first command checks the saved counts, threshold behavior and interface events. The second serves the explorer at `http://127.0.0.1:8000/`. It replays saved predictions without calling a model.

```sh
node test_ui.mjs
python -m http.server 8000 --bind 127.0.0.1 --directory showcase
```

<details>
<summary>Refit on CPU and classify a new request</summary>

In the same directory, create a Python 3.12 environment with `python -m venv .venv` and activate it. Use a new output path. Internet access is needed for the pinned dataset and model downloads (roughly 90 MB). No paid service or key is needed.

```sh
python -m pip install -r requirements.txt
python reproduce.py --output ../banking-intent-reproduction
cd ../banking-intent-reproduction
python pipeline.py predict --text "My card has not arrived yet"
```

The [reproduction helper](reproduce.py) copies the protocol and scripts, downloads inputs, fits both classifiers, selects the policy, scores the test, audits results and builds artifacts in the new directory. It emits uncompressed CSVs. The final command returns candidate labels, probabilities and a referral decision. Compare [package versions](outputs/environment.json) and input hashes if results differ across machines. The original stages ran separately. The release review did not repeat a full fit through the wrapper.

</details>
