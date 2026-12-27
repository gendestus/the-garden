import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from four_ticks import Trace
from island_policy import initialize
from partners_study import WORDS, publish, replay, score, select
from wild_study import replay as previous


class PartnerTests(unittest.TestCase):
    def test_accounting(self):
        ledger = [[1,0,[1,2,3]],[2,4,[2,4]],[2,5,[1]],[3,6,[5,6]]]
        self.assertEqual(score(ledger,1,2,1),[1,2,0,0,1,1,3])
        self.assertEqual(score(ledger,1,2,3),[1,4,1,1,2,2,8])

    def test_wild_replay_and_publication(self):
        rows = []
        for i in range(3):
            w = Trace(3405,i,322,{3405:initialize(3405)['x']})
            w.start = 1
            event = select(w,7)
            self.assertIsNotNone(event)
            paths = {}
            for word in WORDS:
                ledger = replay(w,word)
                paths[str(word)] = ledger
                shared = [[t,s] for t,s,ids in ledger if w.sender in ids and w.receiver in ids]
                self.assertEqual(shared,previous(w,word)['meals'])
            rows.append(dict(index=i,event=event,paths=paths))
        with TemporaryDirectory() as tmp, patch('partners_study.COUNT',3):
            publish(Path(tmp),{3405:rows})
            self.assertIn('G003-O',Path(tmp,'Partners.md').read_text())
            self.assertEqual(len(Path(tmp,'estimates.csv').read_text().splitlines()),106)
