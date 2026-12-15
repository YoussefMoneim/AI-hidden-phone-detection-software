# Phone detection under occlusion | Final error analysis

**Youssef Abdelmoneim · Computer vision / YOLO11s**

## Decision

I closed the experiment after measuring the trade-off between missed phones and false alerts. No single confidence setting resolved both problems. Across 990 model–cutoff combinations, the best result with **zero alerts on the ten no-phone photos** was **9 of 40 phones matched**. That is a property of this sample and grid, not a guarantee of zero false alarms elsewhere.

I kept Real 1500 as the fixed-threshold F1 reference, Clean V2 as the reproducible training experiment and stock YOLO11s as a baseline. I would not use any of them to flag people automatically.

## 1. Where the models disagree

Each column below covers ten photos. The first four count correct locations. The last counts no-phone photos with one or more false detections. Lower is better in the last column only.

| Checkpoint | Desk | Partly covered | In hand | Edge only | No-phone alerts |
|---|---:|---:|---:|---:|---:|
| Real 1500 | 9 | 0 | 8 | 0 | 5 |
| Real + synthetic | 8 | 1 | 7 | 0 | 3 |
| Stock 11s | 10 | 5 | 7 | 0 | 10 |
| Clean V2 | 10 | 3 | 6 | 0 | 9 |
| Combined | 10 | 1 | 8 | 0 | 10 |
| Archive B | 9 | 0 | 10 | 0 | 10 |
| Stock v8n | 7 | 2 | 7 | 0 | 10 |
| Small real | 9 | 1 | 5 | 1 | 10 |
| Local B | 0 | 1 | 0 | 0 | 0 |
| Local A | 0 | 0 | 0 | 0 | 0 |

At the original cutoff, Clean V2 found four phones that Real 1500 missed: one on a desk and three partly covered. It missed two in-hand phones that Real 1500 found. Both models missed the same 19 phones. Clean V2 flagged all five no-phone scenes that triggered Real 1500 and four additional scenes.

**The edge-only cases were the hardest.** Nine of ten were missed by every checkpoint. Small real was the only model that matched the remaining one. The median labeled box covered 3.49% of the image in the edge group, compared with 13.83% on desks. This comparison cannot separate the effect of object size from occlusion, angle, background or labeling choices. It contains no test of fully invisible phones.

## 2. What counted as an error

Clean V2 matched 19 of 40 phones and missed 21. For each missed phone, I checked the saved predictions before applying the reporting cutoff. These categories are mutually exclusive, with a high-confidence but poorly placed box counted first.

| Clean V2 | Matched | Box above cutoff but insufficient overlap | Matching box only below cutoff, no box above | No matching candidate and no box above |
|---|---:|---:|---:|---:|
| Desk | 10 | 0 | 0 | 0 |
| Partly covered | 3 | 0 | 4 | 3 |
| In hand | 6 | 1 | 2 | 1 |
| Edge only | 0 | 1 | 4 | 5 |
| **Total** | **19** | **2** | **10** | **9** |

A “matching candidate” here means a retained phone box with IoU ≥ 0.50 in the private prediction log, which kept scores above 0.001 after suppression, up to 100 boxes per image. No matching candidate does not mean no model response before suppression.

**False boxes and false-alert photos differ.** Clean V2 produced 17 false boxes: 13 across nine no-phone scenes, two extra boxes on correctly matched images and two on images with insufficient overlap. An image with only a misplaced box contributes one false box and one missed phone.

**Two concrete examples.** On partly covered photo 01, Clean V2 placed a correct box at a confidence of about 0.79 while Real 1500 had no box above 0.25. On no-phone photos 07–10, Clean V2 repeatedly placed a box in nearly the same region, with confidence near 0.90. Pairwise overlap of those four boxes exceeded 0.88. Related shots may repeat the same error. The coordinates alone cannot tell us which object caused it.

## 3. Would a different threshold fix it?

I replayed each model at every hundredth from 0.01 through 0.99. The original 0.25 comparison stays fixed. Changing the cutoff after seeing these photos is exploratory, not a new test result.

| Clean V2 cutoff | Matches / 40 | False boxes | No-phone alerts / 10 | Covered / 10 | Edge / 10 |
|---:|---:|---:|---:|---:|---:|
| 0.10 | 23 | 28 | 9 | 4 | 1 |
| 0.25 | 19 | 17 | 9 | 3 | 0 |
| 0.50 | 16 | 11 | 7 | 2 | 0 |
| 0.80 | 5 | 6 | 5 | 0 | 0 |
| 0.91 | 1 | 0 | 0 | 0 | 0 |

Moving from 0.25 to 0.50 prevented alerts on two no-phone photos but lost three correct matches. Even at 0.80 the detector flagged five no-phone photos and found only five phones. At 0.91 it cleared all ten negatives but found only one phone. For Real 1500, moving from 0.25 to 0.80 still left the same five false-alert photos and reduced matches from 17 to 14. A confidence score is not a calibrated probability that an alert is correct.

## 4. Fixed comparison for all ten checkpoints

| Checkpoint | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Real 1500 | 17 | 7 | 23 | 70.8% | 42.5% | 53.1% |
| Real + synthetic | 16 | 7 | 24 | 69.6% | 40.0% | 50.8% |
| Stock 11s | 22 | 26 | 18 | 45.8% | 55.0% | 50.0% |
| Clean V2 | 19 | 17 | 21 | 52.8% | 47.5% | 50.0% |
| Combined | 19 | 23 | 21 | 45.2% | 47.5% | 46.3% |
| Archive B | 19 | 24 | 21 | 44.2% | 47.5% | 45.8% |
| Stock v8n | 16 | 16 | 24 | 50.0% | 40.0% | 44.4% |
| Small real | 16 | 35 | 24 | 31.4% | 40.0% | 35.2% |
| Local B | 1 | 1 | 39 | 50.0% | 2.5% | 4.8% |
| Local A | 0 | 0 | 40 | — | 0.0% | 0.0% |

Every model saw the same ordered 50 photographs, each with zero or one phone annotation. I used 640 × 640 letterboxed RGB inputs, CPU FP32, batch size one, two Torch threads, phone-class scores only, and non-maximum suppression at IoU 0.45. A prediction must score **strictly above 0.25** and overlap the reference box at IoU ≥ 0.50. Each phone earns at most one match. Other surviving boxes are false positives. Precision = TP / (TP + FP); recall = TP / (TP + FN); F1 = 2TP / (2TP + FP + FN). A dash indicates undefined precision.

These 50 photos are a **model-selection set** with ten photos per scenario, including related shots. They were not used to train Clean V2. Their mix is not a population sample. We cannot use small differences here to certify reliability, infer misconduct or estimate performance in a new room.

## 5. What the data audit changed

I found two exports with similar filenames but different annotations. One used a single placeholder rectangle for 499 images. In the chosen archive, 494 boxes matched the original hand-drawn LabelMe polygons and photo hashes. They are part of the 1,527, not an extra batch. I cannot establish exactly which export each historical model used.

Of 1,527 image–label pairs, 450 were designated negatives. I set aside six phone-named images with empty annotations and 234 likely repeats. I screened visually similar frames by perceptual hash and grayscale difference, and required nearly identical boxes for positive repeats. This is a heuristic, not a complete manual audit. The remaining **1,287** photos split by recording date:

| Partition | With phone | No phone | Total | Recording dates (2025) |
|---|---:|---:|---:|---|
| Train | 616 | 362 | 978 | July 31, August 2 and 10 |
| Validation | 259 | 50 | 309 | July 29 and August 6 |

The training negatives already included 187 calculator-named, 77 book-named and 28 laptop-named images. This makes “just add more negatives” an untested hypothesis. Validation positives all came from August 6 and negatives from July 29, so scene and class were confounded. The next experiment should control that difference rather than increase the photo count alone.

### Clean V2 training result

I fine-tuned stock YOLO11s on one Tesla T4 using Ultralytics 8.3.179, 640-pixel inputs, AdamW, initial learning rate 0.001, batch size 8, seed 42 and a 60-epoch cap. Early stopping selected epoch 42 and stopped at 54. Training box loss fell from 0.707 to 0.565 between those epochs while validation box loss rose from 1.054 to 1.182. This is consistent with late overfitting, not proof of a single cause.

The final validation pass on the selected checkpoint reported **81.7% precision, 69.1% recall, 77.2% mAP50 and 57.4% mAP50–95** on 309 images. Those are validation metrics from the training library. They are not the fixed-threshold results above. An earlier checkpoint’s 99.5% validation mAP50 is also not general accuracy. Dataset, training history and evaluation differ between runs; this was not a controlled ablation of data cleaning alone.

## 6. What I would do differently

1. **Design the split first.** Assign sessions, rooms, devices and backgrounds to separate partitions before shooting bursts. In each session, photograph a scene both with and without a phone. Keep each matched pair together and prevent a recording date from predicting the class.
2. **Write an occlusion policy before labeling.** Define visible-region versus inferred full-phone boxes and a minimum visible area. Review ambiguous edges with a second annotator. Report by visible fraction and box size separately.
3. **Test specific confusions.** Inspect the repeated false-alarm region, then vary object, angle and lighting independently. A controlled comparison of the original training mix against a targeted set would establish whether those additions helped.
4. **Separate calibration from evaluation.** Set an acceptable false-alert rate before choosing a cutoff. Tune on a separate calibration split, freeze the checkpoint and threshold, and evaluate once on unseen sessions. For video, measure false alerts per hour and missed events, not only per-frame scores.

These are proposals, not unfinished requirements for this version. No further training or photo collection was needed for this error analysis.

## Reproduction boundary

From the repository root, run `python3 evaluation/check.py` and `python3 evaluation/score.py`. The compact replay stores scenario, confidence above 0.01 and whether each retained box met IoU 0.50. It supports the full threshold grid and fixed table, but it cannot reconstruct raw coordinates, sub-0.01 candidates or training metrics. Those came from the private logs. The browser version in `docs/index.html` embeds the same compact records and requires no external libraries. No photos or checkpoints are needed to replay the scores.
