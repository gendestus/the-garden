import json
import unittest
from unittest.mock import patch

from hopper import run


class HopperTests(unittest.TestCase):
    def setUp(self):
        self.report = {'job':'A001','attempts':[]}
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

    def test_recovered_attempt(self):
        report = dict(job='A001',status='review',
                      attempts=[dict(error='Generation truncated'),dict(passed=True)])
        self.assertIn('Checks passed on attempt 2',run.summary(report))
        self.assertIn('No rerun needed',run.summary(report))
        for status in ('blocked','failed','runner-error'):
            report['status'] = status
            self.assertNotIn('Checks passed',run.summary(report))

    def test_assignment_isolation(self):
        self.assertIn('def resolve(',run.brief('A002'))
        self.assertNotIn('def resolve(',run.brief('A001'))
        self.assertNotIn('class Contract',run.brief('A002'))
        for job,module in [('A001','agency'),('A002','world'),('A003','ecology'),('A004','colony'),('A006','transmission'),('A007','transplant')]:
            def inspect(cmd,**kwargs):
                folder = run.Path(cmd[cmd.index('/work')-1])
                self.assertEqual(cmd[-1],'test_'+module)
                self.assertEqual((folder/(module+'.py')).read_text(),'pass')
                expected = run.HERE/run.JOBS[job][1]
                self.assertEqual((folder/'acceptance.py').read_bytes(),expected.read_bytes())
                for name in run.JOBS[job][2]:
                    self.assertEqual((folder/name).read_bytes(),(run.ROOT/name).read_bytes())
                kwargs['stdout'].write(b'Hopper checks complete')
                return run.subprocess.CompletedProcess(cmd,0)
            with patch.object(run.subprocess,'run',side_effect=inspect):
                self.assertTrue(run.check(self.answer,job=job)[0])

    def test_world_request(self):
        self.report['job'] = 'A002'
        with patch.object(run,'ask',return_value=(json.dumps(self.answer),{})) as ask, patch.object(run,'check',return_value=(True,'ok')) as check:
            self.assertEqual(run.work('fixture',run.brief('A002'),self.report,lambda:None),'review')
            self.assertIn('A World That Remembers',ask.call_args.args[1])
            check.assert_called_once_with(self.answer,job='A002')

    def test_repair_fits(self):
        for job in ('A003','A004'):
            self.check_repair(job)

    def check_repair(self,job):
        self.report = {'job':job,'attempts':[]}
        draft = dict(self.answer,implementation='x'*14000)
        with patch.object(run,'ask',return_value=(json.dumps(draft),{})) as ask, patch.object(run,'check',side_effect=[(False,'z'*3000),(True,'ok')]):
            self.assertEqual(run.work('fixture',run.brief(job),self.report,lambda:None),'review')
            _,brief,feedback = ask.call_args.args
            self.assertIn('class World:',brief)
            self.assertIn('def resolve(',brief)
            self.assertLessEqual(len((brief+'\nSchema '+json.dumps(run.SCHEMA)+'\n'+feedback).encode()),20000)
