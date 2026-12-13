import platform
import textwrap
import unittest
from typing import *

import onlinejudge_verify.languages.cplusplus as cplusplus
import tests.utils


class TestCPlusPlusListDependencies(unittest.TestCase):
    """TestCPlusPlusListDependencies has unit tests for the feature to list dependencies of C++ files.
    """
    def test_success(self) -> None:
        files = {
            'main.cpp': textwrap.dedent("""\
                #include "included.hpp"
                """).encode(),
            'included.hpp': textwrap.dedent("""\
                int main() {}
                """).encode(),
        }

        with tests.utils.load_files(files=files) as tempdir:
            with tests.utils.chdir(tempdir):
                expected = sorted([tempdir / 'main.cpp', tempdir / 'included.hpp'])
                actual = sorted(cplusplus.CPlusPlusLanguage().list_dependencies(tempdir / 'main.cpp', basedir=tempdir))
                self.assertEqual(actual, expected)

    @unittest.skipIf(platform.system() == 'Windows', "The path separator should be '/' for this test.")
    def test_failure_with_backslash(self) -> None:
        files = {
            'main.cpp': textwrap.dedent("""\
                #include ".\\included.hpp"
                """).encode(),
            'included.hpp': textwrap.dedent("""\
                int main() {}
                """).encode(),
        }

        with tests.utils.load_files(files=files) as tempdir:
            with tests.utils.chdir(tempdir):
                self.assertRaises(Exception, lambda: cplusplus.CPlusPlusLanguage().list_dependencies(tempdir / 'main.cpp', basedir=tempdir))

    @unittest.skipIf(platform.system() in ('Windows', 'Darwin'), "The filesystem should be case-sensitive for this test.")
    def test_failure_with_case_insensitive(self) -> None:
        files = {
            'main.cpp': textwrap.dedent("""\
                #include "INCLUDED.HPP"
                """).encode(),
            'included.hpp': textwrap.dedent("""\
                int main() {}
                """).encode(),
        }

        with tests.utils.load_files(files=files) as tempdir:
            with tests.utils.chdir(tempdir):
                self.assertRaises(Exception, lambda: cplusplus.CPlusPlusLanguage().list_dependencies(tempdir / 'main.cpp', basedir=tempdir))


class TestCPlusPlusListAttributes(unittest.TestCase):
    """TestCPlusPlusListAttributes has unit tests for the feature to list attributes of C++ verification files.
    """
    def _list_attributes(self, source: str) -> Dict[str, Any]:
        files = {'main.test.cpp': source.encode()}
        with tests.utils.load_files(files=files) as tempdir:
            with tests.utils.chdir(tempdir):
                return cplusplus.CPlusPlusLanguage().list_attributes(tempdir / 'main.test.cpp', basedir=tempdir)

    def test_ignore_spaces(self) -> None:
        attributes = self._list_attributes('#define PROBLEM "https://example.com/"\n#define IGNORE_SPACES\nint main() {}\n')
        self.assertIn('IGNORE_SPACES', attributes)
        self.assertNotIn('IGNORE', attributes)

    def test_without_ignore_spaces(self) -> None:
        attributes = self._list_attributes('#define PROBLEM "https://example.com/"\nint main() {}\n')
        self.assertNotIn('IGNORE_SPACES', attributes)
