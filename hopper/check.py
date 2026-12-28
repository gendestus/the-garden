"""Run only inside the disposable test environment."""
import sys
import unittest

sys.path.insert(0,'/work')
for name,minimum in [('acceptance',4),('test_agency',5)]:
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped or result.testsRun < minimum:
        raise SystemExit(1)
print('A001 checks complete')
