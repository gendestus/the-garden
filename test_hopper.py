import json
import unittest
from unittest.mock import patch

from hopper import run


class HopperTests(unittest.TestCase):
    def setUp(self):
        self.report = {'attempts':[]}
        self.answer = dict(implementation='pass',tests='pass',notes='note',
                           critique='bias',question='')

    def job(self):
        return run.work('fixture','brief',self.report,lambda:None)

    def test_no_extra_keys(self):
        with self.assertRaises(ValueError):
            run.parse(json.dumps(dict(self.answer,path='../outside')))

    def test_question_stops(self):
        self.answer.update(question='Which capacity?',implementation='')
        with patch.object(run,'ask',return_value=(json.dumps(self.answer),{})), patch.object(run,'check') as check:
            self.assertEqual(self.job(),'blocked')
            check.assert_not_called()

    def test_limit(self):
        with patch.object(run,'ask',return_value=('bad',{})) as ask:
            self.assertEqual(self.job(),'failed')
            self.assertEqual(ask.call_count,3)

    def test_repair(self):
        with patch.object(run,'ask',return_value=(json.dumps(self.answer),{'eval_count':10})) as ask, patch.object(run,'check',side_effect=[(False,'failure'),(True,'pass')]):
            self.assertEqual(self.job(),'review')
            self.assertIn('failure',ask.call_args.args[2])
            self.assertEqual(self.report['attempts'][1]['usage']['eval_count'],10)

    def test_timeout_and_sandbox_error(self):
        with patch.object(run.subprocess,'run',side_effect=run.subprocess.TimeoutExpired('test',15)):
            self.assertEqual(run.check(self.answer),(False,'Test timeout'))
        def denied(cmd,**kwargs):
            self.assertIn('--unshare-all',cmd)
            kwargs['stdout'].write(b'bwrap: denied')
            return run.subprocess.CompletedProcess(cmd,1)
        with patch.object(run.subprocess,'run',side_effect=denied):
            with self.assertRaises(RuntimeError):
                run.check(self.answer)
