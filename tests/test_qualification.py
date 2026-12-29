import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from garden_agency import qualification as q
from garden_agency.batch import Batch, N, initial, draws


def synthetic():
    return {arm: [dict(seed=98000+i, final=int(i<58), late_deaths=1,
                       late_descendant_births=1, late_cap_denied=0, late_full_ticks=0,
                       late_peak=62, late=50 if arm=="script" else 45, q3=40, q4=38)
                  for i in range(64)] for arm in q.ARMS}


class Qualification(unittest.TestCase):
    def test_thresholds(self):
        self.assertTrue(q.assess(synthetic(),98000)["passed"])
        for arm, key, value, check in [
            ("linear","final",0,"linear_survival"),
            ("linear","late",44,"linear_occupancy"),
            ("script","final",0,"script_survival"),
            ("script","late_deaths",0,"script_replacement"),
            ("script","late_descendant_births",0,"script_replacement"),
            ("script","late_cap_denied",1,"script_capacity"),
            ("script","q4",37,"script_stability")]:
            rows = synthetic()
            rows[arm][0][key] = value
            self.assertFalse(q.assess(rows,98000)["checks"][check])
        rows = synthetic()
        for row in rows["script"]:
            row["late"] = 40
        self.assertTrue(q.assess(rows,98000)["passed"])
        rows["script"][0]["late"] = 39
        self.assertFalse(q.assess(rows,98000)["checks"]["script_floor"])
        rows["linear"].reverse()
        with self.assertRaises(ValueError):
            q.assess(rows,98000)

    def test_priorities(self):
        state = initial([98110], springs=64)
        self.assertEqual(state["spring"].sum(),64)
        state["genes"][:,:64] = q.genome()
        state["pos"][0,:64] = np.arange(64)+400
        state["pos"][0,0] = 33
        state["spring"].fill(False)
        state["spring"][0,65] = True
        state["ground"].fill(0)
        state["ground"][0,[33,34]] = 1
        b = Batch(state)
        coin = np.full((1,N), .5)
        def both(expected):
            self.assertEqual(q.breeder(b,coin)[0,0],expected)
            self.assertEqual(b.policy(coin,*b.cells())[0,0],expected)
        both(9)
        state["energy"][0,0] = 31
        both(3)
        state["pack"][0,0] = 0
        both(1)
        state["ground"][0,33] = 0
        both(7)
        state["ground"].fill(0)
        both(4)
        state["pos"][0,1:5] = [65,34,1,32]
        both(0)

    def test_cap_vs_lost_cell(self):
        for count in (95,96):
            s = initial([98120],springs=64)
            s["pos"][:] = np.arange(N)
            s["pos"][0,1] = 100
            s["energy"][0,:count] = 32
            b = Batch(s)
            forced = np.zeros((1,N),dtype=int)
            forced[0,[0,2]] = [9,15]
            b.step(draws([98120],0),forced)
            self.assertEqual(int(b.cap_denied.sum()),count==96)
            self.assertEqual(int(b.births.sum()),count==95)

    def test_lineage_and_chunking(self):
        for arm in q.ARMS:
            def run(seeds):
                return q.simulate((seeds,arm,64))
            rows = run([98130,98131])
            self.assertEqual(rows,run([98130])+run([98131]))
            for row in rows:
                self.assertEqual(64+sum(row["births_by_parent_depth"].values())-row["deaths"],
                                 row["final"])
                self.assertEqual(row["late"], (row["q3"]+row["q4"])/2)
                self.assertLessEqual(row["founders"],row["families"])

    def test_freeze_and_stop(self):
        for dev,qual in [(False,False),(True,False),(True,True)]:
            with tempfile.TemporaryDirectory() as d, patch.object(q,"PUBLIC",Path(d)):
                trace = []
                def fake(pool,stage):
                    trace.append(stage)
                    self.assertEqual((Path(d)/"frozen.json").exists(),stage=="qualification")
                    return dict(passed=dev if stage=="development" else qual,table_sha256="test")
                with patch.object(q,"run_panel",side_effect=fake):
                    result = q.stages(None,"fixture")
                self.assertEqual(len(trace), 2 if dev else 1)
                self.assertEqual(result=="qualified",dev and qual)

    def test_restart(self):
        from multiprocessing.pool import ThreadPool
        with tempfile.TemporaryDirectory() as d, patch.multiple(
                q, ROOT=Path(d), PUBLIC=Path(d), TICKS=4, PANEL={"fixture":98200}):
            with ThreadPool(2) as pool:
                first = q.run_panel(pool,"fixture")
                (Path(d)/"fixture-script-0.json").unlink()
                second = q.run_panel(pool,"fixture")
                self.assertEqual(first["table_sha256"],second["table_sha256"])
                table = json.loads((Path(d)/"fixture.json").read_text())
                self.assertEqual(len(table["linear"]),64)
