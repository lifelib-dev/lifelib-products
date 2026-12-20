# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-contract projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.Immediate_KR_SEC.Projection` as ``data``. :mod:`~.Immediate_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many contracts
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/immediate_annuity/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Immediate_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Three of the tables are Immediate_KR_S's.** The mortality table, the charge table and the
crediting table are the files :mod:`~.Immediate_KR_S` reads, read here in place by
:mod:`~.Immediate_KR_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own; it sits beside :mod:`~.Immediate_KR_S`'s ``model_point_table.csv``, which this
model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

=========================  ==============================  ============================
Reference                  Cells                           File
=========================  ==============================  ============================
model_point_file           model_point_table()             model_point_table_sec.csv
mort_table_file            mort_lines(), mort_table()      mort_table.csv
charge_table_file          charge_table()                  charge_table.csv
crediting_table_file       crediting_table()               crediting_table.csv
=========================  ==============================  ============================

**The model point table is checked as it is read.** Six of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
opening state of a contract in payment, ``lives_if_init``, ``surr_if_init``,
``av_pp_init`` and ``annuity_pp_init``. :func:`model_point_table` refuses a table that
lacks one, repeats a ``point_id``, holds a count, a duration or a state no contract can
have, or a contract to be bought more than ``future_horizon_mth`` months after the
valuation date, 120 as shipped: future new business is written over a stated horizon, so
that no frame runs longer than the frame from inception plus that horizon. Set to 0, the
Reference refuses future new business altogether. It refuses, too, what
:mod:`~.Immediate_KR_S` projects without a word or meets only when a projection reaches it:
a code that names no payout shape, sex or retention basis; an age or a term that is not a
whole number below ``2**53`` in size, which :mod:`~.Immediate_KR_S` truncates with ``int``;
a single premium that is not a number above 0; a term the contract's menu does not write; a
surrender rate that is not a probability, or one on the life shape, which
:mod:`~.Immediate_KR_S` never reads; a contract in payment that owes nothing after the
valuation date; and an opening state that is not one :mod:`~.Immediate_KR_S` reaches. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it. Whether a point is still inside its frame at the valuation date, and
whether the contract issues its age and its premium, are rules of the product, which
``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``60.0`` is age 60, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it. The check of each table is in the
cell a projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`charge_rates` for the charge table;
and :func:`crediting_rates` for the crediting table. A read beyond the mortality table's
ages, a crediting basis the table lacks and a policy year past a basis's last band are
refused by the ``Projection`` cell that reads them, naming the point, where
:mod:`~.Immediate_KR_S`'s lookups raised ``KeyError`` or named no point.

.. rubric:: The mortality table is a construction, and there was no alternative

``mort_table.csv`` is :mod:`~.Immediate_KR_S`'s **[std]** construction of the
개인연금사망률: a Makeham law fitted exactly to the two published 개인연금사망률 anchors at
보험나이 60 and 70 and to the published 65세 기대여명, with ``qx = 1`` at the limiting age,
110. The 제10회 경험생명표 is produced by 보험개발원 and is **not published**, so it must
never be presented as it; :mod:`~.Immediate_KR_S`'s ``Data`` docstring gives the
construction.

.. rubric:: The charge and crediting tables

``charge_table.csv`` holds the one-off load, the 위험보험료, the commission and the
annuity-period charge by payout shape, one row each, and ``crediting_table.csv`` the
공시이율 and the duration-stepped 최저보증이율 by crediting basis, in half-open bands of
completed policy years, the declared rate uniform within a basis. Both are
:mod:`~.Immediate_KR_S`'s, sourced as its ``Data`` docstring says.
"""

from modelx.serialize.jsonvalues import *

_formula = None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def input_dir():
    """The directory holding the input CSVs: the model folder's parent.

    Inputs are *external* files, not data stored inside the model, so the model folder
    is pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Six columns are the in-force interface: ``policy_count``,
    the contracts the point stands for, and ``duration_mth``, the completed policy months
    at the valuation date, as in ``basiclife.BasicTerm_SE``, and the four of a point's
    opening state.  The rest are :mod:`~.Immediate_KR_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``,
    which record where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a contract in payment, 0 for one bought at the valuation date, negative for one
       bought later;
    5. no contract is bought more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. ``shape`` is life, inheritance or certain, ``sex`` M or F, and ``retention_basis``
       as_designed or as_ordered, on every point: :mod:`~.Immediate_KR_S` validates the
       retention basis only where it reads it, so text on a life point projected;
    7. ``age_at_entry`` and ``annuity_term`` are whole numbers, below ``2**53`` in size:
       :mod:`~.Immediate_KR_S` reads each with ``int``, which truncates 60.7 to 60;
    8. ``prem_pp`` is a number above 0, the premium every contract was bought with;
    9. ``annuity_term`` is one the contract writes (``product-spec.md``): a 연금지급기간 of
       5, 10, 15, 20 or 30 years on the certain shape, a 보험기간 of 10, 15, 20 or 30
       years on the inheritance shape, and a 보증지급기간 of 5 years or more on the life
       shape, a pure life annuity with no guarantee not being written;
    10. ``lapse_rate``, an annual surrender rate, is a number from 0 to 1: past 1 the
        monthly rate has no real value, which :mod:`~.Immediate_KR_S` projects as a
        complex number, and below 0 :mod:`~.Immediate_KR_S` reads it as 0;
    11. ``lapse_rate`` is 0 on the life shape, which cannot be surrendered and whose rate
        :mod:`~.Immediate_KR_S` never reads, so that a rate there projected unchanged
        (KRLIB-SEC-PLAN.md §6.10, *Decided* 8);
    12. ``lives_if_init`` and ``surr_if_init``, probabilities per contract, are numbers
        from 0 to 1;
    13. ``surr_if_init`` is 1 on the life shape, which :mod:`~.Immediate_KR_S` never
        decrements;
    14. a contract not yet in payment, ``duration_mth`` 0 or less, holds the state at
        inception: ``lives_if_init`` and ``surr_if_init`` 1;
    15. a contract in payment owes a payment after the valuation date: on the life shape
        its annuitant alive or its 보증지급기간 still running, ``duration_mth`` below
        ``12 annuity_term``; on the inheritance shape its annuitant alive and the contract
        not surrendered; on the certain shape the contract not surrendered.  Such a
        contract's last payment, or its death benefit, was paid before the valuation date;
    16. ``av_pp_init``, the fund at the valuation instant, is a finite number on a contract
        in payment;
    17. on the inheritance and certain shapes it is 0 or more, within a cent, a rounding
        below 0 at the end of the certain shape's term among the states
        :mod:`~.Immediate_KR_S` reaches; on the life shape the fund has no contractual
        role and runs negative by design, so any finite number is read;
    18. ``av_pp_init`` is blank on a contract not yet in payment, whose fund opens at the
        issue value, ``Projection.av_pp_issue``;
    19. ``annuity_pp_init``, the 연금월액 the 종신연금형 struck at commencement, is a
        number above 0 on a life contract in payment, and blank on every other point,
        whose strike, if any, is its inception's event at the valuation date's tables.
        It is read exactly where it is present (``Projection.annuity_pp``).
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "lives_if_init", "surr_if_init",
            "av_pp_init", "annuity_pp_init", "shape", "sex", "age_at_entry", "prem_pp",
            "annuity_term", "retention_basis", "crediting_basis", "lapse_rate")
    for column in read:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    count = pd.to_numeric(table["policy_count"], errors="coerce")    # noqa: F821
    bad = table.index[~((count >= 0) & (count < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: policy_count must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    months = pd.to_numeric(table["duration_mth"], errors="coerce")   # noqa: F821
    bad = table.index[~(months % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be a whole number of months; it "
                         f"is not at point_id {bad}")
    bad = table.index[~(months.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be below 2**53 months; it is not at "
                         f"point_id {bad}")
    horizon = future_horizon_mth                                     # noqa: F821
    if not horizon - horizon == 0.0:
        raise ValueError(f"future_horizon_mth must be a finite number of months, not "
                         f"{float(horizon)}")
    if not horizon % 1 == 0:
        raise ValueError(f"future_horizon_mth must be a whole number of months, not "
                         f"{float(horizon)}")
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not "
                         f"{int(horizon)}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, a "
                         f"contract bought at most {int(horizon)} months after the "
                         f"valuation date; it is not at point_id {bad}")
    for column, codes in (("shape", ("life", "inheritance", "certain")),
                          ("sex", ("M", "F")),
                          ("retention_basis", ("as_designed", "as_ordered"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("age_at_entry", "annuity_term"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
        ints[column] = v.astype("int64")
    premium = pd.to_numeric(table["prem_pp"], errors="coerce")       # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_pp must be a number above 0; it is not at "
                         f"point_id {bad}")
    term, shape = ints["annuity_term"], table["shape"]
    bad = table.index[(shape == "certain") & ~term.isin((5, 10, 15, 20, 30))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 5, 10, 15, 20 or 30 years on the "
                         f"certain shape; it is not at point_id {bad}")
    bad = table.index[(shape == "inheritance") & ~term.isin((10, 15, 20, 30))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 10, 15, 20 or 30 years on the "
                         f"inheritance shape; it is not at point_id {bad}")
    bad = table.index[(shape == "life") & ~(term >= 5)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 5 years or more on the life "
                         f"shape; it is not at point_id {bad}")
    lapse = pd.to_numeric(table["lapse_rate"], errors="coerce")      # noqa: F821
    bad = table.index[~((lapse >= 0) & (lapse <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not at "
                         f"point_id {bad}")
    bad = table.index[(shape == "life") & (lapse != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be 0 on the life shape, which cannot be "
                         f"surrendered; it is not at point_id {bad}")
    lives = pd.to_numeric(table["lives_if_init"], errors="coerce")   # noqa: F821
    kept = pd.to_numeric(table["surr_if_init"], errors="coerce")     # noqa: F821
    for column, v in (("lives_if_init", lives), ("surr_if_init", kept)):
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
    bad = table.index[(shape == "life") & (kept != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: surr_if_init must be 1 on the life shape, which cannot "
                         f"be surrendered; it is not at point_id {bad}")
    bad = table.index[(months <= 0) & ((lives != 1) | (kept != 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init and surr_if_init must be 1 on a contract "
                         f"not yet in payment, duration_mth 0 or less, the state at "
                         f"inception; it is not at point_id {bad}")
    paying = months > 0
    owing = ((shape == "life") & ((lives > 0) | (months < 12 * term))
             | (shape == "inheritance") & (lives > 0) & (kept > 0)
             | (shape == "certain") & (kept > 0))
    bad = table.index[paying & ~owing].tolist()
    if bad:
        raise ValueError(f"{name}: a contract in payment must owe a payment after the "
                         f"valuation date: its annuitant alive, or on the life shape its "
                         f"guarantee running, and not surrendered; it is not at point_id "
                         f"{bad}")
    fund = pd.to_numeric(table["av_pp_init"], errors="coerce")       # noqa: F821
    bad = table.index[paying & ~((fund > -float("inf")) & (fund < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a finite number on a contract in "
                         f"payment; it is not at point_id {bad}")
    bad = table.index[paying & (shape != "life") & ~(fund >= -0.01)].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be 0 or more, within a cent, on the "
                         f"inheritance and certain shapes; it is not at point_id {bad}")
    bad = table.index[~paying & table["av_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be blank on a contract not yet in "
                         f"payment, whose fund opens at the issue value; it is not at "
                         f"point_id {bad}")
    struck = paying & (shape == "life")
    annuity = pd.to_numeric(table["annuity_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[struck & ~((annuity > 0) & (annuity < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_pp_init must be a number above 0 on a life "
                         f"contract in payment, the annuity struck at commencement; it is "
                         f"not at point_id {bad}")
    bad = table.index[~struck & table["annuity_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_pp_init must be blank but on a life contract "
                         f"in payment; it is not at point_id {bad}")
    return table


def mort_lines():
    """*mort_table.csv* as the file holds it, unsorted, on a default index.

    Row ``n`` is the file's line ``n + 2``, the header line 1, so that
    :func:`mort_age_first` names a fault by the file's own lines, which the sorted
    :func:`mort_table` no longer knows.  The file is read here, once.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_table():
    """The annuitant mortality rates by sex and 보험나이, from *mort_table.csv*.

    :mod:`~.Immediate_KR_S`'s table, indexed by ``sex`` and ``age`` and sorted as
    :mod:`~.Immediate_KR_S` sorts it, built from :func:`mort_lines`, which reads the file;
    :func:`mort_age_first` checks it.  The 개인연금사망률 proxy, a **[std]** construction
    and **not** the 경험생명표.
    """
    return mort_lines().set_index(["sex", "age"]).sort_index()


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it, and :func:`mort_age_last`, before it reads
    the table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table as the file holds it, unsorted, the first that fails raising
    ``ValueError`` and naming the file's lines, the header line 1:

    1. each age is a whole number, read by its value, so ``60.0`` is 60, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a contract reaches, and
       the pricing at each age of its frame from inception.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Immediate_KR_S` reads it as certain death and below 0 it grows survival
       (KRLIB-SEC-PLAN.md §6.10, *S's own defects met*).
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_lines()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~(ages.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53 in size; it is not on line "
                         f"{bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = ages.astype("int64")
    faults = []
    for a in sorted(set(ages[ages < 0])):
        faults.append(f"age {a}, below 0, is on lines "
                      f"{lines[(ages == a).to_numpy()].tolist()}")
    kept = ages[ages >= 0]
    if kept.empty:
        raise ValueError(f"{name}: no line holds an age of 0 or more")
    first, last = int(kept.min()), int(kept.max())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        spans, expected = [], first
        for a in sorted(set(run.tolist())):
            if a > expected:
                spans.append([expected, a - 1])
            expected = a + 1
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first} to {last}, "
                         f"the table's first and last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_lines()["age"], errors="coerce")       # noqa: F821
    return int(ages.max())


def charge_table():
    """The expense load, risk premium and commission by payout shape, from
    *charge_table.csv*.

    Indexed by ``shape``.  :mod:`~.Immediate_KR_S`'s reader, unchanged;
    :func:`charge_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / charge_table_file, index_col="shape")          # noqa: F821


def charge_rates():
    """The charge table, indexed by ``shape``, the table checked first.

    ``Projection.charge_basis`` reads the point's row of it, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``shape`` is life, inheritance or certain, and each of the three is on exactly
       one line, every fault named in one message: a point may hold any shape, and reads
       its own row;
    2. each of ``acq_charge_rate``, ``admin_charge_rate``, ``risk_prem_rate``,
       ``comm_rate``, ``acq_expense_rate`` and ``annuity_charge_rate`` is a number from 0
       to 1, a share of an amount;
    3. each ``db_rate``, the 사망보험금 as a share of the single premium, is a number, zero
       or more;
    4. on each line the load and the 위험보험료 leave a fund at inception above 0, ``1 -
       (acq_charge_rate + admin_charge_rate) - risk_prem_rate > 0``, in
       ``Projection.av_pp_issue``'s own order.
    """
    name = charge_table_file                                         # noqa: F821
    tbl = charge_table().reset_index()
    lines = tbl.index + 2
    shapes = ("life", "inheritance", "certain")
    faults = []
    bad = lines[(~tbl["shape"].isin(shapes)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no shape")
    for s in shapes:
        at = (tbl["shape"] == s).to_numpy()
        if at.sum() != 1:
            faults.append(f"shape {s} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the shapes must be life, inheritance and certain, one "
                         f"line each; " + "; ".join(faults))
    shares = {}
    for column in ("acq_charge_rate", "admin_charge_rate", "risk_prem_rate", "comm_rate",
                   "acq_expense_rate", "annuity_charge_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        shares[column] = v
    v = pd.to_numeric(tbl["db_rate"], errors="coerce")               # noqa: F821
    bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: db_rate must be a number, zero or more; it is not on "
                         f"line {bad}")
    left = (1.0 - (shares["acq_charge_rate"] + shares["admin_charge_rate"])
            - shares["risk_prem_rate"])
    bad = lines[(~(left > 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: acq_charge_rate, admin_charge_rate and risk_prem_rate "
                         f"must leave a fund at inception above 0, their sum below 1; "
                         f"they do not on line {bad}")
    return charge_table()


def crediting_table():
    """The 공시이율 and the duration-stepped 최저보증이율, from *crediting_table.csv*.

    Read **without** an index, as :mod:`~.Immediate_KR_S` reads it: each row gives a
    half-open band ``[dur_from, dur_to)`` in completed policy years and the 최저보증이율
    that applies in it, beside the declared rate, uniform across the bands of a basis.
    :mod:`~.Immediate_KR_S`'s reader, unchanged; :func:`crediting_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / crediting_table_file)                          # noqa: F821


def crediting_rates():
    """The crediting table, on a default index, the table checked first.

    ``Projection.decl_rate`` and ``Projection.min_guar_rate_py`` read it, so a table they
    cannot read is refused before any rate of it is, where :mod:`~.Immediate_KR_S` checked
    only the declared rate's uniformity, on every read, and met a gap in a basis's bands
    only in the month a projection reached it.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``basis_id`` is text, a key a model point names;
    2. each of ``dur_from`` and ``dur_to`` is a whole number, read by its value, below
       ``2**53`` in size;
    3. each band is ``dur_from`` 0 or more and ``dur_to`` above it;
    4. each basis's bands, in ``dur_from``'s order, run from 0 without a gap or an
       overlap, each from the one before's ``dur_to``, every fault named in one message,
       so that a policy year falls in one band or none, whatever the lines' order;
    5. each ``decl_rate`` and ``min_guar_rate`` is a number above -1, a domain chosen:
       at -1 or below the monthly rate ``(1 + i)^(1/12) - 1`` has no real value, or the
       discount divides by zero;
    6. each basis's ``decl_rate`` is the same on every band, to 12 decimal places,
       :mod:`~.Immediate_KR_S`'s own test of it.
    """
    name = crediting_table_file                                      # noqa: F821
    tbl = crediting_table()
    lines = tbl.index + 2
    bad = lines[(~tbl["basis_id"].map(lambda v: isinstance(v, str))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: basis_id must be text; it is not on line {bad}")
    keys = {}
    for column in ("dur_from", "dur_to"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~(v % 1 == 0)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on line "
                             f"{bad}")
        bad = lines[(~(v.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not on "
                             f"line {bad}")
        keys[column] = v.astype("int64")
    low, high = keys["dur_from"], keys["dur_to"]
    bad = lines[(~((low >= 0) & (high > low))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each band must run from a dur_from of 0 or more to a "
                         f"dur_to above it; it does not on line {bad}")
    faults = []
    for basis in sorted(set(tbl["basis_id"])):
        at = (tbl["basis_id"] == basis).to_numpy()
        expected = 0
        for i in sorted(range(len(tbl)), key=lambda i: (int(low.iloc[i]), i)):
            if not at[i]:
                continue
            start, end = int(low.iloc[i]), int(high.iloc[i])
            if start > expected:
                faults.append(f"basis {basis} has no band from {expected} to {start}")
            elif start < expected:
                faults.append(f"basis {basis}'s band on line {int(lines[i])} overlaps the "
                              f"band before it, to {expected}")
            expected = max(expected, end)
    if faults:
        raise ValueError(f"{name}: each basis's bands must run from 0 without a gap or an "
                         f"overlap; " + "; ".join(faults))
    for column in ("decl_rate", "min_guar_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v > -1) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above -1; it is not on "
                             f"line {bad}")
    for basis in sorted(set(tbl["basis_id"])):
        rows = tbl[tbl["basis_id"] == basis]
        values = set(round(float(v), 12) for v in rows["decl_rate"])
        if len(values) != 1:
            raise ValueError(f"{name}: decl_rate must be the same on every band of a "
                             f"basis; it is not on basis {basis}, lines "
                             f"{(rows.index + 2).tolist()}")
    return tbl


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

charge_table_file = "charge_table.csv"

crediting_table_file = "crediting_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
