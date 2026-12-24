"""Exercise the shell runner with tiny stand-ins, without launching any browsers."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tests = self.root / 'tests'
        self.tests.mkdir()
        source = Path(__file__).with_name('run_regression.sh').read_text()
        self.runner = (source[:source.index('FAST=(')] +
                       'FAST=("fast|true")\nCORE="one two"\nREST="three"\n' +
                       source[source.index('if [ $QUICK'):])
        for name in ('one', 'two', 'three'):
            (self.tests / (name + '.py')).write_text(
                "import os\nassert not any(k in os.environ for k in "
                "'E2E1_ONLY UX3_PARTS IPH1_NOAUDIT ENGINES'.split())\nprint('PASS ok')\n")

    def check_run(self, expected, message, *args):
        (self.tests / 'runner.sh').write_text(self.runner)
        result = subprocess.run(
            ['bash', 'tests/runner.sh', *args], cwd=self.root, timeout=30,
            env=dict(os.environ, REG_OUT='out', E2E1_ONLY='J1', UX3_PARTS='a',
                     IPH1_NOAUDIT='1', ENGINES='chromium', JOBS='2'),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertEqual(result.returncode, expected, result.stdout)
        self.assertIn(message, result.stdout)

    def test_preflight_selection(self):
        # Stub only the launcher in this disposable copy of the runner.
        a = self.runner.index("  python3 - <<'PYTHON'")
        b = self.runner.index("\nPYTHON\n", a) + len("\nPYTHON\n")
        self.runner = self.runner[:a] + "  :\n" + self.runner[b:]
        prior = self.root / "prior.tsv"
        prior.write_text("one\t0\t1\ntwo\t1\t1\nthree\t1\t2\n")
        (self.tests / "one.py").write_text("raise SystemExit(1)")
        self.check_run(0, "preflight: 2/2 ok", "--preflight", str(prior))
        self.assertFalse((self.root / "out").exists())

    def test_preflight_invalid(self):
        prior = self.root / "prior.tsv"
        for content, message in [("one\t0\t1\n", "No failing suites"),
                                 ("unknown\t1\t2\n", "unknown suite"),
                                 ("one\t1\t1\none\t1\t1\n", "Invalid summary")]:
            prior.write_text(content)
            self.check_run(2, message, "--preflight", str(prior))

    def test_default_coverage(self):
        self.check_run(0, '4/4 ok')

    def test_quick_coverage(self):
        self.check_run(0, '3/3 ok', '--quick')

    def test_stale_pass(self):
        self.check_run(0, '4/4 ok')
        self.runner = self.runner.replace('run_one {}', '[ {} = two ] || run_one {}')
        self.check_run(1, 'Missing or invalid result for two')

    def test_mismatched_name(self):
        self.runner = self.runner.replace('echo "$n $rc ', 'echo "one $rc ')
        self.check_run(1, 'Missing or invalid result for two')

    def test_failure_line(self):
        (self.tests / 'two.py').write_text("print('FAIL check')")
        self.check_run(1, '3/4 ok')

    def test_nonzero_exit(self):
        (self.tests / 'two.py').write_text('raise SystemExit(3)')
        self.check_run(1, '3/4 ok')

    def test_worker_error(self):
        self.runner = self.runner.replace('run_one {}', 'run_one {}; exit 1')
        self.check_run(1, 'Incomplete regression')


if __name__ == '__main__':
    unittest.main()
