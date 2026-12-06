# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.Endowment_JP_SEC.Projection` as ``data``. :mod:`~.Endowment_JP_SEC.Projection`
is parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with
its own cells cache; if the readers lived there, every model point would re-read every
file. Holding them in an unparameterized Space reads each file once no matter how many
policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/endowment/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Endowment_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Three of the tables are Endowment_JP_S's.** The mortality table, the lapse table and the
staged schedule are the files :mod:`~.Endowment_JP_S` reads, read here in place by
:mod:`~.Endowment_JP_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own, and sits beside :mod:`~.Endowment_JP_S`'s ``model_point_table.csv``, which
this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ===============================  ==========================
Reference                 Cells                            File
========================  ===============================  ==========================
model_point_file          model_point_table()              model_point_table_sec.csv
mort_table_file           mort_table()                     mort_table.csv
lapse_table_file          lapse_table()                    lapse_table.csv
benefit_schedule_file     benefit_schedule_table()         benefit_schedule_table.csv
========================  ===============================  ==========================

**The model point table is checked as it is read.** Eight of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``;
the basis fixed at issue, ``i_cv``, ``alpha`` and ``i_std``, which
:mod:`~.Endowment_JP_S` holds as References; and the opening state of a point in force,
``pols_wv_init``, ``loan_pp_prev_anniv_init`` and ``loan_pp_init``.
:func:`model_point_table` refuses a table that lacks one, repeats a ``point_id``, holds a
count, a duration, a basis or a state no policy can have, or a policy to be issued more
than ``future_horizon_mth`` months after the valuation date, 120 as shipped. It refuses,
too, what :mod:`~.Endowment_JP_S` projects without a word or meets only when a projection
reaches it: a flag that is not True or False, since ``bool`` of a blank is True; a code
that names no cell, sex or dividend basis the model projects; a term the contract does not
write; a schedule on the endowment cell, which pays a staged benefit no contract of that
cell pays, or a schedule the table lacks, which projects with no staged benefit and every
check True; and a multiplier or a share outside its range, among them ``wv_frac`` 1.5,
``mort_adj`` -1, ``apl_default_mult`` -1 and ``pol_loan_util`` 3, each of which
:mod:`~.Endowment_JP_S` projects with every check True (JPLIB-SEC-PLAN.md §6.4). The checks
run in turn, and the first that fails raises, naming the missing column or every point
that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, is refused, naming the file, the column and its lines; so are keys that repeat or
leave a gap the projection would read. A value that is blank, text, infinite or outside
its range is refused, naming the file, the column and its lines, whether or not a point
reads it: ``Projection.mort_rate`` caps the annual rate with ``min``, its bound second, so
a NaN would stay NaN, but an infinity is a number, which the cap reads as 1, and the value
construction reads the table uncapped. The check of each table is in the cell a projection
asks before it reads the table: :func:`mort_age_first` for the mortality table,
:func:`lapse_last_year` for the lapse table, and :func:`schedule_last` for the staged
schedule, which :func:`model_point_table` asks before any point is read. A read beyond the
mortality table's ages is refused by the one ``Projection`` cell that reads it, naming the
point, where :mod:`~.Endowment_JP_S`'s lookup raised ``KeyError``, and
``Projection.proj_len`` refuses a point whose cover reaches one first.

.. rubric:: The mortality table is a construction, and the reason is the licence

``mort_table.csv`` is :mod:`~.Endowment_JP_S`'s **[std] construction**, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.Endowment_JP_S`'s ``Data`` docstring
gives the construction. It is restricted to attained ages 0 to 60, so a point whose cover
reads past them is refused. To swap in a company basis, replace ``mort_table.csv`` with a
same-schema file, or point ``mort_table_file`` at a different name, and clear the cache;
the change reaches :mod:`~.Endowment_JP_S` too, which reads the same file.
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
    the paying strand, and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; ``i_cv``, ``alpha`` and ``i_std``, the basis
    fixed at issue; and the three of a point's opening state, the waived count and the
    balance at two instants.  The rest are :mod:`~.Endowment_JP_S`'s, but
    ``pols_if_init``, which ``policy_count`` replaces, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.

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
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise;
    6. each of ``waiver``, ``apl_elected`` and ``dyn_lapse`` is True or False, 1 or 0.
       :mod:`~.Endowment_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` among it, True too, so one bad cell would switch
       a module on without a word;
    7. ``cell`` is endowment or education, ``sex`` M or F, and ``dividend_type`` none:
       ``five_year``, the ５年ごと利差配当 variant, needs a 配当基準 no retrieved source
       publishes, and :mod:`~.Endowment_JP_S` refuses it at its first cash flow;
    8. ``issue_age``, ``policy_term`` and ``prem_term`` are finite numbers below ``2**53``
       in size, which :mod:`~.Endowment_JP_S` reads with ``int``, and ``issue_age`` is 0
       or more;
    9. on the education cell, ``ph_sex`` is M or F, and ``ph_issue_age`` a finite number,
       0 or more and below ``2**53`` in size: the 契約者, the second life;
    10. ``waiver`` is False on the endowment cell, which has no 契約者 life to waive on;
    11. ``sum_assured`` and ``premium_annual`` are numbers above 0;
    12. ``policy_term`` is 1 or more, and ``prem_term`` from 1 to ``policy_term``;
    13. ``schedule_id`` is none on the endowment cell, which pays no staged benefit; and on
        the education cell a schedule of ``benefit_schedule_table.csv`` whose last payment
        falls at or before the maturity date, ``k`` at most ``policy_term``, on a term
        ending at a maturity age the contract writes, ``issue_age + policy_term`` 17, 18,
        20, 21 or 22 [S1] [S5] [S10] [S14] [S16];
    14. ``mort_adj``, ``wv_load``, ``wv_lapse_mult`` and ``apl_default_mult`` are finite
        numbers, 0 or more, and ``wv_frac`` and ``pol_loan_util`` numbers from 0 to 1:
        :mod:`~.Endowment_JP_S` reads a share past 1 as lives returning, a negative
        multiplier as a negative rate, and a blank as NaN;
    15. ``i_cv`` and ``i_std`` are finite numbers, 0 or more: no 算出方法書 of the
        product's took a negative rate; and ``alpha`` is a number from 0 to 1;
    16. ``pols_wv_init`` is a finite number, 0 or more, and 0 on the endowment cell, on a
        point without the waiver, and on a point not yet in force, ``duration_mth`` 0 or
        less, whose waived strand opens empty;
    17. ``loan_pp_prev_anniv_init`` and ``loan_pp_init`` are finite numbers, 0 or more, 0 on
        a point not yet in force, whose issue draw is month 0's event, and equal on a point
        valued on an anniversary, whose advance there is month 0's event; both 0 on a point
        that draws no 契約者貸付 at issue and can make no APL advance, ``pol_loan_util`` 0 and
        the APL not elected or ``apl_default_mult`` 0; equal where no advance can be made at
        the anniversary on or before the valuation date, on a point that can make none or
        at or past 払込満了, ``duration_mth`` ``12 prem_term`` or more; ``loan_pp_init`` at
        least ``loan_pp_prev_anniv_init``, an advance being 0 or more; and
        ``loan_pp_prev_anniv_init`` 0 in the first policy year on a point that draws no
        契約者貸付 at issue, the balance at issue being its draw.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name, index_col="point_id")    # noqa: F821
    for column in ("policy_count", "duration_mth", "i_cv", "alpha", "i_std",
                   "pols_wv_init", "loan_pp_prev_anniv_init", "loan_pp_init"):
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
    if not horizon - horizon == 0.0:
        raise ValueError(f"future_horizon_mth must be a finite number of months, not "
                         f"{float(horizon)}")
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not "
                         f"{int(horizon)}")
    if horizon == 0:
        refuse(months < 0, "duration_mth must be 0 or more: this model takes no future "
                           "new business")
    refuse(months < -horizon,
           f"duration_mth must be -{int(horizon)} or more, a policy issued at most "
           f"{int(horizon)} months after the valuation date")
    for column in ("waiver", "apl_elected", "dyn_lapse"):
        v = number(column)
        refuse(~((v == 0) | (v == 1)), f"{column} must be True or False, 1 or 0")
    refuse(~table["cell"].isin(("endowment", "education")),
           "cell must be endowment or education")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["dividend_type"].isin(("none",)),
           "dividend_type must be none: five_year, the ５年ごと利差配当 variant, needs a "
           "配当基準 no retrieved source publishes")
    ints = {}
    for column in ("issue_age", "policy_term", "prem_term"):
        v = number(column)
        refuse(~((v > -float("inf")) & (v < float("inf"))),
               f"{column} must be a finite number")
        refuse(~(v.abs() < 2.0 ** 53), f"{column} must be below 2**53 in size")
        ints[column] = v.astype("int64")
    refuse(~(ints["issue_age"] >= 0), "issue_age must be 0 or more")
    education = table["cell"] == "education"
    refuse(education & ~table["ph_sex"].isin(("M", "F")),
           "ph_sex must be M or F on the education cell")
    ph_age = number("ph_issue_age")
    refuse(education & ~((ph_age >= 0) & (ph_age < 2.0 ** 53)),
           "ph_issue_age must be a finite number, 0 or more and below 2**53, on the "
           "education cell")
    waiver = number("waiver") == 1
    refuse(~education & waiver, "waiver must be False on the endowment cell")
    for column in ("sum_assured", "premium_annual"):
        v = number(column)
        refuse(~((v > 0) & (v < float("inf"))), f"{column} must be a number above 0")
    n, m = ints["policy_term"], ints["prem_term"]
    refuse(~(n >= 1), "policy_term must be 1 or more")
    refuse(~((m >= 1) & (m <= n)), "prem_term must be from 1 to policy_term")
    sid = table["schedule_id"]
    refuse(~education & ~(sid == "none"),
           "schedule_id must be none on the endowment cell, which pays no staged benefit")
    last = schedule_last()
    held = sid.isin(last.index)
    refuse(education & ~held,
           f"schedule_id must name a schedule of {benefit_schedule_file} on the "  # noqa: F821
           f"education cell")
    reach = sid.map(last).where(held, 0)
    refuse(education & ~(reach <= n),
           "the staged schedule's last payment must fall at or before the maturity date, "
           "k at most policy_term")
    refuse(education & ~(ints["issue_age"] + n).isin((17, 18, 20, 21, 22)),
           "issue_age + policy_term must be a maturity age the contract writes on the "
           "education cell, 17, 18, 20, 21 or 22")
    for column in ("mort_adj", "wv_load", "wv_lapse_mult", "apl_default_mult"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    for column in ("wv_frac", "pol_loan_util"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    for column in ("i_cv", "i_std"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    v = number("alpha")
    refuse(~((v >= 0) & (v <= 1)), "alpha must be a number from 0 to 1")
    waived = number("pols_wv_init")
    refuse(~((waived >= 0) & (waived < float("inf"))),
           "pols_wv_init must be a finite number, 0 or more")
    refuse(~(education & waiver & (months > 0)) & ~(waived == 0),
           "pols_wv_init must be 0 on the endowment cell, without the waiver and on a "
           "policy not yet in force, duration_mth 0 or less")
    prev, init = number("loan_pp_prev_anniv_init"), number("loan_pp_init")
    for column, v in (("loan_pp_prev_anniv_init", prev), ("loan_pp_init", init)):
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    refuse((months <= 0) & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
           "force, duration_mth 0 or less")
    refuse((months > 0) & (months % 12 == 0) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
           "an anniversary, whose advance there is month 0's event")
    draws = number("pol_loan_util") > 0
    apl = (number("apl_elected") == 1) & (number("apl_default_mult") > 0)
    refuse(~draws & ~apl & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a point that draws no "
           "契約者貸付 and can make no APL advance, pol_loan_util 0 and the APL not "
           "elected or apl_default_mult 0")
    refuse((~apl | (months >= 12 * m)) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal where no APL advance "
           "can be made at the anniversary on or before the valuation date, on a point "
           "that can make none or at or past 払込満了, duration_mth 12 prem_term or more")
    refuse(~(init >= prev), "loan_pp_init must be loan_pp_prev_anniv_init or more, an "
                            "APL advance being 0 or more")
    refuse(~draws & (months < 12) & ~(prev == 0),
           "loan_pp_prev_anniv_init must be 0 in the first policy year on a point that "
           "draws no 契約者貸付 at issue")
    return table


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    A **[std]** construction anchored on quoted rates of 生保標準生命表2018（死亡保険用）, not a
    copy of the published table.  Read at 満年齢 attained age for both lives — the insured
    and, on the education cell, the 契約者 whose death triggers the waiver.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """Surrender and premium-default rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; both rates are **annual**.
    :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def benefit_schedule_table():
    """The staged 学資金 schedules, read from *benefit_schedule_table.csv*.

    Indexed by ``schedule_id``, one row per payment, each giving the **anniversary**
    ``k``, in years from issue, that the payment falls on, and the payment as a fraction of
    基準保険金額.  :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`schedule_last` checks
    the table.  The maturity benefit is not a row here.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / benefit_schedule_file,                         # noqa: F821
        index_col="schedule_id")


def schedule_last():
    """The last anniversary each staged schedule pays at, the table checked first: a
    Series by ``schedule_id``.

    :func:`model_point_table` asks it before any point is read, so a schedule table it
    cannot read is refused before any value of it is, and holds each education point's
    schedule to the table and to its term.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``schedule_id`` is a name other than none, the endowment cell's code for no
       schedule;
    2. each ``k`` is a whole number from 1, below ``2**53`` in size, read by its value: a
       staged 学資金 falls at an anniversary after issue;
    3. no schedule names one ``k`` twice;
    4. each ``benefit_pct`` is a number from 0 to 1, one payment of at most 基準保険金額.

    The order of the rows is free: ``Projection.benefit_schedule`` reads each schedule in
    the order of its anniversaries.
    """
    name = benefit_schedule_file                                     # noqa: F821
    tbl = benefit_schedule_table().reset_index()
    lines = tbl.index + 2
    ids = tbl["schedule_id"]
    named = ids.map(lambda v: isinstance(v, str) and v != "none")
    bad = lines[(~named).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: schedule_id must be a name other than none; it is not "
                         f"on line {bad}")
    ks = pd.to_numeric(tbl["k"], errors="coerce")                    # noqa: F821
    bad = lines[(~((ks % 1 == 0) & (ks >= 1) & (ks < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: k must be a whole number from 1, below 2**53; it is "
                         f"not on line {bad}")
    ks = ks.astype("int64")
    faults = []
    pairs = pd.MultiIndex.from_arrays([ids, ks])                     # noqa: F821
    for s, k in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"schedule {s}, k {k} is on lines "
                      f"{lines[((ids == s) & (ks == k)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: a schedule must name each k once; " + "; ".join(faults))
    pct = pd.to_numeric(tbl["benefit_pct"], errors="coerce")         # noqa: F821
    bad = lines[(~((pct >= 0) & (pct <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: benefit_pct must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return ks.groupby(ids).max()


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.proj_len`` ask it before they read
    the table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its last, one row an age, none below 0:
       the projection reads a rate at each attained age a policy reaches, of either life,
       and the value construction at each age from the issue age to the end of the term.
       Every fault is named in one message: an age below 0 and an age a sex repeats each
       with its lines, and each span of ages a sex lacks, or a sex the table lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability.  The cap reads the
       projection's rate, and the value construction reads the table's uncapped.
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
    first, last = int(kept.min()), int(kept.max())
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
        for a in sorted(set(range(first, last + 1)) - set(run)):
            if spans and spans[-1][1] == a - 1:
                spans[-1][1] = a
            else:
                spans.append([a, a])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first}, the "
                         f"table's first, to {last}, its last, one row an age, none below "
                         f"0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, every sex alike.

    Read once :func:`mort_age_first` has checked the table, which holds each sex to the
    same span, so it is the last age of either sex.  ``Projection.proj_len`` refuses a
    point whose cover reads past it, and ``Projection.mort_rate_at_age`` a read past it.
    """
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"])          # noqa: F821
    return int(ages.max())


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` and ``Projection.default_rate_py`` ask it before they
    read the table, and read every later policy year at it, :mod:`~.Endowment_JP_S`'s
    ``tbl.index.max()``.  The rules, the first that fails raising ``ValueError`` and naming
    the lines, the header line 1: each policy year is a whole number, read by its value;
    the years run from 1, one row a year, without a gap or a repeat, since each policy
    year from the first is read, every fault named in one message, a year below 1 and a
    repeated one each with its lines, and each span the table lacks; and each
    ``lapse_rate`` and ``default_rate`` is a number from 0 to 1, a probability: past 1 the
    monthly surrender rate has no real value, and a default rate past 1 advances more than
    the premium.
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
    for column in ("lapse_rate", "default_rate"):
        rates = pd.to_numeric(tbl[column], errors="coerce")          # noqa: F821
        bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
    return int(held[-1])


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

benefit_schedule_file = "benefit_schedule_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
