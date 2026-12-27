from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from four_ticks import Trace
from island_policy import initialize
from wild_study import COHORTS, WORDS, publish, replay, scores, select


class WildTests(unittest.TestCase):
    def test_selection_and_natural_replay(self):
        weights = {3405:initialize(3405)['x']}
        rows = []
        for i in range(6):
            word = COHORTS[i%3]
            w = Trace(3405,i,312,weights)
            w.start = 1
            event = select(w,word)
            self.assertIsNotNone(event)
            self.assertEqual(w.last_frame['source'][w.receiver],w.sender)
            self.assertEqual(w.w.inbox[0,w.receiver],word)
            paths = {str(k):replay(w,k) for k in WORDS}
            rows.append(dict(index=i,cohort=word,event=event,paths=paths))
            natural = []
            for tick in range(1,33):
                w.advance()
                won = w.last_frame['won']
                if won[w.sender]>=0 and won[w.sender]==won[w.receiver]:
                    natural.append([tick,won[w.sender]])
            self.assertEqual(paths[str(word)]['meals'],natural)
        with TemporaryDirectory() as tmp, patch('wild_study.COUNT',6):
            publish(Path(tmp),{3405:rows})
            self.assertIn('G003-N',Path(tmp,'Wild.md').read_text())
            self.assertEqual(len(Path(tmp,'estimates.csv').read_text().splitlines()),145)

    def test_windows(self):
        self.assertEqual(scores(dict(action=4,meals=[[1,1],[2,3],[8,0],[32,2]])),
                         [1,2,3,4,1,1,0,0])
