import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from audience_study import ARMS, edit, encounter, publish, scores
from island_policy import initialize
from quiet_study import encounter as old


class AudienceTests(unittest.TestCase):
    def test_targeting(self):
        inbox = np.array([0,7,7,7,3])
        src = [-1,0,0,4,0]
        expected = {'unchanged':[7,7],'listener':[3,7],'others':[7,3],
                    'everyone':[3,3],'mute':[0,7]}
        for arm in ARMS:
            result = edit(inbox,src,0,1,arm)
            self.assertEqual(result.tolist(),[0,*expected[arm],7,3])
        self.assertEqual(inbox.tolist(),[0,7,7,7,3])

    def test_windows(self):
        self.assertEqual(scores(dict(meals=[[2,0],[4,1],[9,3]],action=5)),[1,2,2,3,0,1])

    def test_replay_and_publication(self):
        weights = {3405:initialize(3405)['x']}
        rows = []
        for i in range(4):
            args = (3405,i,302,weights)
            row = encounter(*args)
            rows.append(row)
            baseline = old(*args)
            self.assertEqual(row['event'],baseline['event'])
            if row['event']:
                self.assertEqual(row['paths']['unchanged']['meals'],baseline['paths'][0])
                if row['event'][3] not in row['recipients']:
                    self.assertEqual(row['paths']['listener'],row['paths']['unchanged'])
        with TemporaryDirectory() as tmp, patch('audience_study.COUNT',4):
            publish(Path(tmp),{3405:rows})
            self.assertIn('G003-M',Path(tmp,'Audience.md').read_text())
            self.assertTrue(Path(tmp,'field-note-27.md').is_file())
