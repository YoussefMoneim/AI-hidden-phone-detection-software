# Phone detection under occlusion

**[Open the interactive comparison](https://youssefmoneim.github.io/AI-hidden-phone-detection-software/)** · [Error analysis and future work](evaluation/REPORT.md) · [Scoring code](evaluation/score.py) · [All 990 threshold results](evaluation/thresholds.csv)

I wanted to know how much of a phone needs to be visible before a detector can reliably locate it. I tested ten YOLO checkpoints on the same 50 photos. My retrained model found **10 of 10 phones on desks, 3 of 10 partly covered phones, and none of the 10 edge-only examples**. It also flagged 9 of 10 photos without a phone.

**Decision:** I finished this as a computer vision evaluation project. The results do not justify automated proctoring or disciplinary decisions. A detection cannot establish intent or misconduct.

## Try the comparison

[Launch the demo](https://youssefmoneim.github.io/AI-hidden-phone-detection-software/) or download [the standalone HTML file](docs/index.html) to run it offline. Select two checkpoints, then move the confidence slider. Each position represents the same photo in both panels. Try **0.50** and watch what happens to both missed phones and false alerts.

The page recalculates scores from saved predictions. It runs offline without a camera, account, model download or API key. It is not live inference.

## What I built and tested

- Collected and annotated phone photographs. Audited an archive of 1,527 image–label pairs, including 494 boxes I verified against the original LabelMe polygons. Detected an alternate export containing repeated placeholder labels and excluded it.
- Separated recording dates, screened for duplicates and quarantined ambiguous labels. Fine-tuned YOLO11s in PyTorch on a Kaggle T4 using 978 training and 309 validation photos. Early stopping retained epoch 42 of 54.
- Compared ten checkpoints on 40 phone photos and 10 no-phone photos kept out of retraining. I fixed the input size, suppression and scoring rules before the comparison, then replayed the same detections at 99 confidence cutoffs per model.

### Original comparison · confidence > 0.25, IoU ≥ 0.50

| Checkpoint | Phones matched / 40 | False boxes | No-phone photos flagged / 10 | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Real 1500 · prior custom | 17 | 7 | 5 | 70.8% | 42.5% | **53.1%** |
| Real + synthetic · prior custom | 16 | 7 | 3 | 69.6% | 40.0% | 50.8% |
| Stock YOLO11s | 22 | 26 | 10 | 45.8% | 55.0% | 50.0% |
| Clean V2 · retrained YOLO11s | 19 | 17 | 9 | 52.8% | 47.5% | 50.0% |

Real 1500 had the highest F1 on this small comparison. Stock YOLO11s found more phones. Clean V2 improved on partly covered phones relative to Real 1500 but made more false detections. These observations do not establish a winner in other environments.

**What I would change:** collect matched scenes with and without phones, standardize annotations of partly visible objects, and use separate sessions for calibration and final testing. The [report](evaluation/REPORT.md) explains why collecting more of the same photos was not the next step.

## Reproduce the scoring

From the repository root, with Python 3.10+ and no extra packages:

```sh
python3 evaluation/check.py
python3 evaluation/score.py
```

The second command regenerates `evaluation/thresholds.csv` from the compact scores in `evaluation/detections.json`. The release omits photos, box coordinates and model weights. It reproduces threshold scoring, not training or inference.

## Scope of the original prototype

The original application code in `src/`, `templates/` and `scripts/` explored camera processing, a FastAPI backend and dashboard workflows. The comparison evaluates single-image detection, not the full application or its compliance, latency or readiness for use. Earlier launch and performance notes are historical. A previous 99.5% mAP50 was a training-run validation metric, **not** real-world accuracy. This evaluation supersedes those performance claims.

[License](LICENSE)
