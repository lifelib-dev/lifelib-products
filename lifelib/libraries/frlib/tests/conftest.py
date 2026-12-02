"""Shared fixtures for the reference-model tests, and the suite's three pytest markers.

The registry these fixtures read — :data:`MODELS`, :data:`LIB` and :func:`model_path` —
lives in :mod:`fr_registry` rather than here, and the test modules import it from there.
``conftest.py`` is a name pytest fixes, so with four in-library suites in one run the
files collide in ``sys.modules`` and each suite can end up locating another library's
models. See :mod:`fr_registry` for the full account.

Each product has two fixtures: the model, read once per module and closed after it, and
an **anchor** — the ItemSpace holding the model point that reproduces that product's
worked example. The anchor is ``Projection[1]`` everywhere except where the notes'
example is a second scenario, and the docstring says which model point it is so a reader
can find the row in ``model_point_table.csv``.

The markers, the ``sec_build`` fixture and the two hooks below are uslib's
(``uslib/tests/conftest.py``), as uklib's ``conftest.py`` reads them for uklib, read here
for this library: its ``FRLIB_*`` variables, its harness :mod:`fr_sec_support`, and its CI
jobs ``cython_fr`` and ``sec_fr`` (FRLIB-SEC-PLAN.md V3, V7, §3 item 5).

The ``cython`` marker is registered here rather than in a root ``pytest.ini`` because the
suite ships inside the library, and a copy made by ``lifelib.create()`` carries this file
but no configuration from above it.  The marker is what ``pytest -m cython`` selects the
compile tests by (USLIB-SEC-PLAN.md D13), and registering it keeps them free of pytest's
unknown-mark warning.  The tests themselves skip when modelx-cython or a C compiler is
absent, so a bare ``pytest`` stays green on a machine that has neither.  The ``cython_fr``
CI job, which installs both, sets ``FRLIB_REQUIRE_CYTHON=1``, and there such a skip fails.
That job runs one shard of the compile tests to a leg, named by ``FRLIB_CYTHON_SHARD``:
``toolchain``, or the product directory of an SEC model at stage ``"EC"``, whose shard
holds its product module's compile tests and its cases of
``test_compiled_conventions_fr.py``, so that the model compiles once a leg (D13).
:func:`pytest_collection_modifyitems` deselects the compile tests outside the shard, by
``fr_sec_support.cython_shard``, and fails a shard that selects none under
``FRLIB_REQUIRE_CYTHON=1``.  Unset, it deselects nothing.

The ``sec_full`` marker is registered here for the same reason.  It marks the cases of an
SEC model's full splice grid beyond the core that runs by default, which skip, with the
reason shown, unless ``FRLIB_SEC_FULL=1`` is set (FRLIB-SEC-PLAN.md V6), and
``pytest -m sec_full`` selects them.  CI's ``sec_fr`` job, which comes with the first SEC
model's module (V7), sets it on its Linux legs, one module to a leg, so they run in every
CI run, and the ``cython_fr`` job on its Linux leg, where the compiled grids run at full
size.

The ``docutils`` marker is registered here for the same reason.  It marks the tests that
read a model's docstrings through docutils as the docs build does, which skip where
docutils is absent: it is not a requirement of the models, and lifelib's CI does not
install it.  The CI legs that run the full grids install it and set
``FRLIB_REQUIRE_DOCUTILS=1``, under which such a skip fails, as ``FRLIB_REQUIRE_CYTHON=1``
fails a compile test's (USLIB-SEC-PLAN.md §5.4).

**Three libraries in one process.**  uslib's and uklib's ``conftest.py`` register the same
three markers and define the same two hooks, and CI's ``test`` job collects every
library's suite in one run, as lifelib's own CI will.  Each library's variables govern its
own tests alone.  pytest hands :func:`pytest_runtest_makereport` to the ``conftest.py``
files above a test's own file, so this one never sees uslib's or uklib's tests, nor theirs
these.  But every :func:`pytest_collection_modifyitems` is handed every item collected, so
this one deselects only the compile tests of this directory, and asks only of those
whether the shard kept any: a shard of frlib's that selects none is an error even where
uslib's and uklib's compile tests are collected beside it.
"""
import os
import pathlib

import modelx as mx
import pytest

from fr_registry import LIB, ANNUAL, MONTHLY, MODELS, model_path  # noqa: F401

# This suite's directory, whose compile tests alone pytest_collection_modifyitems shards.
HERE = pathlib.Path(__file__).resolve().parent


def pytest_configure(config):
    """Register the ``cython`` marker the compile tests carry, ``sec_full`` and
    ``docutils``."""
    config.addinivalue_line(
        "markers",
        "cython: compiles a model with modelx-cython; skips without modelx-cython or a C "
        "compiler")
    config.addinivalue_line(
        "markers",
        "sec_full: a case of an SEC model's full splice grid; skips unless "
        "FRLIB_SEC_FULL=1")
    config.addinivalue_line(
        "markers",
        "docutils: parses docstrings with docutils; skips where docutils is absent")


# ---------------------------------------------------------------------------
# Épargne


@pytest.fixture(scope="module")
def assurance_vie_euro():
    """The Euro_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Euro_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_euro_anchor(assurance_vie_euro):
    """Model point 1 — the fonds en euros worked-example anchor cell."""
    return assurance_vie_euro.Projection[1]


@pytest.fixture(scope="module")
def assurance_vie_uc():
    """The UC_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("UC_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_uc_anchor(assurance_vie_uc):
    """Model point 1 — the unités de compte worked-example anchor cell."""
    return assurance_vie_uc.Projection[1]


@pytest.fixture(scope="module")
def eurocroissance():
    """The EC_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("EC_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_ec_anchor(eurocroissance):
    """Model point 1 — the eurocroissance worked-example anchor cell."""
    return eurocroissance.Projection[1]


# ---------------------------------------------------------------------------
# Retraite


@pytest.fixture(scope="module")
def per_assurance():
    """The PER_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("PER_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_per_anchor(per_assurance):
    """Model point 1 — the PER worked-example anchor cell."""
    return per_assurance.Projection[1]


@pytest.fixture(scope="module")
def rente_viagere():
    """The Rente_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Rente_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_rente_anchor(rente_viagere):
    """Model point 1 — the rente viagère worked-example anchor cell."""
    return rente_viagere.Projection[1]


# ---------------------------------------------------------------------------
# Prévoyance


@pytest.fixture(scope="module")
def temporaire_deces():
    """The TD_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("TD_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_td_anchor(temporaire_deces):
    """Model point 1 — the temporaire décès worked-example anchor cell."""
    return temporaire_deces.Projection[1]


@pytest.fixture(scope="module")
def assurance_emprunteur():
    """The ADE_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("ADE_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_ade_anchor(assurance_emprunteur):
    """Model point 1 — the assurance emprunteur worked-example anchor cell."""
    return assurance_emprunteur.Projection[1]


@pytest.fixture(scope="module")
def obseques():
    """The Obseques_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Obseques_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_obseques_anchor(obseques):
    """Model point 1 — the contrat obsèques worked-example anchor cell."""
    return obseques.Projection[1]


@pytest.fixture(scope="module")
def dependance():
    """The Dep_FR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Dep_FR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def fr_dep_anchor(dependance):
    """Model point 1 — the dépendance worked-example anchor cell."""
    return dependance.Projection[1]


# ---------------------------------------------------------------------------
# The SEC models' compile tests


@pytest.fixture(scope="session")
def sec_build(tmp_path_factory):
    """The SEC models compiled in this session: ``sec_build(name)`` is ``name``'s build.

    Each model is compiled once per session, into a temporary directory, never into the
    tree (USLIB-SEC-PLAN.md D12), and only when a compile test asks for it, so a session
    that selects none compiles nothing.  Without modelx-cython or a compiler the asking
    test skips, or fails under ``FRLIB_REQUIRE_CYTHON=1``
    (``fr_sec_support.require_cython``).  uslib's and uklib's ``conftest.py`` define a
    fixture of the same name over their own harnesses; pytest gives each suite the one
    above its files.
    """
    from fr_sec_support import SecBuilds
    return SecBuilds(tmp_path_factory)


def _ours(item):
    """Whether ``item`` is one of this directory's compile tests: marked ``cython``, and
    collected from a file here, not from another library's suite."""
    return (item.get_closest_marker("cython") is not None
            and item.path.resolve().parent == HERE)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """Under ``FRLIB_CYTHON_SHARD``, deselect this suite's ``cython`` tests outside that
    shard.

    The shards are ``fr_sec_support.cython_shards``, read from the registry, and a test's
    is ``fr_sec_support.cython_shard``; a name that is no shard is a usage error, which
    lists them.  Run last, after ``-m`` has deselected, so that what is left is what the
    session runs: under ``FRLIB_REQUIRE_CYTHON=1``, a shard left with no compile test of
    this suite is an error too, as a run that selects no test is (D13), and not a green leg
    that compiled nothing.  Tests without the marker are left to ``-m``, and other suites'
    tests are not touched, nor counted: uslib's and uklib's compile tests, collected beside
    these, are neither deselected here nor taken for a compile test of frlib's shard.
    """
    shard = os.environ.get("FRLIB_CYTHON_SHARD", "")
    if not shard:
        return
    from fr_sec_support import cython_shard, cython_shards
    shards = cython_shards()
    if shard not in shards:
        raise pytest.UsageError(f"FRLIB_CYTHON_SHARD={shard!r} is no shard; the shards are "
                                f"{', '.join(shards)}")
    kept, dropped = [], []
    for item in items:
        (dropped if _ours(item) and cython_shard(item, shards) != shard
         else kept).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept
    if (os.environ.get("FRLIB_REQUIRE_CYTHON") == "1"
            and not any(_ours(item) for item in kept)):
        raise pytest.UsageError(f"FRLIB_REQUIRE_CYTHON=1, and FRLIB_CYTHON_SHARD={shard!r} "
                                f"selects no compile test")


# Each marker whose skip a CI job forbids, with the variable that forbids it.
REQUIRED = (("cython", "FRLIB_REQUIRE_CYTHON"), ("docutils", "FRLIB_REQUIRE_DOCUTILS"))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Under ``FRLIB_REQUIRE_CYTHON=1``, report a ``cython`` test that skips as failed, and
    under ``FRLIB_REQUIRE_DOCUTILS=1`` a ``docutils`` test.

    ``fr_sec_support.require_cython`` fails a compile test that finds the toolchain
    missing, but a test can skip before its body runs: one parametrized over the SEC models
    at stage ``"EC"`` skips, "got empty parameter set", when the registry holds none.  In
    the ``cython_fr`` CI job any such skip is a green run that compiled nothing (D13), so
    it is turned into a failure here, whatever skipped it.  (While the registry holds no
    model at stage ``"EC"``, ``test_compiled_conventions_fr.py`` leaves its compile tests
    unmarked, so that their empty parameter set falls in no shard; see there.)  A
    docstring parse test skips where docutils is absent, and on the CI leg that installs
    docutils such a skip is a green run that parsed nothing, so it fails there the same
    way.  pytest calls this hook for the tests below this file alone, so uslib's and
    uklib's variables never fail a test of frlib's, nor these one of theirs.
    """
    report = yield
    if report.skipped and not hasattr(report, "wasxfail"):
        for marker, variable in REQUIRED:
            if (item.get_closest_marker(marker) is not None
                    and os.environ.get(variable) == "1"):
                given = report.longrepr
                reason = given[-1] if isinstance(given, tuple) else given
                report.outcome = "failed"
                report.longrepr = f"{variable}=1 forbids a skip, and it skipped: {reason}"
                break
    return report
