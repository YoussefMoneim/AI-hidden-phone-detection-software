import unittest
import json
import re
from pathlib import Path
from score import load, score


class Scoring(unittest.TestCase):
    def test_strict_cutoff_and_single_match(self):
        cases = [['desk', [[.25, True], [.30, False], [.85, True], [.55, True]]],
                 ['edge', [[.25, True]]], ['negative', [[.7, False], [.8, False]]],
                 ['hand', [[.4, False]]]]
        row = score(cases, .25)
        self.assertEqual((row['TP'], row['FP'], row['FN']), (1, 5, 2))
        self.assertEqual((row['alerts'], row['mislocalized'], row['silent']), (1, 1, 1))

    def test_report_matches_scoring_data(self):
        html = (Path(__file__).resolve().parents[1] / 'docs/index.html').read_text()
        block = re.search(r'<script id="evidence"[^>]*>(.*?)</script>', html, re.S)
        if block is None:
            self.fail('Missing embedded replay data')
        self.assertEqual(json.loads(block.group(1)), load())

    def test_outcomes(self):
        records = load()
        x = score(records['Clean V2'], .25)
        self.assertEqual((x['silent'], x['mislocalized'], x['covered'], x['edge']), (19, 2, 3, 0))
        y = score(records['Clean V2'], .50)
        self.assertEqual((y['TP'], y['FP'], y['alerts']), (16, 11, 7))
        self.assertEqual(score(records['Stock v8n'], .25)['F1'], 32 / 72)
        with self.assertRaises(ValueError):
            score(records['Real 1500'], 0)

    def test_fixed_reference(self):
        records = load()
        self.assertEqual(len(records), 10)
        for name, counts in [('Clean V2', (19, 17, 9)), ('Real 1500', (17, 7, 5)),
                             ('Stock 11s', (22, 26, 10))]:
            row = score(records[name], .25)
            self.assertEqual((row['TP'], row['FP'], row['alerts']), counts)
        for rows in records.values():
            grid = [score(rows, i / 100) for i in range(1, 100)]
            for metric in ('TP', 'FP', 'alerts'):
                self.assertTrue(all(a[metric] >= b[metric] for a, b in zip(grid, grid[1:])))


if __name__ == '__main__':
    unittest.main()