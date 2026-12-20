# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.Term_KR_SEC.Projection` as ``data``. :mod:`~.Term_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/term_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Term_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Four of the tables are Term_KR_S's.** The mortality table, the rate-class table, the
premium table and the lapse table are the files :mod:`~.Term_KR_S` reads, read here in
place by :mod:`~.Term_KR_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, and the
부활 (*buhwal*, reinstatement) pool, ``lapse_pool_sec.csv``, are this model's own; the
first sits beside :mod:`~.Term_KR_S`'s ``model_point_table.csv``, which this model never
opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
lapse_pool_file         lapse_pool()                lapse_pool_sec.csv
mort_table_file         mort_table()                mort_table.csv
rate_class_file         rate_class_table()          rate_class_table.csv
prem_rate_file          prem_rate_table()           prem_rate_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Four of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
opening state of a point in force, ``premium_mth_pp_init`` and ``wop_waived_frac_init``.
:func:`model_point_table` refuses a table that lacks one, repeats a ``point_id``, holds a
count, a duration or a state no policy can have, or a policy to be issued more than
``future_horizon_mth`` months after the valuation date, 120 as shipped: future new
business is written over a stated horizon, so that no frame runs longer than cover from
issue plus that horizon. Set to 0, the Reference refuses future new business altogether.
It refuses, too, what :mod:`~.Term_KR_S` projects without a word or meets only when a
projection reaches it: a module flag that is not 0 or 1, since ``bool`` of a blank is
True; a code that names no sex, renewal structure, rate class, maturity form, premium mode
or contract boundary; an age, a term or a ceiling that is not a whole number below
``2**53`` in size, whose fraction :mod:`~.Term_KR_S`'s ``int`` cuts off without a word, or a
sum assured that is not a number above 0; a term, an expiry, a payment period or a sum
assured the contract does not write; a 세만기 expiry, a 갱신형 ceiling or a shortened
payment period that leaves no frame or no premium-free cover to speak of; and an opening
state that is not the one :mod:`~.Term_KR_S` reaches. The checks run in turn, and the first
that fails raises, naming the missing column or every point that fails it.

**The 부활 pool is checked as it is read.** :func:`lapse_pool` refuses a companion row for
a point the table lacks, at a lag that predates issue, twice for one point and lag, or with
lives that are not a number, zero or more. How many lags a point holds is a rule of the
product, since the window is ``Projection.reinstate_window``, so
``Projection.proj_len`` checks it, from :func:`lapse_pool_count` and
:func:`lapse_pool_last`. Whether a point is still in cover at the valuation date, and
whether the contract issues its age, ceiling and sum assured, are rules of the product too,
which ``Projection.proj_len`` checks against its own References.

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
:func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table;
:func:`rate_class_ratios` for the rate-class table; :func:`prem_anchor_table` for the
premium table; and :func:`lapse_rate_start`, which :func:`lapse_rate_end` and
:func:`lapse_rate_post` ask first, for the lapse table. A read beyond the mortality table's
ages is refused by the ``Projection`` cell that reads it, naming the point, where
:mod:`~.Term_KR_S`'s lookup raised ``KeyError``.

.. rubric:: The mortality table is a construction, and there was no alternative

``mort_table.csv`` is :mod:`~.Term_KR_S`'s **[std]** construction: a Makeham law fitted
exactly to the anchor carrier's three disclosed 예정 경험사망률 per sex [S12], tilted above
age 60 so that the table reproduces the 제10회 경험생명표's published 65세 기대여명 exactly
[REG-R33], the industry table itself not being published [REG-R34]; :mod:`~.Term_KR_S`'s
``Data`` docstring gives the construction. ``acc_mort_rate`` is the 예정 재해사망률 of a
second carrier [S6], used only to split the death decrement for the 재해사망 uplift
variant. To swap in a company basis, replace ``mort_table.csv`` with a same-schema file, or
point ``mort_table_file`` at a different name, and clear the cache; the change reaches
:mod:`~.Term_KR_S` too, which reads the same file.

.. rubric:: The premium table is mostly sourced

``prem_rate_table.csv`` holds twenty published cells, monthly premiums per 100,000,000 won
of cover on a 표준체 basis: twelve 20-year cells of the anchor carrier's grid [S12], and
eight 10-year cells that are the 갱신형 ladder of the one carrier that publishes a
mandatory 예상 갱신보험료 예시 [S6] [S7]. That carrier does not sell its first plan option
to women, so its four female rows are on its second option, which carries a 재해사망
benefit the male rows do not [S4] [S6]; they are shipped for completeness, and no shipped
model point reads one. The ``is_anchor`` rows, one per maturity form and sex, are where
``Projection.prem_rate_mth_k`` extends the scale to unpublished cells.

.. rubric:: The lapse file holds three endpoints, not a curve

``lapse_table.csv`` is three rows, the disclosed 적용해지율 endpoints [S12] [S1], between
which the supervisor's 원칙모형 prescribes a 로그-선형 shape [REG-R27]: the first policy
year's rate, the rate at 납입완료 and the post-완납 ultimate. ``Projection.lapse_rate``
builds the curve from :func:`lapse_rate_start`, :func:`lapse_rate_end` and
:func:`lapse_rate_post`, the three rates read once each.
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

    Indexed by ``point_id``.  Four columns are the in-force interface: ``policy_count``
    and ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the two of a point's opening state.  The rest are
    :mod:`~.Term_KR_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.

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
    6. each of ``acc_death``, ``waiver``, ``accel`` and ``reinstatement`` is 0 or 1.
       :mod:`~.Term_KR_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is True,
       and of any text, ``"0"`` among it, True too, so one bad cell would switch a module
       on without a word;
    7. ``sex`` is M or F, ``renewal_type`` gaengsin or bi_gaengsin, ``rate_class``
       standard, nonsmoker, preferred or super_preferred, ``maturity_form`` pure or rop,
       ``premium_mode`` monthly, the one mode the contract writes and the one
       :mod:`~.Term_KR_S` projects whatever the column says, and ``contract_boundary``
       ceiling or current_term;
    8. ``issue_age``, ``term_y``, ``pay_term_y`` and ``renew_ceiling`` are whole numbers
       below ``2**53`` in size, which an int64 holds whole, and so is ``expiry_age`` on a
       세만기 point, ``term_y`` 0, the column its term is read from: :mod:`~.Term_KR_S`
       reads each with ``int``, which cuts a fraction off without a word, an issue age of
       40.5 projecting from 40 and a ceiling of 79.5 ending at 79 (KRLIB-SEC-PLAN.md §4,
       after JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*); and ``sum_assured`` is
       a number above 0, the cover every policy in force holds;
    9. the term is one the contract writes (``product-spec.md``): ``term_y`` is 10, 20 or
       30 years on a 년만기 point, or 0 on a 세만기 one, whose ``expiry_age`` is then 60,
       65, 70, 80 or 90, as each code of rule 7 is one of its set;
    10. a 갱신형 point renews on the contract's 10-year cycle, ``term_y`` 10;
    11. ``pay_term_y`` is 0, 전기납, or 10 or 20 years, and 0 on a 갱신형 point, which
        pays over the whole of each cycle;
    12. ``sum_assured`` is a whole number of 10,000,000 won, the contract's unit;
    13. a 만기환급형 point, ``maturity_form`` rop, is 비갱신형: the contract does not
        write a 갱신형 만기환급형, whose premiums paid span cycles priced at scales no
        column holds (KRLIB-SEC-PLAN.md §6.1, *Decided* 2);
    14. a 세만기 point's ``expiry_age`` and a 갱신형 point's ``renew_ceiling`` are above its
        ``issue_age``, without which its frame from issue would be empty, and a shortened
        ``pay_term_y`` is below the point's term in years, without which the shortening
        would shorten nothing;
    15. ``wop_waived_frac_init``, a share of the policies in force, is a number from 0 to
        1;
    16. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue value of the
        waived share, 0;
    17. the waived share is 0 where :mod:`~.Term_KR_S` holds it 0 whatever the incidence:
        unless the waiver module is on; in a 갱신형 cycle's first month, where the waiver
        resets [S6]; and from 납입완료 on, a shortened point's ``duration_mth`` at or past
        ``12 pay_term_y``, there being no premium left to waive;
    18. ``premium_mth_pp_init``, the premium of the 보험기간 under way, is a whole number of
        won above 0 on a point in force whose term under way began before the valuation
        month, ``duration_mth`` above 0 and not a whole number of terms, ``12 n``, ``n``
        the term in years, a cycle on a 갱신형 point; and it is blank on every other point,
        whose term under way, if any, starts at the valuation date or later and is priced
        at today's scale.  It is read exactly where it is present
        (``Projection.premium_held``), and the renewal decline at the end of its cycle
        divides by it.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "premium_mth_pp_init",
            "wop_waived_frac_init", "sex", "issue_age", "renewal_type", "term_y",
            "expiry_age", "pay_term_y", "renew_ceiling", "sum_assured", "rate_class",
            "maturity_form", "premium_mode", "acc_death", "waiver", "accel",
            "reinstatement", "contract_boundary")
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
    for column in ("acc_death", "waiver", "accel", "reinstatement"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    for column, codes in (("sex", ("M", "F")),
                          ("renewal_type", ("gaengsin", "bi_gaengsin")),
                          ("rate_class", ("standard", "nonsmoker", "preferred",
                                          "super_preferred")),
                          ("maturity_form", ("pure", "rop")),
                          ("premium_mode", ("monthly",)),
                          ("contract_boundary", ("ceiling", "current_term"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("issue_age", "term_y", "pay_term_y", "renew_ceiling"):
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
    sai = ints["term_y"] <= 0
    v = pd.to_numeric(table["expiry_age"], errors="coerce")          # noqa: F821
    bad = table.index[sai & ~(v % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be a whole number where term_y is 0, a "
                         f"to-age term; it is not at point_id {bad}")
    bad = table.index[sai & ~(v.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be below 2**53 in size where term_y is "
                         f"0, a to-age term; it is not at point_id {bad}")
    ints["expiry_age"] = v.where(sai, 0.0).astype("int64")
    v = pd.to_numeric(table["sum_assured"], errors="coerce")         # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: sum_assured must be a number above 0; it is not at "
                         f"point_id {bad}")
    term = pd.to_numeric(table["term_y"], errors="coerce")           # noqa: F821
    bad = table.index[~term.isin((0, 10, 20, 30))].tolist()
    if bad:
        raise ValueError(f"{name}: term_y must be 10, 20 or 30, or 0 for a to-age term; it "
                         f"is not at point_id {bad}")
    expiry = pd.to_numeric(table["expiry_age"], errors="coerce")     # noqa: F821
    bad = table.index[sai & ~expiry.isin((60, 65, 70, 80, 90))].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be 60, 65, 70, 80 or 90 where term_y is "
                         f"0; it is not at point_id {bad}")
    gaengsin = table["renewal_type"] == "gaengsin"
    bad = table.index[gaengsin & (term != 10)].tolist()
    if bad:
        raise ValueError(f"{name}: term_y must be 10 on a gaengsin point, the contract's "
                         f"cycle; it is not at point_id {bad}")
    pay = pd.to_numeric(table["pay_term_y"], errors="coerce")        # noqa: F821
    bad = table.index[~pay.isin((0, 10, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: pay_term_y must be 0, 10 or 20; it is not at point_id "
                         f"{bad}")
    bad = table.index[gaengsin & (pay != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pay_term_y must be 0, whole-term pay, on a gaengsin "
                         f"point; it is not at point_id {bad}")
    cover = pd.to_numeric(table["sum_assured"], errors="coerce")     # noqa: F821
    bad = table.index[~(cover % 10000000 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: sum_assured must be a whole number of 10,000,000 won; "
                         f"it is not at point_id {bad}")
    bad = table.index[gaengsin & (table["maturity_form"] == "rop")].tolist()
    if bad:
        raise ValueError(f"{name}: maturity_form must be pure on a gaengsin point, the "
                         f"contract writing no renewable return of premium; it is not at "
                         f"point_id {bad}")
    bad = table.index[sai & ~(ints["expiry_age"] > ints["issue_age"])].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be above issue_age where term_y is 0; it "
                         f"is not at point_id {bad}")
    bad = table.index[gaengsin & ~(ints["renew_ceiling"] > ints["issue_age"])].tolist()
    if bad:
        raise ValueError(f"{name}: renew_ceiling must be above issue_age on a gaengsin "
                         f"point; it is not at point_id {bad}")
    years = ints["term_y"].where(~sai, ints["expiry_age"] - ints["issue_age"])
    bad = table.index[(ints["pay_term_y"] > 0)
                      & ~(ints["pay_term_y"] < years)].tolist()
    if bad:
        raise ValueError(f"{name}: pay_term_y must be below the term in years where it is "
                         f"not 0; it is not at point_id {bad}")
    waived = pd.to_numeric(table["wop_waived_frac_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((waived >= 0) & (waived <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: wop_waived_frac_init must be a number from 0 to 1; it "
                         f"is not at point_id {bad}")
    bad = table.index[(months <= 0) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: wop_waived_frac_init must be 0 on a policy not yet in "
                         f"force, duration_mth 0 or less; it is not at point_id {bad}")
    waiver = pd.to_numeric(table["waiver"], errors="coerce") == 1    # noqa: F821
    cycle = 12 * years.where(years > 0, 1)
    reset = gaengsin & (months % cycle == 0)
    paid_up = (ints["pay_term_y"] > 0) & (months >= 12 * ints["pay_term_y"])
    bad = table.index[(~waiver | reset | paid_up) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: wop_waived_frac_init must be 0 without the waiver "
                         f"module, in a gaengsin cycle's first month and from the end of "
                         f"premium payment on; it is not at point_id {bad}")
    held = (months > 0) & (months % cycle != 0)
    premium = pd.to_numeric(table["premium_mth_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[held & ~((premium > 0) & (premium < float("inf"))
                               & (premium % 1 == 0))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth_pp_init must be a whole number of won, "
                         f"above 0, on a point in force whose term under way began "
                         f"before the valuation month; it is not at point_id {bad}")
    bad = table.index[~held & table["premium_mth_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth_pp_init must be blank where no term under "
                         f"way began before the valuation month, whose premium is today's "
                         f"scale; it is not at point_id {bad}")
    return table


def lapse_pool():
    """The 부활 pool of each point in force, from *lapse_pool_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row per vintage
    of lapses still inside the 부활 window at the valuation instant, for each point in
    force, with the module on or off, as :mod:`~.Term_KR_S` tracks its pool either way:
    ``lag`` ``k`` is the policy month ``k`` months before the valuation date, and
    ``lapse_pool_init`` the lives of that month's lapses still in the pool at the start of
    month 0, after the reinstatements of the ``k - 1`` months since, counted as the
    policies are, as ``policy_count`` counts them.  It is not a ratio to the count in
    force, so a point that counts no policy in force at the valuation instant still
    carries the lapses it may yet take back.  ``point_id`` is the only key to a point, and
    nothing else in the file names one.  A point not yet in force holds no row; a point in
    force holds one for each of its last ``min(reinstate_window, duration_mth)`` months,
    which ``Projection.proj_len`` checks, since the window is
    ``Projection.reinstate_window``.

    One column, where jplib's Term carries two: no cohort share reads the pool here,
    :mod:`~.Term_KR_S` having no selective lapsation, so the lives per policy issued
    beside the lives counted would have no reader (KRLIB-SEC-PLAN.md §6.1).

    The checks run over the whole file at once, by 6 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the three columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``duration_mth``: no lapse predates issue, and a
       point not yet in force holds none;
    6. ``lapse_pool_init`` is a number, zero or more: lives counted as the policies are.
    """
    name = lapse_pool_file                                           # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "lapse_pool_init"):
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
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's duration_mth, the "
                         f"months since issue at the valuation date; it is not on line "
                         f"{bad}")
    v = pd.to_numeric(table["lapse_pool_init"], errors="coerce")     # noqa: F821
    bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_pool_init must be a number, zero or more; it is "
                         f"not on line {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"], lapse_pool_init=v)
    return out.set_index(["point_id", "lag"]).sort_index()


def lapse_pool_count():
    """The number of lags *lapse_pool_sec.csv* holds for each point, a Series by
    ``point_id``, 0 where the file holds none.

    Read from :func:`lapse_pool`, which checks the file first.  ``Projection.proj_len``
    asks it, with :func:`lapse_pool_last`, whether a point in force holds exactly the lags
    it reads.
    """
    held = lapse_pool().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def lapse_pool_last():
    """The last lag *lapse_pool_sec.csv* holds for each point, a Series by ``point_id``,
    0 where the file holds none.

    Read from :func:`lapse_pool`, which checks the file first and refuses a lag below 1 or
    held twice.  So a point whose last lag equals its count holds lags 1 to that count,
    one each, which is what ``Projection.proj_len`` asks.
    """
    lags = lapse_pool().reset_index().groupby("point_id")["lag"].max()
    return lags.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """The **표준체 pricing** mortality rates by sex and age, from *mort_table.csv*.

    :mod:`~.Term_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std]** construction of the 예정 경험사망률 basis [S12] [REG-R33], with the margin
    over experience that ``Projection.mort_be_factor`` removes, and 표준체 rates, which the
    rate-class table scales.  ``acc_mort_rate`` is the 예정 재해사망률 [S6].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.acc_mort_rate_at_age`` ask it, and
    :func:`mort_age_last`, before they read the table, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a policy reaches,
       and the premium extension at each age of a term.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
    4. each ``mort_rate`` is a number above 0, at most 1: a probability, read by the cap,
       and the divisor of the accidental share, which a rate of 0 would divide by zero
       (KRLIB-SEC-PLAN.md §6.1, *S's own defects met*);
    5. each ``acc_mort_rate`` is a number from 0 to 1, a probability.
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
    bad = (tbl.index[~((rates > 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number above 0, at most 1; it is "
                         f"not on line {bad}")
    rates = pd.to_numeric(tbl["acc_mort_rate"], errors="coerce")     # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: acc_mort_rate must be a number from 0 to 1; it is not "
                         f"on line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def rate_class_table():
    """The rate-class relativities by class and sex, from *rate_class_table.csv*.

    :mod:`~.Term_KR_S`'s reader, unchanged; :func:`rate_class_ratios` checks the table.
    ``mort_ratio`` is the ratio of the class's 예정 경험사망률 to the 표준체 rate and
    ``prem_ratio`` the same ratio taken on the published premium grid, both computed from
    one carrier's disclosures at age 40 [S12], held flat across ages **[std]**.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / rate_class_file,                               # noqa: F821
        index_col=["rate_class", "sex"])


def rate_class_ratios():
    """The rate-class relativities, indexed by ``(rate_class, sex)``, the table checked
    first.

    ``Projection.class_mort_ratio`` and ``Projection.class_prem_ratio`` read the point's
    row of it, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each ``rate_class`` is standard, nonsmoker, preferred or super_preferred, and each
       ``sex`` M or F, the codes the model point table holds;
    2. each class and sex has exactly one row, all eight of them: a point may hold any
       class and sex, and reads its own pair's row;
    3. each ``mort_ratio`` and ``prem_ratio`` is a number, zero or more, a relativity
       multiplying a rate.
    """
    name = rate_class_file                                           # noqa: F821
    tbl = rate_class_table().reset_index()
    lines = tbl.index + 2
    classes = ("standard", "nonsmoker", "preferred", "super_preferred")
    bad = lines[(~tbl["rate_class"].isin(classes)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate_class must be {' or '.join(classes)}; it is not on "
                         f"line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    faults = []
    for c in classes:
        for s in ("M", "F"):
            at = ((tbl["rate_class"] == c) & (tbl["sex"] == s)).to_numpy()
            if at.sum() != 1:
                faults.append(f"rate_class {c}, sex {s} has {int(at.sum())}"
                              + (f", on lines {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each rate_class and sex must have exactly one row; "
                         + "; ".join(faults))
    for column in ("mort_ratio", "prem_ratio"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
    return rate_class_table()


def prem_rate_table():
    """The published premium cells, read from *prem_rate_table.csv*.

    Indexed by ``(form, sex, issue_age, term_y)``.  ``prem_mth_per_100m`` is the monthly
    office premium per 100,000,000 won of cover on a 표준체 basis; ``is_anchor`` marks the
    one row per form and sex from which ``Projection.prem_rate_mth_k`` extends the scale
    to unpublished cells.  :mod:`~.Term_KR_S`'s reader, unchanged;
    :func:`prem_anchor_table` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / prem_rate_file,                                # noqa: F821
        index_col=["form", "sex", "issue_age", "term_y"])


def prem_anchor_table():
    """The one ``is_anchor`` row per form and sex of :func:`prem_rate_table`, indexed by
    form and sex, the table checked first.

    ``Projection.prem_rate_mth_k`` asks it before it reads the table, so a table it cannot
    read is refused before any cell of it is.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``form`` is pure or rop and each ``sex`` M or F, the codes the model point
       table holds;
    2. each ``issue_age`` is a whole number, 0 or more, and each ``term_y`` a whole number
       above 0, a cell of no years being one the extension's mean divides by zero over,
       each read by its value, below ``2**53`` in size, which an int64 key cannot hold
       whole;
    3. no form, sex, issue age and term appear together twice;
    4. each ``prem_mth_per_100m`` is a number, zero or more, an amount of premium;
    5. each ``is_anchor`` is 0 or 1, and each form and sex has exactly one anchor row,
       from which the **[std]** extension prices the cells no carrier publishes.
    """
    name = prem_rate_file                                            # noqa: F821
    tbl = prem_rate_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["form"].isin(["pure", "rop"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: form must be pure or rop; it is not on line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    keys = {}
    for column, low, what in (("issue_age", 0, "0 or more"), ("term_y", 1, "above 0")):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v % 1 == 0) & (v >= low))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number, {what}; it is not "
                             f"on line {bad}")
        bad = lines[(~(v.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    cells = pd.MultiIndex.from_arrays(                               # noqa: F821
        [tbl["form"], tbl["sex"], keys["issue_age"], keys["term_y"]])
    faults = []
    for f, s, x, m in sorted(set(cells[cells.duplicated()])):
        at = ((tbl["form"] == f) & (tbl["sex"] == s) & (keys["issue_age"] == x)
              & (keys["term_y"] == m)).to_numpy()
        faults.append(f"form {f}, sex {s}, issue_age {x}, term_y {m} is on lines "
                      f"{lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each form, sex, issue_age and term_y must have one row; "
                         + "; ".join(faults))
    v = pd.to_numeric(tbl["prem_mth_per_100m"], errors="coerce")     # noqa: F821
    bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prem_mth_per_100m must be a number, zero or more; it is "
                         f"not on line {bad}")
    anchor = pd.to_numeric(tbl["is_anchor"], errors="coerce")        # noqa: F821
    bad = lines[(~((anchor == 0) | (anchor == 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: is_anchor must be 0 or 1; it is not on line {bad}")
    faults = []
    for f in ("pure", "rop"):
        for s in ("M", "F"):
            at = ((tbl["form"] == f) & (tbl["sex"] == s) & (anchor == 1)).to_numpy()
            if at.sum() != 1:
                faults.append(f"form {f}, sex {s} has {int(at.sum())}"
                              + (f", on lines {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each form and sex must have exactly one is_anchor row; "
                         + "; ".join(faults))
    tbl = tbl.assign(issue_age=keys["issue_age"], term_y=keys["term_y"])
    return tbl[anchor == 1].set_index(["form", "sex"])


def lapse_table():
    """The three disclosed 적용해지율 endpoints, read from *lapse_table.csv*.

    Indexed by ``segment``: ``in_payment_start`` (4.6% in the first policy year),
    ``in_payment_end`` (0.1% at 납입완료) and ``post_payment`` (0.8% thereafter)
    [S12] [S1] [REG-R27].  :mod:`~.Term_KR_S`'s reader, unchanged;
    :func:`lapse_rate_start` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="segment")         # noqa: F821


def lapse_rate_start():
    """The 적용해지율 of the first policy year, ``in_payment_start``, the table checked
    first.

    ``Projection.lapse_rate`` reads the curve's three rates from here,
    :func:`lapse_rate_end` and :func:`lapse_rate_post`, each of which asks this cell
    first, so a table it cannot read is refused before any rate of it is read, where
    :mod:`~.Term_KR_S` read the three by ``.loc`` in every call.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``segment`` is in_payment_start, in_payment_end or post_payment, and each of
       the three is on exactly one line, every fault named in one message;
    2. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value, which :mod:`~.Term_KR_S` projects as a complex count;
    3. ``in_payment_start``'s rate is above 0: the log-linear curve divides by it
       (KRLIB-SEC-PLAN.md §6.1, *S's own defects met*).
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    segments = ("in_payment_start", "in_payment_end", "post_payment")
    faults = []
    bad = lines[(~tbl["segment"].isin(segments)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no segment")
    for s in segments:
        at = (tbl["segment"] == s).to_numpy()
        if at.sum() != 1:
            faults.append(f"segment {s} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the segments must be in_payment_start, in_payment_end "
                         f"and post_payment, one line each; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    start = float(rates[(tbl["segment"] == "in_payment_start").to_numpy()].iloc[0])
    if not start > 0:
        line = lines[(tbl["segment"] == "in_payment_start").to_numpy()].tolist()
        raise ValueError(f"{name}: in_payment_start's lapse_rate must be above 0, the "
                         f"log-linear curve's base, which it divides by; it is not on "
                         f"line {line}")
    return start


def lapse_rate_end():
    """The 적용해지율 at 납입완료, ``in_payment_end``, the convergence point of the
    log-linear curve, read once :func:`lapse_rate_start` has checked the table."""
    lapse_rate_start()
    return float(lapse_table().loc["in_payment_end", "lapse_rate"])


def lapse_rate_post():
    """The post-완납 ultimate 적용해지율, ``post_payment``, read once
    :func:`lapse_rate_start` has checked the table."""
    lapse_rate_start()
    return float(lapse_table().loc["post_payment", "lapse_rate"])


def lapse_rate_max():
    """The largest annual rate the lapse table's curve can give, before
    ``Projection.lapse_be_factor``, the table checked first.

    ``Projection.lapse_rate`` gives one of three rates a year: the post-완납 rate, the
    rate at 납입완료 on a point paying for a year or less, and otherwise
    ``start (end / start)^(y / (n_p - 1))``, whose exponent runs from 0 to 1 over the
    paying years, so that its largest value is at one end, ``start`` at 0 or ``start
    (end / start)`` at 1, as the cell computes each.  This is the largest of the four, each
    formed in the cell's own order, so that it is the largest value the curve can take,
    float for float (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).
    ``Projection.proj_len`` reads it to refuse a ``lapse_be_factor`` under which a lapse
    rate could pass 1.
    """
    start, end, post = lapse_rate_start(), lapse_rate_end(), lapse_rate_post()
    return max(post, end, start * (end / start) ** 0.0, start * (end / start) ** 1.0)


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

lapse_pool_file = "lapse_pool_sec.csv"

mort_table_file = "mort_table.csv"

rate_class_file = "rate_class_table.csv"

prem_rate_file = "prem_rate_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
