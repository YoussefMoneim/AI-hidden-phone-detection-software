"""Replay stored detections. Each positive frame has exactly one annotated phone."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = ('desk', 'covered', 'hand', 'edge')


def load():
    data = json.loads((ROOT / 'detections.json').read_text())
    for cases in data.values():
        assert [g for g, _ in cases] == [g for g in (*GROUPS, 'negative') for _ in range(10)]
        for group, boxes in cases:
            assert all(.01 < c <= 1 and isinstance(ok, bool) and
                       not (ok and group == 'negative') for c, ok in boxes)
    return data


def score(cases, cutoff):
    if not .01 <= cutoff <= 1:
        raise ValueError('The compact replay retains only scores above 0.01')
    tp = fp = alerts = misplaced = silent = 0
    hits = dict.fromkeys(GROUPS, 0)
    for group, boxes in cases:
        active = [ok for c, ok in boxes if c > cutoff]
        hit = int(any(active))
        tp += hit
        fp += len(active) - hit
        if group == 'negative':
            alerts += bool(active)
        elif hit:
            hits[group] += 1
        elif active:
            misplaced += 1
        else:
            silent += 1
    fn = silent + misplaced
    return dict(TP=tp, FP=fp, FN=fn, alerts=alerts, mislocalized=misplaced, silent=silent,
                precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn) if tp+fn else None,
                F1=2*tp/(2*tp+fp+fn) if tp+fp+fn else None, **hits)


if __name__ == '__main__':
    table = [dict(model=name, cutoff=i/100, **score(cases, i/100))
             for name, cases in load().items() for i in range(1, 100)]
    with (ROOT / 'thresholds.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=table[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    print('Wrote', len(table), 'model / cutoff pairs.')
