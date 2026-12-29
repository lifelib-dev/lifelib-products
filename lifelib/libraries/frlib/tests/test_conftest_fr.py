"""Tests of frlib's ``conftest.py`` hooks, run on probes in a pytest of their own.

``conftest.py`` holds uslib's two hooks read for frlib, as uklib's reads them for uklib
(FRLIB-SEC-PLAN.md V7, §3 item 5).  ``pytest_collection_modifyitems``, under
``FRLIB_CYTHON_SHARD``, deselects frlib's compile tests outside the shard, refuses a name
that is no shard, and under ``FRLIB_REQUIRE_CYTHON=1`` refuses a shard that keeps none of
them.  ``pytest_runtest_makereport`` reports a ``cython`` test that skips as failed under
``FRLIB_REQUIRE_CYTHON=1``, and a ``docutils`` test under ``FRLIB_REQUIRE_DOCUTILS=1``.
The ``cython_fr`` and ``sec_fr`` jobs rely on both, since without them a leg that compiled
nothing, or parsed no docstring, is green.  And CI's ``test`` job collects every library
in one process, where every collection hook is handed every library's items: so the hook
must count frlib's compile tests alone, by the directory they lie in, and both hooks must
read frlib's variables, not uslib's or uklib's.  No suite run shows a hook failing at
that: at uklib's M0 the two faults its review found, the directory filter of ``_ours``
removed and ``REQUIRED`` pointed at another library's variables, passed every test there
was, which is why uklib's ``test_conftest_uk.py`` exists and this is its copy.

So the hooks run here on probes.  ``conftest.py`` is copied into ``fr/``, a folder of
``tmp_path``, beside a probe module: a compile test and a docstring test that skip in their
body; a compile test and a docstring test that skip before it, at setup, one parametrized
over no model, as a test parametrized over the SEC models at stage ``"EC"`` skips while the
registry holds none, the case the report hook exists for, and one marked ``skip``; and a
plain test.  A second folder, ``elsewhere/``, outside the copy's, stands for another
library: a compile test that passes and one that skips.  Each run is ``python -m pytest``
over both folders in a subprocess, with frlib's ``tests/`` on ``PYTHONPATH`` for
``fr_registry`` and ``fr_sec_support``, and of frlib's, uklib's and uslib's variables those
of the run alone:

* the ``toolchain`` shard under ``FRLIB_REQUIRE_CYTHON=1``, ``-m cython`` and ``-k``
  deselecting the frlib probe, is a usage error, though the other library's compile tests
  are kept: counted as frlib's, as without the filter, they would pass the run;
* a shard that is no shard is a usage error that lists the shards;
* under ``FRLIB_REQUIRE_CYTHON=1`` and ``FRLIB_REQUIRE_DOCUTILS=1``, with the ``toolchain``
  shard keeping the compile probes, the four probes that skip are failed, saying why, the
  two that skip at setup as errors, and the plain one passes; the other library's skip is
  still a skip, since pytest hands the report hook the tests below its ``conftest.py``
  alone;
* under uklib's and uslib's variables alone, their two ``REQUIRE`` variables each and a
  shard of each that is no shard of frlib's, every probe that skips is skipped and the
  collection hook deselects nothing.

Four runs, about a second each.
"""
import os
import re
import shutil
import subprocess
import sys

import pytest

from fr_registry import LIB
from fr_sec_support import cython_shards

CONFTEST = LIB / "tests" / "conftest.py"

PROBE_FR = '''\
import pytest


@pytest.mark.cython
def test_compile_probe():
    pytest.skip("the probe finds no compiler")


@pytest.mark.docutils
def test_docstring_probe():
    pytest.skip("the probe finds no docutils")


@pytest.mark.cython
@pytest.mark.parametrize("model", [])
def test_compile_probe_of_no_model(model):
    pass


@pytest.mark.docutils
@pytest.mark.skip(reason="the probe skips before its body")
def test_docstring_probe_marked_skip():
    pass


def test_plain_probe():
    pass
'''

PROBE_ELSEWHERE = '''\
import pytest


@pytest.mark.cython
def test_compile_probe_elsewhere():
    pass


@pytest.mark.cython
def test_compile_probe_elsewhere_skips():
    pytest.skip("another library's compile test, which frlib's variables do not govern")
'''

# The variables of the other libraries with SEC models, which frlib's hooks must not read.
OTHERS = ("UKLIB_", "USLIB_")


@pytest.fixture(scope="module")
def probes(tmp_path_factory):
    """The runs' folder: frlib's ``conftest.py`` copied into ``fr/`` beside its probe, and
    ``elsewhere/``, another library's, under a ``pytest.ini`` that makes it the root."""
    root = tmp_path_factory.mktemp("conftest_probes")
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    for folder, probe, text in (("fr", "test_probe_fr.py", PROBE_FR),
                                ("elsewhere", "test_probe_elsewhere.py", PROBE_ELSEWHERE)):
        (root / folder).mkdir()
        (root / folder / probe).write_text(text, encoding="utf-8")
    shutil.copyfile(CONFTEST, root / "fr" / "conftest.py")
    return root


def _run(root, variables, *args):
    """``python -m pytest -v`` over both folders, in a subprocess, under ``variables`` and
    no other of frlib's, uklib's and uslib's, nor options from ``PYTEST_ADDOPTS``: ``(exit
    code, output)``."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("FRLIB_", *OTHERS)) and key != "PYTEST_ADDOPTS"}
    env.update(variables)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(LIB / "tests")] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-v", "fr", "elsewhere",
         *args], cwd=root, env=env, capture_output=True, text=True, timeout=300)
    return done.returncode, done.stdout + done.stderr


def _outcomes(output):
    """Each probe's outcome in a run's ``-v`` output, by its name, without the id pytest
    gives a parametrized test, ``[NOTSET]`` where its parameter set is empty."""
    return {found.group(1): found.group(2) for found in re.finditer(
        r"::(test_\w+)(?:\[[^\]\s]*\])? (PASSED|FAILED|SKIPPED|ERROR)", output)}


def test_a_shard_counts_frlib_s_compile_tests_alone(probes):
    """The ``toolchain`` shard, under ``FRLIB_REQUIRE_CYTHON=1``, with ``-k`` deselecting
    frlib's compile probe, keeps no compile test of frlib's, and is a usage error: the
    other library's compile tests, which the run keeps, are not frlib's.  With ``_ours``
    counting every library's, it would pass on theirs, exit 0."""
    code, output = _run(probes, {"FRLIB_REQUIRE_CYTHON": "1",
                                 "FRLIB_CYTHON_SHARD": "toolchain"},
                        "-m", "cython", "-k", "not probe_fr")
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert ("FRLIB_REQUIRE_CYTHON=1, and FRLIB_CYTHON_SHARD='toolchain' selects no compile "
            "test") in output, output


def test_a_shard_that_is_no_shard_is_a_usage_error_that_lists_the_shards(probes):
    code, output = _run(probes, {"FRLIB_CYTHON_SHARD": "nonesuch"})
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert (f"FRLIB_CYTHON_SHARD='nonesuch' is no shard; the shards are "
            f"{', '.join(cython_shards())}") in output, output


def test_frlib_s_variables_fail_a_skip_of_frlib_s_tests_alone(probes):
    """Under ``FRLIB_REQUIRE_CYTHON=1`` and ``FRLIB_REQUIRE_DOCUTILS=1``, each frlib probe
    that skips is failed, saying which variable forbids it and why it skipped, whether it
    skips in its body or before it, at setup, which pytest reports as an error: a hook
    that turned the call's skips alone would pass a leg whose every compile test was
    parametrized over no model.  The other library's compile test that skips is skipped.
    The ``toolchain`` shard keeps frlib's compile probes, so the collection hook lets the
    run go on."""
    code, output = _run(probes, {"FRLIB_REQUIRE_CYTHON": "1", "FRLIB_REQUIRE_DOCUTILS": "1",
                                 "FRLIB_CYTHON_SHARD": "toolchain"})
    assert code == pytest.ExitCode.TESTS_FAILED, output
    assert _outcomes(output) == {
        "test_compile_probe": "FAILED", "test_docstring_probe": "FAILED",
        "test_compile_probe_of_no_model": "ERROR",
        "test_docstring_probe_marked_skip": "ERROR",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
    for variable, reason in (("FRLIB_REQUIRE_CYTHON", "the probe finds no compiler"),
                             ("FRLIB_REQUIRE_DOCUTILS", "the probe finds no docutils"),
                             ("FRLIB_REQUIRE_CYTHON", "got empty parameter set"),
                             ("FRLIB_REQUIRE_DOCUTILS", "the probe skips before its body")):
        assert re.search(rf"{variable}=1 forbids a skip, and it skipped: .*{reason}",
                         output), output


def test_the_other_libraries_variables_govern_no_test_of_frlib_s(probes):
    """Under uklib's and uslib's variables alone, ``*_REQUIRE_CYTHON=1``,
    ``*_REQUIRE_DOCUTILS=1`` and a ``*_CYTHON_SHARD`` that is no shard of frlib's, every
    probe that skips is skipped and every probe runs: frlib's hooks read frlib's
    variables.  A report hook reading either library's would fail frlib's four probes that
    skip, and a collection hook reading either library's shard would refuse its name."""
    variables = {}
    for prefix in OTHERS:
        variables.update({f"{prefix}REQUIRE_CYTHON": "1", f"{prefix}REQUIRE_DOCUTILS": "1",
                          f"{prefix}CYTHON_SHARD": "nonesuch"})
    code, output = _run(probes, variables)
    assert code == pytest.ExitCode.OK, output
    assert _outcomes(output) == {
        "test_compile_probe": "SKIPPED", "test_docstring_probe": "SKIPPED",
        "test_compile_probe_of_no_model": "SKIPPED",
        "test_docstring_probe_marked_skip": "SKIPPED",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
