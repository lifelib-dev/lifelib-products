"""The S models' caps on annual mortality and morbidity, sent a NaN and taken past 1.

FRLIB-SEC-PLAN.md §9 item 7 puts the bound of every cap on an annual mortality or
morbidity rate of frlib's ``_S`` models second, ``min(q, 1.0)``, as USLIB-SEC-PLAN.md §5.1
step 6 writes it for the ``_SEC`` models and UKLIB-SEC-PLAN.md §9 item 6 did for uklib's:
death, PTIA and ITT inception.  ``min`` keeps its first argument unless a later one
compares smaller, and no comparison with NaN holds, so with its bound first a cap reads a
NaN, a missing factor, as 1, certain death or a certain claim with every flow finite; and
bounded by the int ``1`` it returns an int where the product passes it.  The same item
caps the rates S left uncapped, none of which reaches 1 on a shipped point: ``TD_FR_S``'s
PTIA rate and its decrement ``q_d + q_p``, ``ADE_FR_S``'s PTIA rate and its ITT inception
rate, the latter floored at 0 and then capped, each bound second, and ``PER_FR_S``'s flat
mortality rate.  Past 1 the monthly rate ``1 - (1 - q)^(1/12)`` of an uncapped rate is
complex in modelx.  No shipped point sends a cap a NaN, and where a shipped product
reaches 1, at ``Obseques_FR_S``'s limiting age, the model forces the 1 before the cap, so
the products' own test modules cannot see how a cap is written, nor whether an added one
is there.

So each case reads its model fresh and, before the model computes anything, feeds the
product a NaN and then a value that takes it past 1, and every rate it reads, annual and
monthly, must be the float NaN, then the float 1.0.  A case feeds a Reference on
``Projection``, a factor, a loading or a ratio, or a column of a copy of an input table,
written to ``tmp_path`` and read through the ``Data`` filename Reference: ``TD_FR_S``'s
and ``Obseques_FR_S``'s mortality tables, ``Obseques_FR_S``'s select uplift,
``ADE_FR_S``'s inception and *franchise* tables, and ``PER_FR_S``'s flat rate, a model
point column.  So that a factor left outside a cap fails the test, :data:`BACKGROUND`
moves off 1 the factors that the shipped References hold at 1, ``TD_FR_S``'s
selective-lapse loading, ``ADE_FR_S``'s anti-selection load and ``Obseques_FR_S``'s
improvement, and every factor of a product is fed by its case or differs from 1 at one of
its reads.  So that a cap on one branch of a product fails the test, the reads take each
branch: ``TD_FR_S``'s PTIA cover on and closed, and ``PER_FR_S``'s flat and table bases.
:data:`PREMISES` holds the reads to those branches and factors, so that a change to a
shipped point or Reference that would leave a cap unseen fails here.  And every S model
registered has a case or is named in :data:`NO_CAP` with its reason, as uslib's and
uklib's modules hold their own, so that a model registered later must say which, and a
case dropped is missed.

Two caps need more than their own value.  ``TD_FR_S`` splits its capped decrement between
death and PTIA in the proportion of the uncapped rates, so that where the cap binds the
two monthly shares still add up to it, every life in force leaving through a claim in
the month; :func:`test_td_s_capped_decrement_is_shared_between_death_and_ptia` holds the
split.  And ``ADE_FR_S``'s inception floor, ``max(r, 0.0)``, keeps a NaN table rate NaN
where ``max(0.0, r)`` would read it as no claim, which the NaN case of the inception
table holds, and floors a negative one at the float 0.0, which
:func:`test_ade_s_inception_floor_reads_a_negative_table_rate_as_no_claim` holds.

The lapse, surrender, withdrawal and exit bounds keep S's order, as uslib's and uklib's
fixes kept theirs: where a value can equal its bound as an int, or be -0.0 against 0.0,
the order is visible.  ``TD_FR_S``'s decrement cap cannot bind where the PTIA cover has
closed, since the death rate is capped already, so there only its order is held here: a
NaN reaches it.
"""
import csv
import math

import modelx as mx
import pytest

from fr_registry import MODELS, is_sec, model_path, projection

#: S model -> the References set on ``Projection`` when the model is read, before any
#: feed, so that the factors the shipped References hold at 1 differ from 1 at the reads.
BACKGROUND = {
    # The selective-lapse loading 1 + lambda max(0, w_cum - w_ref): a reference ratio
    # below 0 applies it from the frame's first month, 1.25 at t = 0.
    "TD_FR_S": {"sel_lapse_lambda": 0.25, "sel_lapse_ref": -1.0},
    # The anti-selection lever on ITT inception, (1 + selection_load), 1.10.
    "ADE_FR_S": {"selection_load": 0.10},
    # The improvement (1 - f)^(y - 1), 0.99 from the first anniversary.
    "Obseques_FR_S": {"mort_improvement": 0.01},
}

#: TD's reads on point 1, issued at 58 with PTIA cover to 65: at t = 0, with the PTIA
#: cover on, and at t = 84, age 65, where it has closed.  ``_TD_DEATH`` is what a feed
#: of the death rate reaches; ``_TD_PTIA`` what a feed of the PTIA ratio reaches, the
#: closed cover reading no ratio.  The monthly shares of the decrement are held by
#: :func:`test_td_s_capped_decrement_is_shared_between_death_and_ptia`.
_TD_DECR = ("decr_rate", "decr_rate_mth")
_TD_DEATH = tuple((1, cell, (t,)) for t in (0, 84) for cell in ("mort_rate",) + _TD_DECR)
_TD_PTIA = tuple((1, cell, (0,)) for cell in ("ptia_rate",) + _TD_DECR)

#: ADE's reads at t = 0: point 1 for the IPT mortality and the PTIA rate, which no
#: *franchise* reaches, and point 6, on a 30-day *franchise*, for ITT inception.
_ADE_IPT = ((1, "mort_rate_ipt", (0,)), (1, "mort_rate_ipt_mth", (0,)))
_ADE_PTIA = ((1, "ptia_rate", (0,)), (1, "ptia_rate_mth", (0,)))
_ADE_ITT = ((6, "itt_inception_rate", (0,)), (6, "itt_inception_rate_mth", (0,)))

#: Obsèques' reads on point 1 at t = 12, policy year 2, aged 51: the select uplift 1.30
#: and the improvement 0.99 both off 1.
_OBS = ((1, "mort_rate", (12,)), (1, "mort_rate_mth", (12,)))

#: The savings and retirement products' reads at t = 0: point 1, PER's point 1 on its
#: ``flat`` basis and point 2 on its ``table`` basis, and EC's point 8, the first with its
#: decrements on and a frame from issue.
_POINT_1 = ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))
_PER_TABLE = ((2, "mort_rate", (0,)), (2, "mort_rate_mth", (0,)))
_EC = ((8, "mort_rate", (0,)), (8, "mort_rate_mth", (0,)))

#: Each case: the S model; what it feeds, a ``Projection`` Reference by name or
#: ``(Data filename Reference, column)``; the value that takes the product past 1; and
#: the reads, ``(point, cell, arguments)``, each of which the feed reaches and caps.
CASES = [
    ("TD_FR_S", "sel_lapse_lambda", 1e6, _TD_DEATH),
    ("TD_FR_S", ("mort_table_file", "mort_rate"), 2.0, _TD_DEATH),
    ("TD_FR_S", "ptia_ratio", 1e6, _TD_PTIA),
    ("ADE_FR_S", "ipt_mort_factor", 1e6, _ADE_IPT),
    ("ADE_FR_S", "ptia_ratio", 1e6, _ADE_PTIA),
    ("ADE_FR_S", "selection_load", 1e6, _ADE_ITT),
    ("ADE_FR_S", ("itt_inception_file", "itt_inception_rate"), 1e6, _ADE_ITT),
    ("ADE_FR_S", ("franchise_file", "franchise_factor"), 1e6, _ADE_ITT),
    ("Obseques_FR_S", "mort_antiselect_load", 1e6, _OBS),
    ("Obseques_FR_S", "mort_improvement", -1e6, _OBS),
    ("Obseques_FR_S", ("select_table_file", "select_factor"), 1e6, _OBS),
    ("Obseques_FR_S", ("mort_table_file", "mort_rate"), 2.0, _OBS),
    ("Euro_FR_S", "mort_be_factor", 1e6, _POINT_1),
    ("UC_FR_S", "mort_be_factor", 1e6, _POINT_1),
    ("EC_FR_S", "mort_be_factor", 1e6, _EC),
    ("PER_FR_S", "mort_be_factor", 1e6, _PER_TABLE),
    ("PER_FR_S", ("model_point_file", "mort_rate_flat"), 2.0, _POINT_1),
]

#: The S models that cap no mortality or morbidity rate, and so have no case, each with
#: its reason.
NO_CAP = {
    "Dep_FR_S": (
        "its monthly rates are 1 - (1 - q)^(k/12) and 1 - exp(-i/12), which need no cap "
        "on valid inputs; its incidence floors keep S's form (FRLIB-SEC-PLAN.md §6.4) and "
        "its SEC model refuses inputs off their domains"),
    "Rente_FR_S": (
        "its rates are table lookups and the mix weight's blend, which its SEC model "
        "refuses outside [0, 1] rather than capping (FRLIB-SEC-PLAN.md §6.9)"),
}

#: S model -> what its reads rely on, each ``(point, cell, arguments, value)``: the
#: branch a read takes, or, where ``value`` is ``None``, a factor that a case reading it
#: does not feed and that must differ from 1 there.
PREMISES = {
    "TD_FR_S": (
        (1, "age", (0,), 58), (1, "age", (84,), 65), (1, "ptia_end_age", (), 65),
        (1, "ptia_rate", (84,), 0.0), (1, "sel_lapse_factor", (0,), None),
        (1, "sel_lapse_factor", (84,), None)),
    "ADE_FR_S": ((6, "franchise_factor", (), None),),
    "Obseques_FR_S": (
        (1, "age", (12,), 51), (1, "select_uplift", (12,), None),
        (1, "mort_improve_factor", (12,), None)),
    "EC_FR_S": ((8, "decrement_basis", (), "table"), (8, "proj_start", (), 0)),
    "PER_FR_S": ((1, "mort_basis", (), "flat"), (2, "mort_basis", (), "table")),
}


def _feed_id(feed):
    return feed if isinstance(feed, str) else ".".join(feed)


def _read(name):
    """``name`` read for the test, with its :data:`BACKGROUND` set, nothing computed."""
    model = mx.read_model(model_path(name), name=f"{name}_cap")
    try:
        for ref, value in BACKGROUND.get(name, {}).items():
            setattr(model.Projection, ref, value)
    except BaseException:
        model.close()
        raise
    return model


def _copy_with_column(src, dst, column, value):
    """Copy the CSV ``src`` to ``dst`` with every row's ``column`` set to ``value``.

    A NaN is written blank, as a missing input is, and pandas reads it back as NaN.  The
    other cells are copied as text, so every other value is read as the shipped file's.
    """
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    col = rows[0].index(column)
    for row in rows[1:]:
        row[col] = "" if math.isnan(value) else repr(value)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def _fed(tmp_path, name, feed, value):
    """``name`` read fresh, with ``feed`` set to ``value`` before anything is computed.

    A Reference is set on ``Projection``; a column is set in a copy of its table, which
    the ``Data`` filename Reference then names by its absolute path, so the shipped file
    is never written.
    """
    model = _read(name)
    try:
        if isinstance(feed, str):
            setattr(model.Projection, feed, value)
        else:
            file_ref, column = feed
            shipped = getattr(model.Data, file_ref)
            copy = tmp_path / shipped
            _copy_with_column(model_path(name).parent / shipped, copy, column, value)
            setattr(model.Data, file_ref, str(copy))
    except BaseException:
        model.close()
        raise
    return model


def _rates(tmp_path, name, feed, value, reads):
    """The rates ``reads`` names, on ``name`` read fresh with ``feed`` set to ``value``."""
    model = _fed(tmp_path, name, feed, value)
    try:
        return [getattr(projection(model, point), cell)(*args)
                for point, cell, args in reads]
    finally:
        model.close()


CASE_IDS = [f"{name}-{_feed_id(feed)}" for name, feed, _, _ in CASES]


def test_every_s_model_has_a_case_or_is_named_without_a_cap():
    """Each S model registered has a case above or is named in ``NO_CAP``, not both.

    And each named in ``NO_CAP`` says why it has no cap, and each case reads a rate: a case
    that read none would pass both its tests, each comparing an empty list with another,
    and count for its model here while it tested nothing.
    """
    s_models = {name for name in MODELS if not is_sec(name)}
    unread = [f"{name}-{_feed_id(feed)}" for name, feed, _, reads in CASES if not reads]
    assert not unread, f"cases that read no rate: {unread}"
    cased = {name for name, _, _, _ in CASES}
    named = set(NO_CAP)
    assert not named & cased, sorted(named & cased)
    assert named | cased == s_models, (
        f"without a case or a place in NO_CAP: {sorted(s_models - cased - named)}; "
        f"not a registered S model: {sorted((named | cased) - s_models)}")
    assert [name for name, why in NO_CAP.items()
            if not (isinstance(why, str) and why.strip())] == []


@pytest.mark.parametrize("name, feed, past_1, reads", CASES, ids=CASE_IDS)
def test_a_nan_that_reaches_the_cap_stays_nan(tmp_path, name, feed, past_1, reads):
    """With a NaN fed to the product, each rate is the float NaN, not the cap's 1.0."""
    rates = _rates(tmp_path, name, feed, float("nan"), reads)
    assert rates, "the case reads no rate"
    assert [type(r) is float and math.isnan(r) for r in rates] == [True] * len(rates), (
        list(zip(reads, rates)))


@pytest.mark.parametrize("name, feed, past_1, reads", CASES, ids=CASE_IDS)
def test_a_product_past_1_is_capped_at_the_float_1(tmp_path, name, feed, past_1, reads):
    """With the product taken past 1, each rate is the float 1.0, and not the int 1."""
    rates = _rates(tmp_path, name, feed, past_1, reads)
    assert rates, "the case reads no rate"
    assert [(type(r), r) for r in rates] == [(float, 1.0)] * len(rates), (
        list(zip(reads, rates)))


@pytest.mark.parametrize("name", sorted(PREMISES))
def test_the_reads_take_each_branch_with_every_unfed_factor_off_1(name):
    """Each premise of the reads holds on the model as :data:`BACKGROUND` sets it."""
    model = _read(name)
    try:
        for point, cell, args, value in PREMISES[name]:
            got = getattr(projection(model, point), cell)(*args)
            if value is None:
                assert got != 1.0, (point, cell, args, got)
            else:
                assert got == value, (point, cell, args, got)
    finally:
        model.close()


def test_td_s_capped_decrement_is_shared_between_death_and_ptia(tmp_path):
    """Where ``q_d + q_p`` passes 1, the decrement is 1 and the two shares add up to it.

    A PTIA ratio of a million caps the PTIA rate at 1, so the two rates sum past 1 and
    ``decr_rate`` caps the decrement: every life in force leaves through a claim in the
    month.  The monthly death and PTIA rates split it in the proportion of the uncapped
    rates, so they add up to the monthly decrement, 1, and the deaths and PTIA claims to
    the count in force; split on the capped decrement instead, they would add up to more.
    A NaN ratio reaches both shares.
    """
    model = _fed(tmp_path, "TD_FR_S", "ptia_ratio", 1e6)
    try:
        p = projection(model, 1)
        q_d, q_p = p.mort_rate(0), p.ptia_rate(0)
        assert q_p == 1.0 and q_d + q_p > 1.0
        assert (p.decr_rate(0), p.decr_rate_mth(0)) == (1.0, 1.0)
        q_dm, q_pm = p.mort_rate_mth(0), p.ptia_rate_mth(0)
        assert q_dm + q_pm == pytest.approx(1.0, rel=1e-15)
        assert q_dm / q_pm == pytest.approx(q_d / q_p, rel=1e-14)
        assert p.pols_death(0) + p.pols_ptia(0) == pytest.approx(p.pols_if(0), rel=1e-15)
        assert p.pols_if(1) == pytest.approx(0.0, abs=1e-15)
    finally:
        model.close()
    shares = _rates(tmp_path, "TD_FR_S", "ptia_ratio", float("nan"),
                    ((1, "mort_rate_mth", (0,)), (1, "ptia_rate_mth", (0,))))
    assert [type(r) is float and math.isnan(r) for r in shares] == [True, True], shares


def test_ade_s_inception_floor_reads_a_negative_table_rate_as_no_claim(tmp_path):
    """A negative table rate floors at the float 0.0, and so does its monthly rate."""
    rates = _rates(tmp_path, "ADE_FR_S", ("itt_inception_file", "itt_inception_rate"),
                   -1.0, _ADE_ITT)
    assert [(type(r), r) for r in rates] == [(float, 0.0)] * len(rates), rates
