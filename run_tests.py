import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tests.reporting import HTMLTestResult
from tests.test_selenium import SeleniumTestCase


def main():
    suite = unittest.TestLoader().loadTestsFromTestCase(SeleniumTestCase)
    runner = unittest.TextTestRunner(resultclass=HTMLTestResult, verbosity=2)
    result = runner.run(suite)
    result.write_report()
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
