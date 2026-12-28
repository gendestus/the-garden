"""Run only inside the disposable test environment."""
import sys
import unittest

sys.path.insert(0,'/work')
for name,minimum in [('acceptance',5 if sys.argv[1] in ('test_ecology','test_colony','test_transmission','test_transplant') else 4),(sys.argv[1],5)]:
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped or result.testsRun < minimum:
        raise SystemExit(1)
print('Hopper checks complete')
