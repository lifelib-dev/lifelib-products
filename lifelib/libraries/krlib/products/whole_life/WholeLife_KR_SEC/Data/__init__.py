# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.WholeLife_KR_SEC.Projection` as ``data``. :mod:`~.WholeLife_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/whole_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``WholeLife_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Two of the tables are WholeLife_KR_S's.** The mortality table and the lapse table are the
files :mod:`~.WholeLife_KR_S` reads, read here in place by :mod:`~.WholeLife_KR_S`'s own
readers: one copy of each table serves both models, so an edit to one reaches both. The
model point table, ``model_point_table_sec.csv``, and the 부활 (*buhwal*, reinstatement)
pipeline, ``reinstate_pipeline_sec.csv``, are this model's own; the first sits beside
:mod:`~.WholeLife_KR_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

========================  ==========================  ==============================
Reference                 Cells                       File
========================  ==========================  ==============================
model_point_file          model_point_table()         model_point_table_sec.csv
reinstate_pipeline_file   reinstate_pipeline()        reinstate_pipeline_sec.csv
mort_table_file           mort_table()                mort_table.csv
lapse_table_file          lapse_table()               lapse_table.csv
========================  ==========================  ==============================

**The model point table is checked as it is read.** Its in-force interface is
``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``; the opening state
of a point in force, ``pols_waived_init``, ``loan_pp_init`` and ``pol_val_init``; and the
basis fixed at issue, ``prem_int_rate``, ``min_guar_rate`` and ``loan_spread``, where
:mod:`~.WholeLife_KR_S` holds one Reference of each name for the whole block.
:func:`model_point_table` refuses a table that lacks a column a formula reads, repeats a
``point_id``, holds a count, a duration or a state no policy can have, or a policy to be
issued more than ``future_horizon_mth`` months after the valuation date, 120 as shipped:
future new business is written over a stated horizon, so that no frame runs longer than
cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.WholeLife_KR_S` projects without a word or meets
only when a projection reaches it: a code that names no sex, crediting basis or lapse
basis; an age, a term, a year or a count that is not a finite whole number below ``2**53``
in size; a rate that is blank, text, infinite or outside its range, each a switch
:mod:`~.WholeLife_KR_S` compares with 0, so that a blank, comparing false both ways, would
turn a module on in one cell and off in the next; a payment term or a sum assured the
contract does not write; a loan drawn at or before the 감액's anniversary, which
:mod:`~.WholeLife_KR_S` nets twice before it and lends against the unreduced value at it;
and an opening state that is not the one :mod:`~.WholeLife_KR_S` reaches. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it.

**The 부활 pipeline is checked as it is read.** :func:`reinstate_pipeline` refuses a
companion row for a point the table lacks, at a lag that predates issue or passes the
12-month lag, on a point without the 부활 module, twice for one point and lag, or with lives
that are not a number, zero or more. Whether a point holds every lag it reads is
``Projection.proj_len``'s to say, from :func:`reinstate_pipeline_count` and
:func:`reinstate_pipeline_last`, which name the point. Whether a point is still in cover at
the valuation date, and whether the contract issues its age and sum assured, are rules of
the product too, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file,
the column and its lines, whether or not a point reads it: ``Projection.mort_rate`` caps
the annual rate with ``min``, which keeps its first argument unless a later one compares
smaller, and no comparison with NaN holds, so the cap is written with its bound second and
a NaN would stay NaN; but an infinity is a number, which the cap reads as 1, certain death.
The check of each table is in the cell a projection asks before it reads the table:
:func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table, and
:func:`lapse_bases` for the lapse table. A read beyond the mortality table's ages is refused
by the ``Projection`` cell that reads it, naming the point, where
:mod:`~.WholeLife_KR_S`'s lookup raised ``KeyError``.

.. rubric:: The mortality table is a construction, and the reason is that Korea publishes
   no table at all

``mort_table.csv`` is :mod:`~.WholeLife_KR_S`'s **[std]** construction: the industry table,
the **제10회 경험생명표** of 보험개발원, is **not published in full** [REG-R33] [REG-R34],
so the table is anchored at 보험나이 20, 40 and 60 on the mean of the only two Korean insured
mortality rates in the public domain, the sample 적용위험률 grids one carrier [S2] and a
second [S8] print in their 상품요약서, log-linear between the anchors, and above 60 a
Gompertz with a quadratic deceleration term solved so that the 65세 기대여명 is 23.7 years
(male) and 27.1 (female) [REG-R38] [REG-R33] and ``q`` reaches 1 at the terminal age ω =
115. :mod:`~.WholeLife_KR_S`'s ``Data`` docstring gives the construction. **No row of this
file is a 경험생명표 value and the table must never be presented as one.** To swap in a
company basis, replace ``mort_table.csv`` with a same-schema file, or point
``mort_table_file`` at a different name, and clear the cache; the change reaches
:mod:`~.WholeLife_KR_S` too, which reads the same file.

The lapse file is a standardization end to end. ``lapse_table.csv`` holds the two bases the
November 2024 계리가정 decision puts side by side — the log-linear 원칙모형 converging on
0.1% at 납입완료 with an 0.8% ultimate rate [REG-R27], and a level comparison basis — as
three parameters each, because the convergence point is 납입완료 and that is a model point
attribute.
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

    Inputs are *external* files, not data stored inside the model, so the model folder is
    pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Two columns are the in-force interface, ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; three are a point's opening state, and three the basis fixed
    at issue.  The rest are :mod:`~.WholeLife_KR_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``policy_id``, ``row_kind``, ``source_policy_id`` and
    ``source_mth``, which label the point and record where the generator took each shipped
    row from, and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. ``sex`` is M or F, ``int_basis`` fixed or linked, and ``lapse_basis`` loglinear or
       flat, the lapse table's two bases;
    7. ``issue_age``, ``prem_term``, ``loan_year`` and ``reduce_year`` are whole numbers,
       below ``2**53`` in size, each of which :mod:`~.WholeLife_KR_S` reads with ``int``,
       which would cut a fraction without a word;
    8. ``sum_assured`` and ``premium_annual`` are numbers above 0, the cover every policy in
       force holds and the premium it pays;
    9. ``cv_floor_ratio``, ``prem_susp_ratio``, ``waiver_rate``, ``loan_util``,
       ``bonus_rate`` and ``reinstate_rate`` are numbers from 0 to 1, and ``reduce_frac``
       from 0 to below 1: each a share or a probability, and each module's switch, which
       :mod:`~.WholeLife_KR_S` compares with 0, so that a blank, NaN, comparing false both
       ways, would turn its module on in one cell and off in the next; past 1 the waiver's
       monthly rate has no real value, the 부활 would take back more than lapsed, and the
       loan's elected share would be cut to 1 by its cap;
    10. ``mort_be_factor`` is a number, 0 or more: below 0 it would grow the count in force
        with every check passing;
    11. ``prem_int_rate``, ``min_guar_rate``, ``loan_spread`` and ``decl_rate`` are numbers,
        0 or more: the basis fixed at issue, and the declared rate, each a domain chosen;
    12. ``prem_term`` is one the contract writes (``product-spec.md``): 0, 전기납, or 5, 7,
        10, 15, 20 or 30 years, or a 세납 term running from issue to age 60, 65 or 70,
        ``issue_age + prem_term``;
    13. ``sum_assured`` is a whole number of 1,000,000 won, the contract's unit;
    14. ``loan_year`` is 0, no loan, or 2 or more, the draw being made off the value at the
        anniversary it opens, and ``reduce_year`` is 0 or more, as :mod:`~.WholeLife_KR_S`
        refuses each when the projection reads it;
    15. no point draws its loan at or before its 감액's anniversary, ``loan_year <=
        reduce_year + 1`` where both modules are on (``loan_util``, ``loan_year``,
        ``reduce_year`` and ``reduce_frac`` above 0): before it :mod:`~.WholeLife_KR_S`
        pays the reduction net of a share of the loan and keeps the whole balance against
        the reduced contract, netting it twice; and at it, the start of policy year
        ``reduce_year + 1``, the loan is drawn off the value of month-end ``12
        reduce_year``, before the reduction the policyholder has just been paid, so that
        it lends against the unreduced value (KRLIB-SEC-PLAN.md §6.2, *Decided* 3, as M3's
        review found it);
    16. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values of its
        opening state, 0 in ``pols_waived_init``, ``loan_pp_init`` and ``pol_val_init``;
    17. ``pols_waived_init`` is a number, zero or more, and 0 where ``waiver_rate`` is 0, no
        policy ever entering the 납입면제 strand;
    18. ``loan_pp_init`` is a number, zero or more, and 0 where :mod:`~.WholeLife_KR_S`
        holds the balance 0 entering the valuation month: without the loan module
        (``loan_util`` or ``loan_year`` 0); at or before the draw month, ``duration_mth``
        at most ``12 (loan_year - 1)``, where the draw is month 0's event or a later one;
        and on a 무해지 point, ``cv_floor_ratio`` 0, whose draw fell inside 납입기간, or on
        a 전기납 one, there having been no value to lend against;
    19. ``pol_val_init`` is a finite number, of either sign, as :mod:`~.WholeLife_KR_S`
        reaches a negative 금리연동형 account by design; ``Projection.proj_len`` holds a
        금리확정형 point's to its prospective value.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "sex", "issue_age", "sum_assured",
            "prem_term", "premium_annual", "cv_floor_ratio", "prem_susp_ratio", "int_basis",
            "decl_rate", "lapse_basis", "waiver_rate", "loan_util", "loan_year",
            "bonus_rate", "reduce_year", "reduce_frac", "reinstate_rate", "mort_be_factor",
            "prem_int_rate", "min_guar_rate", "loan_spread", "pols_waived_init",
            "loan_pp_init", "pol_val_init")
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
                         f"policy issued at most {int(horizon)} months after the valuation "
                         f"date; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")),
                          ("int_basis", ("fixed", "linked")),
                          ("lapse_basis", ("loglinear", "flat"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("issue_age", "prem_term", "loan_year", "reduce_year"):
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
    for column in ("sum_assured", "premium_annual"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0; it is not at "
                             f"point_id {bad}")
    rates = {}
    for column in ("cv_floor_ratio", "prem_susp_ratio", "waiver_rate", "loan_util",
                   "bonus_rate", "reinstate_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        rates[column] = v
    v = pd.to_numeric(table["reduce_frac"], errors="coerce")         # noqa: F821
    bad = table.index[~((v >= 0) & (v < 1))].tolist()
    if bad:
        raise ValueError(f"{name}: reduce_frac must be a number from 0 to below 1; it is "
                         f"not at point_id {bad}")
    rates["reduce_frac"] = v
    v = pd.to_numeric(table["mort_be_factor"], errors="coerce")      # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: mort_be_factor must be a number, 0 or more; it is not "
                         f"at point_id {bad}")
    for column in ("prem_int_rate", "min_guar_rate", "loan_spread", "decl_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not at "
                             f"point_id {bad}")
    term = ints["prem_term"]
    to_age = (term > 0) & (ints["issue_age"] + term).isin((60, 65, 70))
    bad = table.index[~(term.isin((0, 5, 7, 10, 15, 20, 30)) | to_age)].tolist()
    if bad:
        raise ValueError(f"{name}: prem_term must be 0, 5, 7, 10, 15, 20 or 30, or run "
                         f"from issue to age 60, 65 or 70; it is not at point_id {bad}")
    cover = pd.to_numeric(table["sum_assured"], errors="coerce")     # noqa: F821
    bad = table.index[~(cover % 1000000 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: sum_assured must be a whole number of 1,000,000 won; "
                         f"it is not at point_id {bad}")
    bad = table.index[(ints["loan_year"] < 0) | (ints["loan_year"] == 1)].tolist()
    if bad:
        raise ValueError(f"{name}: loan_year must be 0 or 2 or more; it is not at "
                         f"point_id {bad}")
    bad = table.index[ints["reduce_year"] < 0].tolist()
    if bad:
        raise ValueError(f"{name}: reduce_year must be 0 or more; it is not at point_id "
                         f"{bad}")
    loan = (rates["loan_util"] > 0) & (ints["loan_year"] > 0)
    reduce = (ints["reduce_year"] > 0) & (rates["reduce_frac"] > 0)
    bad = table.index[loan & reduce
                      & (ints["loan_year"] <= ints["reduce_year"] + 1)].tolist()
    if bad:
        raise ValueError(f"{name}: a point may not draw its loan at or before its 감액's "
                         f"anniversary, loan_year at most reduce_year + 1, which "
                         f"WholeLife_KR_S nets twice before it and lends against the "
                         f"unreduced value at it; it does at point_id {bad}")
    state = {}
    for column in ("pols_waived_init", "loan_pp_init", "pol_val_init"):
        state[column] = pd.to_numeric(table[column], errors="coerce")  # noqa: F821
    for column in ("pols_waived_init", "loan_pp_init", "pol_val_init"):
        bad = table.index[(months <= 0) & (state[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a policy not yet in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
    waived = state["pols_waived_init"]
    bad = table.index[~((waived >= 0) & (waived < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    bad = table.index[(rates["waiver_rate"] == 0) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be 0 where waiver_rate is 0, no "
                         f"policy entering the waived strand; it is not at point_id {bad}")
    balance = state["loan_pp_init"]
    bad = table.index[~((balance >= 0) & (balance < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    draw = 12 * (ints["loan_year"] - 1)
    suppressed = (rates["cv_floor_ratio"] == 0) & ((term == 0) | (draw < 12 * term))
    none = ~loan | (months <= draw) | suppressed
    bad = table.index[none & (balance != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be 0 without the loan module, at or "
                         f"before the draw month, and on a no-surrender-value point whose "
                         f"draw fell inside its premium term; it is not at point_id {bad}")
    account = state["pol_val_init"]
    bad = table.index[~((account > -float("inf")) & (account < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: pol_val_init must be a finite number; it is not at "
                         f"point_id {bad}")
    return table


def reinstate_pipeline():
    """The 부활 pipeline of each reinstatement point in force, from
    *reinstate_pipeline_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row for each of
    the last ``min(12, duration_mth)`` policy months of a point in force with the 부활
    module: ``lag`` ``k`` is the policy month ``k`` months before the valuation date, and
    ``pols_lapse_init`` that month's lapses, both strands', counted as the policies are,
    as ``policy_count`` counts them, measured at the valuation instant, before month 0's
    부활.  A share ``reinstate_rate`` of lag ``k`` returns to the paying strand at the start
    of month ``12 - k``.  It is not a ratio to the count in force, so a point that counts no
    policy in force at the valuation instant still carries the lapses it may yet take back.
    ``point_id`` is the only key to a point, and nothing else in the file names one.  The
    12 is :mod:`~.WholeLife_KR_S`'s literal lag, not a Reference, so this checks every lag
    against it; whether a point holds all of them is ``Projection.proj_len``'s to say.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the three columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to 12 and to its point's ``duration_mth``: no lapse predates issue,
       none is past the 12-month lag, by which it has returned or been paid, and a point
       not yet in force holds none;
    6. its point is a reinstatement point, ``reinstate_rate`` above 0: on any other no lapse
       returns, and :mod:`~.WholeLife_KR_S` keeps no pipeline;
    7. ``pols_lapse_init`` is a number, zero or more: lives counted as the policies are.
    """
    name = reinstate_pipeline_file                                   # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "pols_lapse_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "lag"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~(v % 1 == 0)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on "
                             f"line {bad}")
        bad = (table.index[~(v.abs() < 2.0 ** 53)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()
    known = keys["point_id"].isin(model_points.index)
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["lag"]])  # noqa: F821
    faults = []
    for p, k in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["lag"] == k)] + 2).tolist()
        faults.append(f"point_id {p} lag {k} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and lag must have one row; "
                         + "; ".join(faults))
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    life = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= 12)
                         & (keys["lag"] <= life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to 12 and to its point's "
                         f"duration_mth, the months since issue at the valuation date; it "
                         f"is not on line {bad}")
    rate = pd.to_numeric(model_points["reinstate_rate"], errors="coerce")  # noqa: F821
    held = rate.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~(held > 0)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: a point without the 부활 module, reinstate_rate 0, "
                         f"holds no pipeline; a line names one on line {bad}")
    v = pd.to_numeric(table["pols_lapse_init"], errors="coerce")     # noqa: F821
    bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: pols_lapse_init must be a number, zero or more; it is "
                         f"not on line {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"], pols_lapse_init=v)
    return out.set_index(["point_id", "lag"]).sort_index()


def reinstate_pipeline_count():
    """The number of lags *reinstate_pipeline_sec.csv* holds for each point, a Series by
    ``point_id``, 0 where the file holds none.

    Read from :func:`reinstate_pipeline`, which checks the file first.
    ``Projection.proj_len`` asks it, with :func:`reinstate_pipeline_last`, whether a point
    holds exactly the lags it reads.
    """
    held = reinstate_pipeline().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def reinstate_pipeline_last():
    """The last lag *reinstate_pipeline_sec.csv* holds for each point, a Series by
    ``point_id``, 0 where the file holds none.

    Read from :func:`reinstate_pipeline`, which checks the file first and refuses a lag
    below 1 or held twice.  So a point whose last lag equals its count holds lags 1 to that
    count, one each, which is what ``Projection.proj_len`` asks.
    """
    lags = reinstate_pipeline().reset_index().groupby("point_id")["lag"].max()
    return lags.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """The mortality rates by sex and attained 보험나이, from *mort_table.csv*.

    :mod:`~.WholeLife_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std]** construction anchored on the two carriers' disclosed 적용위험률 grids [S2]
    [S8] and calibrated to the insured 65세 기대여명 implied by [REG-R38] and [REG-R33];
    **not** the 제10회 경험생명표.  The rate is a death rate alone: the disability trigger on
    a Korean 종신보험 waives the premium instead, which is a separate state.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.omega_age`` ask it, and
    :func:`mort_age_last`, before they read the table, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a policy reaches,
       and the account at each month to the end of cover.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap;
    5. each sex has a rate of 1 at some age, its terminal age, ``Projection.omega_age``,
       where cover ends: without one a whole-life frame has no end.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table().reset_index()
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
    lacking = [s for s in ("M", "F")
               if not (rates[(tbl["sex"] == s).to_numpy()] == 1).any()]
    if lacking:
        raise ValueError(f"{name}: each sex must reach a mort_rate of 1, its terminal age; "
                         f"sex {' and '.join(lacking)} does not")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def lapse_table():
    """The lapse-rate parameters by basis, from *lapse_table.csv*.

    Two rows, indexed by ``lapse_basis``: ``loglinear``, the FSS 원칙모형 of the November
    2024 계리가정 decision [REG-R27], and ``flat``, the level comparison basis the same
    guidance obliges an insurer to disclose against it.  :mod:`~.WholeLife_KR_S`'s reader,
    unchanged; :func:`lapse_bases` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="lapse_basis")     # noqa: F821


def lapse_bases():
    """The lapse-rate parameters, indexed by ``lapse_basis``, the table checked first.

    ``Projection.lapse_rate_base`` reads the point's row of it, so a table it cannot read is
    refused before any rate of it is, where :mod:`~.WholeLife_KR_S` read the table by
    ``.loc`` in every call.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. each ``lapse_basis`` is loglinear or flat, the codes the model point table holds, and
       each of the two is on exactly one line, every fault named in one message;
    2. each of ``first_year_rate``, ``completion_rate`` and ``ultimate_rate`` is a number
       from 0 to 1, a probability: past 1 the monthly rate has no real value, and
       :mod:`~.WholeLife_KR_S` raises a ``TypeError`` comparing a complex rate with its cap.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    bases = ("loglinear", "flat")
    faults = []
    bad = lines[(~tbl["lapse_basis"].isin(bases)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no basis")
    for b in bases:
        at = (tbl["lapse_basis"] == b).to_numpy()
        if at.sum() != 1:
            faults.append(f"lapse_basis {b} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the bases must be loglinear and flat, one line each; "
                         + "; ".join(faults))
    for column in ("first_year_rate", "completion_rate", "ultimate_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
    return lapse_table()


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

reinstate_pipeline_file = "reinstate_pipeline_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
