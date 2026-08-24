import builtins
import io
import sys
import unittest
import warnings

from src.utils import warnings_filter


class WarningsFilterTests(unittest.TestCase):
    def test_setup_chinese_environment_recovers_missing_standard_streams(self):
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        original_print = builtins.print
        original_showwarning = warnings.showwarning

        try:
            sys.stdout = None
            sys.stderr = None

            warnings_filter.setup_chinese_environment()

            self.assertIsNotNone(sys.stdout)
            self.assertIsNotNone(sys.stderr)
            self.assertTrue(hasattr(sys.stdout, "write"))
            self.assertTrue(hasattr(sys.stderr, "write"))

            builtins.print("runtime still prints safely")
            warnings.showwarning(UserWarning("runtime warning"), UserWarning, __file__, 1)
            sys.stderr.write("runtime stderr still writes safely\n")
            sys.stderr.flush()
        finally:
            builtins.print = original_print
            warnings.showwarning = original_showwarning
            sys.stdout = original_stdout
            sys.stderr = original_stderr

    def test_setup_chinese_environment_recovers_broken_standard_streams(self):
        class BrokenStream(io.StringIO):
            def write(self, _text):
                raise OSError(22, "Invalid argument")

            def flush(self):
                raise OSError(22, "Invalid argument")

        original_stdout = sys.stdout
        original_stderr = sys.stderr
        original_print = builtins.print
        original_showwarning = warnings.showwarning

        try:
            sys.stdout = BrokenStream()
            sys.stderr = BrokenStream()

            warnings_filter.setup_chinese_environment()

            builtins.print("runtime still prints safely")
            sys.stderr.write("runtime stderr still writes safely\n")
            sys.stderr.flush()
        finally:
            builtins.print = original_print
            warnings.showwarning = original_showwarning
            sys.stdout = original_stdout
            sys.stderr = original_stderr

if __name__ == "__main__":
    unittest.main()
