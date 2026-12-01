# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.WholeLife_JP_SEC.Projection` as ``data``. :mod:`~.WholeLife_JP_SEC.Projection`
is parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with
its own cells cache; if the readers lived there, every model point would re-read every
file. Holding them in an unparameterized Space reads each file once no matter how many
policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/whole_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``WholeLife_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Two of the tables are WholeLife_JP_S's.** The mortality table and the lapse table are
the files :mod:`~.WholeLife_JP_S` reads, read here in place by :mod:`~.WholeLife_JP_S`'s
own readers: one copy of each table serves both models, so an edit to one reaches both.
The model point table, ``model_point_table_sec.csv``, and the APL cohorts,
``apl_cohort_sec.csv``, are this model's own; the first sits beside
:mod:`~.WholeLife_JP_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
apl_cohort_file         apl_cohort()                apl_cohort_sec.csv
mort_table_file         mort_table()                mort_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Eight of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``;
the basis fixed at issue, ``i_cv``, ``acq_dedn_rate`` and ``i_std``, which
:mod:`~.WholeLife_JP_S` holds as References; and the opening state of a point in force,
``loan_pp_prev_anniv_init``, ``loan_pp_init`` and ``pua_sum_assured_init``.
:func:`model_point_table` refuses a table that lacks one, repeats a ``point_id``, holds a
count, a duration, a basis or a state no policy can have, or a policy to be issued more
than ``future_horizon_mth`` months after the valuation date, 120 as shipped. It refuses,
too, what :mod:`~.WholeLife_JP_S` projects without a word or meets only when a projection
reaches it: a flag that is not True or False, since ``bool`` of a blank is True; a code
that names no sex or dividend basis; a premium term or a sum assured the contract does not
write (``product-spec.md``, [S5]); a rate outside its range, among them a blank or
negative ``mort_adj``, a blank or negative ``lapse_spike``, and a ``default_rate`` past 1;
and a 契約者貸付 drawn before a 払済保険 conversion, which :mod:`~.WholeLife_JP_S` nets
twice. The checks run in turn, and the first that fails raises, naming the missing column
or every point that fails it.

**The APL cohorts are checked as they are read.** :func:`apl_cohort` refuses a companion
row for a point the table lacks or that does not elect the APL, at an entry anniversary
the point had not reached before the valuation month, twice for one point and
anniversary, or with a count or a balance that is not a number, zero or more. Which
anniversaries a point holds is a rule of the product, since the last a premium is due is
``Projection.prem_end``, so ``Projection.proj_len`` checks it, from
:func:`apl_cohort_count` and :func:`apl_cohort_last`.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, is refused, naming the file, the column and its lines; so are keys that repeat or
leave a gap the projection would read. A value that is blank, text, infinite or outside
its range is refused, naming the file, the column and its lines, whether or not a point
reads it: ``Projection.mort_rate`` caps the annual rate with ``min``, its bound second, so
a NaN would stay NaN, but an infinity is a number, which the cap reads as 1. The check of
each table is in the cell a projection asks before it reads the table:
:func:`mort_age_first` for the mortality table, and :func:`lapse_last_year` for the lapse
table. A read beyond the mortality table's ages is refused by the one ``Projection`` cell
that reads it, naming the point, where :mod:`~.WholeLife_JP_S`'s lookup raised
``KeyError``.

.. rubric:: The mortality table is a construction, and the reason is the licence

``mort_table.csv`` is :mod:`~.WholeLife_JP_S`'s **[std] construction**, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.WholeLife_JP_S`'s ``Data`` docstring
gives the construction. To swap in a company basis, replace ``mort_table.csv`` with a
same-schema file, or point ``mort_table_file`` at a different name, and clear the cache;
the change reaches :mod:`~.WholeLife_JP_S` too, which reads the same file.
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

    Indexed by ``point_id``.  Eight columns are the in-force interface: ``policy_count``,
    the paying cohort, and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; ``i_cv``, ``acq_dedn_rate`` and ``i_std``, the
    basis fixed at issue; and the three of a point's opening state.  The rest are
    :mod:`~.WholeLife_JP_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. the eight in-force columns are present;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused;
    6. each of ``low_cv``, ``apl_elected`` and ``dyn_lapse`` is True or False, 1 or 0.
       :mod:`~.WholeLife_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` among it, True too, so one bad cell would switch
       a module on without a word;
    7. ``sex`` is M or F, and ``dividend_type`` none or five_year;
    8. ``issue_age``, ``prem_term``, ``pua_year`` and ``pol_loan_year`` are finite numbers
       below ``2**53`` in size, which :mod:`~.WholeLife_JP_S` reads with ``int``;
    9. ``pua_year`` and ``pol_loan_year`` are 0 or 2 or more, the anniversary opening the
       year being ``pua_year - 1`` and ``pol_loan_year - 1``, as
       :mod:`~.WholeLife_JP_S` holds them on first read;
    10. ``sum_assured`` is a number from ¥2,000,000 to ¥50,000,000 in ¥1,000,000 units, the
        contract's band [S5], and ``premium_annual`` a number above 0;
    11. ``prem_term`` is a premium term the contract writes [S5]: 0, 終身払; 5, 10, 15 or
        20, 年満了, the last at an issue age of 75 or less; or a 歳満了 term ending at
        attained age 50, 55, 60, 65, 70, 75 or 80 and ten years or more; a five-year term
        on a sum assured of ¥10,000,000 or more;
    12. ``low_cv_rate`` is a number above 0 and at most 1, and 1 where ``low_cv`` is
        False, as :mod:`~.WholeLife_JP_S` holds it on first read;
    13. ``default_rate``, ``pol_loan_util`` and ``lapse_spike`` are numbers from 0 to 1:
        :mod:`~.WholeLife_JP_S` reads a default rate past 1 as a negative paying count, a
        negative one as off, a negative surge as lives returning, and a blank as NaN;
        ``mort_adj`` is a finite number, 0 or more;
    14. ``i_cv`` and ``i_std`` are finite numbers, 0 or more: no 算出方法書 of the
        product's took a negative rate, and at one the value can pass the sum assured, so
        that the death benefit net of a loan within the value would be floored, a state
        no contract reaches; and ``acq_dedn_rate`` is a number from 0 to 1;
    15. ``loan_pp_prev_anniv_init`` and ``loan_pp_init`` are finite numbers, 0 or more;
    16. a point not yet in force, ``duration_mth`` 0 or less, holds no 契約者貸付, and a
        point valued on an anniversary holds its two balances equal, that anniversary's
        draw being month 0's event;
    17. the 契約者貸付 is 0 at both instants on a point that draws none and before its draw
        anniversary, ``pol_loan_year - 1``, its year-opening balance 0 in the policy year
        of the draw, and its two balances equal in every later year;
    18. ``pua_sum_assured_init``, the 払済保険金額, is a finite number, 0 or more, on a point
        whose conversion was made before the valuation month, ``duration_mth`` above ``12
        (pua_year - 1)``, and blank on every other point, whose conversion, if any, is
        month 0's event or later;
    19. no 契約者貸付 is drawn before a 払済保険 conversion, ``pol_loan_year`` below
        ``pua_year``: :mod:`~.WholeLife_JP_S` converts on the value net of the loan and
        keeps the loan, netting it twice (JPLIB-SEC-PLAN.md §6.3).
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name, index_col="point_id")    # noqa: F821
    for column in ("policy_count", "duration_mth", "i_cv", "acq_dedn_rate", "i_std",
                   "loan_pp_prev_anniv_init", "loan_pp_init", "pua_sum_assured_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")

    def number(column):
        return pd.to_numeric(table[column], errors="coerce")         # noqa: F821

    def refuse(bad, what):
        points = table.index[bad].tolist()
        if points:
            raise ValueError(f"{name}: {what}; it is not at point_id {points}")

    count = number("policy_count")
    refuse(~((count >= 0) & (count < float("inf"))),
           "policy_count must be a number, zero or more")
    months = number("duration_mth")
    refuse(~(months % 1 == 0), "duration_mth must be a whole number of months")
    refuse(~(months.abs() < 2.0 ** 53), "duration_mth must be below 2**53 months")
    horizon = future_horizon_mth                                     # noqa: F821
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not "
                         f"{int(horizon)}")
    if horizon == 0:
        refuse(months < 0, "duration_mth must be 0 or more: this model takes no future "
                           "new business")
    refuse(months < -horizon,
           f"duration_mth must be -{int(horizon)} or more, a policy issued at most "
           f"{int(horizon)} months after the valuation date")
    for column in ("low_cv", "apl_elected", "dyn_lapse"):
        v = number(column)
        refuse(~((v == 0) | (v == 1)), f"{column} must be True or False, 1 or 0")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["dividend_type"].isin(("none", "five_year")),
           "dividend_type must be none or five_year")
    ints = {}
    for column in ("issue_age", "prem_term", "pua_year", "pol_loan_year"):
        v = number(column)
        refuse(~((v > -float("inf")) & (v < float("inf"))),
               f"{column} must be a finite number")
        refuse(~(v.abs() < 2.0 ** 53), f"{column} must be below 2**53 in size")
        ints[column] = v.astype("int64")
    for column in ("pua_year", "pol_loan_year"):
        refuse(~((ints[column] == 0) | (ints[column] >= 2)), f"{column} must be 0 or 2 "
                                                             f"or more")
    sa = number("sum_assured")
    refuse(~((sa >= 2.0e6) & (sa <= 5.0e7) & (sa % 1.0e6 == 0)),
           "sum_assured must be a number from 2,000,000 to 50,000,000 in units of "
           "1,000,000")
    premium = number("premium_annual")
    refuse(~((premium > 0) & (premium < float("inf"))),
           "premium_annual must be a number above 0")
    x, m = ints["issue_age"], ints["prem_term"]
    written = ((m == 0) | m.isin((5, 10, 15)) | ((m == 20) & (x <= 75))
               | ((x + m).isin((50, 55, 60, 65, 70, 75, 80)) & (m >= 10)))
    refuse(~written | ((m == 5) & ~(sa >= 1.0e7)),
           "prem_term must be a premium term the contract writes: 0, 5, 10, 15, 20 to "
           "an issue age of 75, or ten years or more to 50, 55, 60, 65, 70, 75 or 80, "
           "and 5 on a sum assured of 10,000,000 or more")
    low = number("low_cv") == 1
    k = number("low_cv_rate")
    refuse(~((k > 0) & (k <= 1)), "low_cv_rate must be a number above 0 and at most 1")
    refuse(~low & ~(k == 1), "low_cv_rate must be 1 where low_cv is False")
    for column in ("default_rate", "pol_loan_util", "lapse_spike"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    v = number("mort_adj")
    refuse(~((v >= 0) & (v < float("inf"))), "mort_adj must be a finite number, 0 or more")
    for column in ("i_cv", "i_std"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    v = number("acq_dedn_rate")
    refuse(~((v >= 0) & (v <= 1)), "acq_dedn_rate must be a number from 0 to 1")
    prev, init = number("loan_pp_prev_anniv_init"), number("loan_pp_init")
    for column, v in (("loan_pp_prev_anniv_init", prev), ("loan_pp_init", init)):
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    refuse((months <= 0) & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
           "force, duration_mth 0 or less")
    refuse((months > 0) & (months % 12 == 0) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
           "an anniversary, whose draw there is month 0's event")
    loan_year = ints["pol_loan_year"]
    draws = (number("pol_loan_util") > 0) & (loan_year > 0)
    drawn = 12 * (loan_year - 1)
    refuse((~draws | (months <= drawn)) & ~((prev == 0) & (init == 0)),
           "the 契約者貸付 must be 0 at both instants on a point that draws none and up "
           "to its draw anniversary, 12 (pol_loan_year - 1)")
    refuse(draws & (months > drawn) & (months < drawn + 12) & ~(prev == 0),
           "loan_pp_prev_anniv_init must be 0 in the policy year of the draw")
    refuse(draws & (months >= drawn + 12) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal after the policy "
           "year of the draw")
    pua = ints["pua_year"]
    held = (pua > 0) & (months > 12 * (pua - 1))
    paid_up = number("pua_sum_assured_init")
    refuse(held & ~((paid_up >= 0) & (paid_up < float("inf"))),
           "pua_sum_assured_init must be a finite number, 0 or more, where the conversion "
           "was made before the valuation month, duration_mth above 12 (pua_year - 1)")
    refuse(~held & table["pua_sum_assured_init"].notna(),
           "pua_sum_assured_init must be blank where no conversion was made before the "
           "valuation month")
    refuse(draws & (pua > 0) & (loan_year < pua),
           "a 契約者貸付 must not be drawn before a 払済保険 conversion, pol_loan_year "
           "below pua_year: the conversion buys on the value net of the loan, which then "
           "stays")
    return table


def apl_cohort():
    """The APL cohorts of each point in force, from *apl_cohort_sec.csv*, checked.

    Indexed by ``point_id`` and ``s``, both read by value as ints.  One row for each
    entry anniversary ``s`` a point in force had reached before the valuation month,
    ``12 s`` below its ``duration_mth``, on a point that can hold a cohort: ``s`` is the
    anniversary a premium default moved policies into the 自動振替貸付 at, and
    ``pols_apl_init`` the count of that cohort entering month 0, 0 once it has exhausted;
    ``loan_apl_pp_prev_anniv_init`` its balance at the anniversary on or before the
    valuation date, before that anniversary's advance, and ``loan_apl_pp_init`` its balance
    entering month 0, per policy.  ``point_id`` is the only key to a point, and nothing
    else in the file names one.  Which anniversaries a point holds is a rule of the
    product, which ``Projection.proj_len`` checks.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the five columns are present;
    2. each of ``point_id`` and ``s`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table` that elects the APL;
    4. no ``point_id`` and ``s`` appear together twice;
    5. ``s`` is from 0 to the last anniversary its point reached before the valuation
       month, ``12 s`` below its ``duration_mth``: no cohort enters at or after the
       valuation month, where its default is the projection's, and a point not yet in
       force holds none;
    6. ``pols_apl_init``, ``loan_apl_pp_prev_anniv_init`` and ``loan_apl_pp_init`` are
       finite numbers, zero or more;
    7. on a point valued on an anniversary the two balances are equal, that anniversary's
       advance being month 0's event.
    """
    name = apl_cohort_file                                           # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    values = ("pols_apl_init", "loan_apl_pp_prev_anniv_init", "loan_apl_pp_init")
    for column in ("point_id", "s", *values):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "s"):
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
    elected = pd.to_numeric(model_points["apl_elected"], errors="coerce") == 1  # noqa: F821
    known = keys["point_id"].isin(model_points.index[elected])
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points} "
                         f"that elects the APL")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["s"]])  # noqa: F821
    faults = []
    for p, s in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["s"] == s)] + 2).tolist()
        faults.append(f"point_id {p} s {s} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and s must have one row; "
                         + "; ".join(faults))
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    life = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["s"] >= 0) & (12 * keys["s"] < life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: s must be from 0 to the last anniversary its point "
                         f"reached before the valuation month, 12 s below its "
                         f"duration_mth; it is not on line {bad}")
    read = {}
    for column in values:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, zero or more; it "
                             f"is not on line {bad}")
        read[column] = v
    on_anniv = (life > 0) & (life % 12 == 0)
    apart = on_anniv & (read["loan_apl_pp_prev_anniv_init"]
                        != read["loan_apl_pp_init"]).to_numpy()
    bad = (table.index[apart] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: loan_apl_pp_prev_anniv_init and loan_apl_pp_init must "
                         f"be equal on a point valued on an anniversary, whose advance "
                         f"there is month 0's event; they are not on line {bad}")
    out = table.assign(point_id=keys["point_id"], s=keys["s"], **read)
    return out.set_index(["point_id", "s"]).sort_index()


def apl_cohort_count():
    """The number of APL cohorts *apl_cohort_sec.csv* holds for each point: a Series by
    ``point_id``.

    0 where the file holds none, read from :func:`apl_cohort`, which checks the file
    first.  ``Projection.proj_len`` asks it, with :func:`apl_cohort_last`, whether a point
    holds exactly the cohorts it reads.
    """
    held = apl_cohort().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def apl_cohort_last():
    """The last entry anniversary *apl_cohort_sec.csv* holds for each point: a Series by
    ``point_id``, -1 where it holds none.

    Read from :func:`apl_cohort`, which refuses an anniversary below 0 or held twice, so
    a point whose last anniversary is its count less one holds anniversaries 0 to it, one
    each, which is what ``Projection.proj_len`` asks.
    """
    last = apl_cohort().reset_index().groupby("point_id")["s"].max()
    return last.reindex(model_point_table().index, fill_value=-1)


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.WholeLife_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    A **[std]** construction anchored on quoted rates of 生保標準生命表2018（死亡保険用）, not a
    copy of the published table.  The rate includes 高度障害.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def lapse_table():
    """The base voluntary surrender rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is the **annual** one.
    :mod:`~.WholeLife_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.omega_age`` ask it before they read
    the table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its own last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches, and the
       value construction at each age from the issue age to the terminal age.  Every fault
       is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, or a sex the table lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap;
    5. each sex gives a rate of 1 at its last age and at no other, its terminal age,
       ``omega``, where the frame ends and every life still in force dies.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table().reset_index()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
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
    first = int(kept.min())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        if run.empty:
            faults.append(f"no line holds sex {s}")
            continue
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        spans = []
        for a in sorted(set(range(first, int(run.max()) + 1)) - set(run)):
            if spans and spans[-1][1] == a - 1:
                spans[-1][1] = a
            else:
                spans.append([a, a])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first}, the "
                         f"table's first, to its own last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    faults = []
    for s in ("M", "F"):
        group = (tbl["sex"] == s).to_numpy()
        last = int(ages[group].max())
        ones = lines[group & (rates == 1).to_numpy()].tolist()
        end = lines[group & (ages == last).to_numpy()].tolist()
        if ones != end:
            faults.append(f"sex {s} gives a rate of 1 on lines {ones}, where its last age, "
                          f"{last}, is on line {end}")
    if faults:
        raise ValueError(f"{name}: each sex must give a rate of 1 at its last age, its "
                         f"terminal age, and at no other; " + "; ".join(faults))
    return first


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.WholeLife_JP_S`'s ``tbl.index.max()``.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1: each policy
    year is a whole number, read by its value; the years run from 1, one row a year,
    without a gap or a repeat, since each policy year from the first is read, every fault
    named in one message, a year below 1 and a repeated one each with its lines, and each
    span the table lacks; and each ``lapse_rate`` is a number from 0 to 1, a probability:
    past 1 the monthly rate has no real value.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~(years % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number; it is not on line "
                         f"{bad}")
    keys = years.astype("int64")
    faults = []
    for y in sorted(set(keys[keys < 1])):
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    for y in sorted(set(keys[keys.duplicated() & (keys >= 1)])):
        faults.append(f"policy_year {y} repeats on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    held = sorted(set(keys[keys >= 1]))
    spans = []
    for y in sorted(set(range(1, max(held, default=1) + 1)) - set(held)):
        if spans and spans[-1][1] == y - 1:
            spans[-1][1] = y
        else:
            spans.append([y, y])
    for low, high in spans:
        faults.append("no line holds " + (f"policy years {low} to {high}" if high > low
                                          else f"policy_year {low}"))
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1, one row a year, "
                         f"without a gap or a repeat; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return int(held[-1])


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

apl_cohort_file = "apl_cohort_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
