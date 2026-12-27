import unittest
from unittest.mock import patch

import numpy as np

from commons import episode
from island_policy import initialize
from silence import retime, relocate, rollout
from silence_study import contacts, vocabulary


class SilenceTests(unittest.TestCase):
    def test_retiming(self):
        tape = np.array([[1,0],[0,2],[3,-1],[4,-1],[0,-1],[-1,-1]])[:,None,:]
        changed = retime(tape,np.random.default_rng(33))
        np.testing.assert_array_equal(changed < 0, tape < 0)
        for j in range(2):
            a,b = changed[:,0,j],tape[:,0,j]
            np.testing.assert_array_equal(a[a>0],b[b>0])
        self.assertFalse(np.array_equal(changed,tape))

    def test_relocation(self):
        marks = np.array([[0,1,5,7,0],[0,2,3,0,1]])
        alive = np.array([[1,1,0,1,1],[0,0,1,0,0]],bool)
        result = relocate(marks,alive,np.random.default_rng(4))
        self.assertFalse(result[~alive].any())
        np.testing.assert_array_equal(np.sort(result),np.sort(marks*alive))

    def test_entropy(self):
        self.assertEqual(vocabulary([0,4,4]),(2,.5,1.))
        self.assertEqual(vocabulary([1,0,0]),(1,1.,0.))
        self.assertEqual(vocabulary([0,0]),(None,None,None))

    def test_replay_and_identical_guests(self):
        x = initialize(77)['x']
        args = (77,x,3,81)
        data,profile,tape = rollout(*args,audit=True,ticks=90)
        expected,_ = episode(77,x,3,ticks=90)
        np.testing.assert_array_equal(data[:,0],expected.lifetime.mean(1))
        np.testing.assert_array_equal(data[:,1],expected.stats['joint63'])
        np.testing.assert_array_equal(profile.words['all'][1:],expected.symbols.sum(0))
        self.assertEqual(profile.responses.sum(),expected.stats['decisions'].sum())
        self.assertEqual(profile.words['all'].sum(),profile.responses.sum())
        np.testing.assert_array_equal(data,rollout(*args,'replay',tape=tape,ticks=90)[0])
        np.testing.assert_array_equal(data,rollout(*args,guest=x,ticks=90)[0])

    def test_channel_controls(self):
        args = (74,initialize(74)['x'],3,150)
        silent = rollout(*args,'silent',ticks=10)[0]
        self.assertFalse(silent[:,5:7].any())
        continuous = rollout(*args,'continuous',ticks=10)[0]
        np.testing.assert_array_equal(continuous[:,4],continuous[:,5])
        delayed = rollout(*args,'delay',ticks=4)[0]
        self.assertFalse(delayed[:,6].any())

    def test_paired_contact(self):
        records = [[a,b,mode,0,10+2*(a!=b and mode=='natural')]
                   for a in (1,2) for b in (1,2) for mode in ('natural','silent')]
        with patch('silence_study.SEEDS',(1,2)), patch('silence_study.COUNT',1):
            self.assertEqual(contacts(records),[[1,2,2.,0.,2.]])
