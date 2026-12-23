# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Child_KR_SEC.Projection` as ``data``. :mod:`~.Child_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/child/``, rather than data stored inside the model. The model folder therefore
holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a diff of
the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Child_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Child_KR_S's.** The mortality, incidence, basis, neonatal, lapse
and 환급률 tables are the files :mod:`~.Child_KR_S` reads, read here in place: one copy of
each table serves both models, so an edit to one reaches both.  :mod:`~.Child_KR_S`'s own
readers are kept beside the cells that check each table, and the projection reads each
table through its check, which reads the file once. The model point table, ``model_point_table_sec.csv``, is this model's
own, and sits beside :mod:`~.Child_KR_S`'s ``model_point_table.csv``, which this model
never opens. No companion: the opening state is each point's few columns.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
the Cells the projection reads it through:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
mort_table_file         mort_rates()                    mort_table.csv
incidence_file          incidence_rates()               incidence_table.csv
basis_file              basis_params()                  basis_table.csv
neonatal_file           neonatal_limbs()                neonatal_table.csv
lapse_table_file        lapse_params()                  lapse_table.csv
av_table_file           av_curves()                     av_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Eight of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, the
waived strand, the four once-only ledgers and the 표준해약공제액 fixed at issue.
:func:`model_point_table` refuses a table that lacks a column a formula or a check reads,
repeats a ``point_id``, holds a count, a duration or a state no policy can have, or a policy
to be issued more than ``future_horizon_mth`` months after the valuation date, 120 as
shipped: future new business is written over a stated horizon, so that no frame runs longer
than cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.Child_KR_S` projects without a word or meets only
when a projection reaches it: a flag that is not 0 or 1, which :mod:`~.Child_KR_S`'s
``bool(int(...))`` raises at unnamed at a blank and reads as off at 0.5; a code it does not
know; an age, a term, a month or a period that is not a whole number, which ``int``
truncates; a point the contract does not issue, off the 만기 ladder or the 납입기간 menu, a
태아 point not issued at 계약나이 0, or a 면책기간 where the contract writes none; and an
amount below 0, a premium of 0 or a share outside 0 to 1 (KRLIB-SEC-PLAN.md §6.7, *S's own
defects met*). The checks run in turn, and the first that fails raises, naming the missing
column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no formula reads, or that leave a gap the projection would read, naming the keys. A
value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it: :mod:`~.Child_KR_S` reads a blank
rate as NaN, which every flow would carry, a rate past 1 as a complex count, and a zero or
negative incidence or first-year lapse rate as a ``math.log`` domain error. The check of
each table is in the cell a projection asks before it reads the table:
:func:`mort_rates`, beside :func:`mort_age_first` and :func:`mort_age_last`, for the
mortality table;
:func:`incidence_rates` for the incidence table; :func:`basis_params` for the basis;
:func:`neonatal_limbs` for the 태아 module; :func:`lapse_params` for the lapse bases; and
:func:`av_curves` for the 환급률 progression.

.. rubric:: The data position for this product is the worst in the library

As in :mod:`~.Child_KR_S`: **no Korean mortality table in this library is a published
table** [REG-R33] [REG-R34], so ``mort_table.csv`` is a **[std] construction** shaped on the
통계청 완전생명표 age pattern [REG-R38] [REG-R39], used for the insured child **and** for the
계약자. Every rate in ``incidence_table.csv`` is a **[std] construction** whose provenance
cell names the authority its shape rests on [REG-R40] [REG-R61] [REG-R41], save the one
published 적용위험률 of the basic contract [S1]. ``basis_table.csv`` carries the scalar
[std] parameters, ``neonatal_table.csv`` the 태아 module's nine limbs, ``lapse_table.csv``
three bases [REG-R27] [S1], and ``av_table.csv`` the published 표준형 환급률 progression
[S2] and its terminal taper. **This model is a mechanics demonstration, not a pricing or
reserving result.** To swap in a company basis, replace the CSVs with same-schema files, or
point the ``*_file`` References at different names, and clear the cache; the change
reaches :mod:`~.Child_KR_S` too, which reads the same files.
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
    following ``annuallife.TradLife_A``, so the model works from any checkout location.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Eight columns are the in-force interface: ``policy_count``,
    the paying strand in force at the valuation date or the count issued, and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; and the opening state, each :mod:`~.Child_KR_S`'s state
    entering the valuation month: ``pols_waived_init``, the waived strand, a count;
    ``frac_open_cancer_init``, ``frac_open_minor_cancer_init``, ``frac_open_cerebral_init``
    and ``frac_open_cardiac_init``, the four once-only ledgers, each a share of the policies
    in force; and ``surr_chg_cap_pp_init``, the 표준해약공제액 fixed at issue.  The rest are
    :mod:`~.Child_KR_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs``, which record
    where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for a
       policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation date,
       so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes no
       future new business, and the message says so; a negative horizon is itself refused,
       and so is one that is not a finite number, at which no comparison would hold, or the
       message's ``int()`` raise, and one that is not a whole number of months, which a
       compiled model would truncate as it is set (KRLIB-SEC-PLAN.md §4, after
       JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. ``foetal``, ``waiver_child``, ``waiver_payer`` and ``broad_def`` are each 0 or 1,
       read by value, where :mod:`~.Child_KR_S`'s ``bool(int(...))`` raised unnamed at a
       blank or a text and read 0.5 as off;
    7. ``policy_id`` is text, which :mod:`~.Child_KR_S` reads with ``str``, so that a number
       would be its digits and a blank the label ``nan``; ``sex`` and ``payer_sex`` are M or
       F, ``cv_form`` std, susp or graded, and ``lapse_basis`` loglinear, disclosed or flat,
       the three :mod:`~.Child_KR_S`'s lapse curve knows;
    8. ``issue_age``, ``birth_month``, ``term_age``, ``prem_period_years``, ``payer_age``,
       ``waiting_mths``, ``reduction_mths`` and ``prem_discount_mths`` are whole numbers,
       below ``2**53`` in size, which :mod:`~.Child_KR_S` reads with ``int``, so that 40.5
       would be 40; and then ``issue_age`` is 0 or more, the 계약나이 of a 태아 point [S8
       제60조] the youngest, so that no frame runs past the 만기 ladder's top from issue at
       0, the contract's longest cover, whatever ``Projection.issue_age_min`` is set to;
    9. ``term_age`` is on the contract's 만기 ladder, 10, 20, 30, 80, 90, 100 or 110 [S2]
       [S4], and ``prem_period_years`` on its 납입기간 menu, 10, 15, 20, 25 or 30 [S2] [S4],
       at most the years of cover, ``term_age - issue_age``: past it the premium would
       outrun the cover, and at a cover of 0 years :mod:`~.Child_KR_S` divides by zero.  The
       issue age, the ladder's top and the 계약자's age are held to the contract by
       ``Projection.proj_len``, through References a variant can move;
    10. a 태아 point is issued at 보험나이 0, its 계약나이 [S8 제60조], and born in policy
        month 1 or later, after the 계약일; any other point's ``birth_month`` is 0.  The cap
        on the pre-birth period, six months [S8 제61조], is ``Projection.proj_len``'s;
    11. ``waiting_mths``, ``reduction_mths`` and ``prem_discount_mths`` are 0 or more, and
        ``waiting_mths`` is 0 below 보험나이 15 and on a 태아 point, where the contract writes
        no 면책기간 [S3] [S11] (KRLIB-SEC-PLAN.md §6.7, *Decided* 8);
    12. ``premium_mth`` is a number above 0, the divisor of ``Projection.acq_cost_months``;
        ``premium_foetal_mth``, ``hosp_daily`` and the eleven ``sa_*`` amounts are numbers, 0
        or more, where :mod:`~.Child_KR_S` projected a negative sum assured without a word;
        ``cv_floor_ratio`` and ``prem_discount_rate`` are numbers from 0 to 1, where a NaN
        floor paid nothing after 납입완료 and a discount past 1 made every premium negative;
        and ``mort_be_factor`` is a number, 0 or more;
    13. ``pols_waived_init`` is a number, 0 or more, and each of the four ledgers a number
        from 0 to 1;
    14. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: a
        waived strand of 0, every ledger 1, and ``surr_chg_cap_pp_init`` blank, its cap
        being computed by :mod:`~.Child_KR_S`'s rule;
    15. a policy in force holds ``surr_chg_cap_pp_init``, a number, 0 or more, the cap fixed
        at its 계약일 (KRLIB-SEC-PLAN.md §6.7, *Decided* 2);
    16. the waived strand is 0 at a ``duration_mth`` at or before the first policy month in
        which a waiver of the point can fire, none having fired yet: month 0 for the
        계약자's, the birth for the child's on an ordinary point and the P코드 carve-out's
        end, ``birth_month + 12``, on a 태아 point; never, where neither waiver is attached;
    17. each ledger is 1 at a ``duration_mth`` at or before ``birth_month``, no diagnosis
        having been made before the birth;
    18. ``lapse_basis`` is a basis *lapse_table.csv* holds, read through
        :func:`lapse_params`, which checks that table first, where :mod:`~.Child_KR_S`
        raised a bare "invalid lapse_basis".
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    flags = ("foetal", "waiver_child", "waiver_payer", "broad_def")
    ledgers = ("frac_open_cancer_init", "frac_open_minor_cancer_init",
               "frac_open_cerebral_init", "frac_open_cardiac_init")
    covers = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "surgery", "fracture", "burn", "liability", "neonatal")
    ints = ("issue_age", "birth_month", "term_age", "prem_period_years", "payer_age",
            "waiting_mths", "reduction_mths", "prem_discount_mths")
    read = ("point_id", "policy_count", "duration_mth", "pols_waived_init", *ledgers,
            "surr_chg_cap_pp_init", "policy_id", "sex", "payer_sex", "cv_form",
            "lapse_basis", *flags, *ints, "premium_mth", "premium_foetal_mth",
            "cv_floor_ratio", "hosp_daily", *[f"sa_{c}" for c in covers],
            "prem_discount_rate", "mort_be_factor")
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
    on = {}
    for column in flags:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
        on[column] = v.astype("int64")
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")), ("payer_sex", ("M", "F")),
                          ("cv_form", ("std", "susp", "graded")),
                          ("lapse_basis", ("loglinear", "disclosed", "flat"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column in ints:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"at point_id {bad}")
        whole[column] = v
    bad = table.index[~(whole["issue_age"] >= 0)].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be 0 or more; it is not at point_id "
                         f"{bad}")
    bad = table.index[~whole["term_age"].isin((10, 20, 30, 80, 90, 100, 110))].tolist()
    if bad:
        raise ValueError(f"{name}: term_age must be 10, 20, 30, 80, 90, 100 or 110, the "
                         f"contract's 만기 ladder; it is not at point_id {bad}")
    years = whole["term_age"] - whole["issue_age"]
    bad = table.index[~(whole["prem_period_years"].isin((10, 15, 20, 25, 30))
                        & (whole["prem_period_years"] <= years))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_period_years must be 10, 15, 20, 25 or 30, at most "
                         f"the years of cover, term_age - issue_age; it is not at point_id "
                         f"{bad}")
    foetal = on["foetal"] == 1
    bad = table.index[foetal & ~((whole["issue_age"] == 0)
                                 & (whole["birth_month"] >= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: a foetal point must be issued at issue_age 0, its "
                         f"gyeyak nai, and born in policy month 1 or later; it is not at "
                         f"point_id {bad}")
    bad = table.index[~foetal & (whole["birth_month"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: birth_month must be 0 on a point that is not foetal; it "
                         f"is not at point_id {bad}")
    for column in ("waiting_mths", "reduction_mths", "prem_discount_mths"):
        bad = table.index[~(whole[column] >= 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or more; it is not at point_id "
                             f"{bad}")
    bad = table.index[(foetal | (whole["issue_age"] < 15))
                      & (whole["waiting_mths"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: waiting_mths must be 0 below boheom nai 15 and on a "
                         f"foetal point, where the contract writes no waiting period; it "
                         f"is not at point_id {bad}")
    v = pd.to_numeric(table["premium_mth"], errors="coerce")         # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth must be a number above 0; it is not at "
                         f"point_id {bad}")
    for column in ("premium_foetal_mth", "hosp_daily", *[f"sa_{c}" for c in covers],
                   "mort_be_factor"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not at "
                             f"point_id {bad}")
    for column in ("cv_floor_ratio", "prem_discount_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not at "
                             f"point_id {bad}")
    waived = pd.to_numeric(table["pols_waived_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((waived >= 0) & (waived < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be a number, 0 or more; it is not "
                         f"at point_id {bad}")
    shares = {}
    for column in ledgers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not at "
                             f"point_id {bad}")
        shares[column] = v
    raw = table["surr_chg_cap_pp_init"]
    cap = pd.to_numeric(raw, errors="coerce")                        # noqa: F821
    issued = months <= 0
    bad = table.index[issued & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be 0 on a policy not yet in force, "
                         f"duration_mth 0 or less; it is not at point_id {bad}")
    for column in ledgers:
        bad = table.index[issued & (shares[column] != 1)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 1 on a policy not yet in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
    bad = table.index[issued & ~raw.isna()].tolist()
    if bad:
        raise ValueError(f"{name}: surr_chg_cap_pp_init must be blank on a policy not yet "
                         f"in force, duration_mth 0 or less, whose cap the model computes; "
                         f"it is not at point_id {bad}")
    bad = table.index[~issued & ~((cap >= 0) & (cap < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: surr_chg_cap_pp_init must be a number, 0 or more, on a "
                         f"policy in force, the cap fixed at its gyeyagil; it is not at "
                         f"point_id {bad}")
    child = (whole["birth_month"] + 12).where(foetal, whole["birth_month"])
    first = child.where(on["waiver_child"] == 1, float("inf"))
    first = first.where(on["waiver_payer"] == 0, 0)
    bad = table.index[(months <= first) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be 0 at a duration_mth at or "
                         f"before the first policy month a waiver of the point can fire; "
                         f"it is not at point_id {bad}")
    for column in ledgers:
        bad = table.index[(months <= whole["birth_month"])
                          & (shares[column] != 1)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 1 at a duration_mth at or before "
                             f"birth_month, no diagnosis having been made; it is not at "
                             f"point_id {bad}")
    held = set(lapse_params().index)
    bad = table.index[~table["lapse_basis"].isin(held)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be a basis {lapse_table_file} holds, "
                         f"{sorted(held)}; it is not at point_id {bad}")  # noqa: F821
    return table.assign(**on)


def mort_table():
    """Annual mortality by sex and 만나이, from *mort_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`mort_rates` checks the table.  A
    **[std] construction**, log-linear between anchor ages shaped on the Korean 완전생명표
    age pattern [REG-R38] [REG-R39]; the 제10회 경험생명표 is published only as summary
    statistics [REG-R33] [REG-R34].  It serves two lives: the insured child, from birth, and
    the 계약자.  The largest age present is 120, where the rate is 1.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"]).sort_index()


def mort_rates():
    """The mortality table, checked, indexed by ``sex`` and ``age``, sorted.

    ``Projection.mort_series`` reads it, where :mod:`~.Child_KR_S` read :func:`mort_table`
    unchecked, and it reads the file once: :func:`mort_table`, :mod:`~.Child_KR_S`'s reader,
    is kept and read by no cell of the projection.  The rules, each over the whole table,
    read in the file's order, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. the three columns ``sex``, ``age`` and ``mort_rate`` are present;
    2. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    3. each sex is M or F, the codes the model point table holds;
    4. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a life reaches.  Every
       fault is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once;
    5. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Child_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and below
       0 it would add lives.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("sex", "age", "mort_rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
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
    return (tbl.assign(age=ages, mort_rate=rates)
            .set_index(["sex", "age"]).sort_index())


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, read from
    :func:`mort_rates`, which checks the table first.  ``Projection.proj_len`` holds it and
    :func:`mort_age_last` to every age from 0 to 120, which :mod:`~.Child_KR_S`'s clamp
    reads."""
    return int(mort_rates().index.get_level_values("age").min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read from
    :func:`mort_rates`, which checks the table first.  ``Projection.proj_len`` holds it at
    120 or past, so that :mod:`~.Child_KR_S`'s clamp to 120 reads an age the table holds at
    every age a frame reads."""
    return int(mort_rates().index.get_level_values("age").max())


def incidence_table():
    """Annual incidence by cause, sex and pivot 만나이, from *incidence_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`incidence_rates` checks the table.
    Eleven causes at fourteen pivot ages from 0 to 100, interpolated log-linearly in
    ``Projection.inc_rate_at``.  The two ``hosp_*`` causes are expected **days** per policy
    year rather than event frequencies; every other cause is an annual event frequency.
    **Every rate here is a [std] construction** save the 일반상해 후유장해 발생률(3~100%) at
    5세, 상해 1급 [S1].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_file,                                # noqa: F821
        index_col=["cause", "sex", "age"]).sort_index()


def incidence_rates():
    """The incidence table, checked, indexed by ``cause``, ``sex`` and ``age``, sorted.

    ``Projection.inc_pivots`` reads it, where :mod:`~.Child_KR_S` read
    :func:`incidence_table` unchecked.  The rules, each over the whole table, read in the
    file's order, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1:

    1. the four columns ``cause``, ``sex``, ``age`` and ``rate`` are present;
    2. each ``cause`` is one of the eleven the projection reads, ``disability``,
       ``disease_disab``, ``cancer``, ``minor_cancer``, ``cerebral``, ``cardiac``,
       ``fracture``, ``burn``, ``hosp_acc``, ``hosp_dis`` and ``liability``, and each
       ``sex`` M or F;
    3. each ``age`` is a whole number, 0 or more, below ``2**53`` in size, read by its
       value, where :mod:`~.Child_KR_S`'s ``int`` would cut 5.5 to 5;
    4. no ``cause``, ``sex`` and ``age`` appear together twice, where the rate read at the
       age would hang on the sort's order;
    5. each cause holds both sexes, at least one pivot each, where :mod:`~.Child_KR_S` read
       an empty list's first pivot;
    6. each ``rate`` is a finite number above 0, the logarithm's domain, where
       :mod:`~.Child_KR_S` met ``math.log`` of 0 unnamed; and on the nine causes that are
       probabilities, all but the two ``hosp_*`` causes, at most 1: past it
       :mod:`~.Child_KR_S`'s monthly rate ``1 - (1 - i)^(1/12)`` has no real value.  A rate
       interpolated between two pivots lies between them, so no rate read passes 1 on these
       causes; on the broad definitions ``Projection.proj_len`` holds the product with
       ``broad_def_factor``.
    """
    name = incidence_file                                            # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("cause", "sex", "age", "rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    days = ("hosp_acc", "hosp_dis")
    causes = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "fracture", "burn", "liability", *days)
    bad = lines[(~tbl["cause"].isin(causes)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: cause must be one of {', '.join(causes)}; it is not on "
                         f"line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages % 1 == 0) & (ages >= 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number, 0 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(ages < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53 in size; it is not on line "
                         f"{bad}")
    ages = ages.astype("int64")
    keys = pd.MultiIndex.from_arrays([tbl["cause"], tbl["sex"], ages])  # noqa: F821
    faults = []
    for c, s, a in sorted(set(keys[keys.duplicated()])):
        hit = (tbl["cause"] == c) & (tbl["sex"] == s) & (ages == a)
        faults.append(f"cause {c} sex {s} age {a} is on line "
                      f"{lines[hit.to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each cause, sex and age must have one row; "
                         + "; ".join(faults))
    absent = [f"{c} {s}" for c in causes for s in ("M", "F")
              if not ((tbl["cause"] == c) & (tbl["sex"] == s)).any()]
    if absent:
        raise ValueError(f"{name}: each cause must hold both sexes, at least one age each; "
                         f"no line holds {absent}")
    rates = pd.to_numeric(tbl["rate"], errors="coerce")              # noqa: F821
    bad = lines[(~((rates > 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate must be a finite number above 0, the logarithm's "
                         f"domain; it is not on line {bad}")
    chance = (~tbl["cause"].isin(days)).to_numpy()
    bad = lines[chance & (~(rates <= 1)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate must be at most 1 on a cause that is a "
                         f"probability, every cause but hosp_acc and hosp_dis; it is not "
                         f"on line {bad}")
    return (tbl.assign(age=ages, rate=rates)
            .set_index(["cause", "sex", "age"]).sort_index())


def basis_table():
    """The scalar [std] parameters of the benefit basis, from *basis_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`basis_params` checks the table.
    Thirteen values, each with its own provenance: the mean 장해지급률 on an accident and on
    a disease impairment, the three surgery rates given a diagnosis, the liability severity,
    the per-stay cap factor, the 50%-severity share that fires the waiver, the 계약자's
    disability-to-mortality ratio, the 누수사고 share, the foetal-loss rate, the
    broad-definition factor and the 순보험료 share of the 표준해약공제액.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / basis_file, index_col="param")                 # noqa: F821


def basis_params():
    """The basis table, checked, indexed by ``param``.

    ``Projection.basis_param`` reads it, where :mod:`~.Child_KR_S` read
    :func:`basis_table` unchecked.  The rules, the first that fails raising ``ValueError``
    and naming the lines, the header line 1, or the parameters:

    1. the two columns ``param`` and ``value`` are present;
    2. each ``param`` is one of the thirteen the projection reads, and no ``param`` appears
       twice;
    3. each of the thirteen is present;
    4. each ``value`` is a finite number;
    5. the shares and the probabilities are from 0 to 1 -- ``disab_severity`` and
       ``disease_disab_severity``, mean 장해지급률; the three ``surgery_rate_*``;
       ``hosp_cap_factor``; ``waiver_disab_share``; ``leak_share``; ``void_rate_ann``, an
       annual rate, past 1 a complex monthly rate; and ``net_prem_ratio`` -- and
       ``liability_severity``, ``payer_disab_ratio`` and ``broad_def_factor`` are 0 or more,
       each a domain chosen where :mod:`~.Child_KR_S` states none.  The products of the
       last two with a rate are held at or below 1 by ``Projection.proj_len``, at the ages a
       point's cover reads.
    """
    name = basis_file                                                # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("param", "value"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    shares = ("disab_severity", "disease_disab_severity", "surgery_rate_cancer",
              "surgery_rate_cerebral", "surgery_rate_cardiac", "hosp_cap_factor",
              "waiver_disab_share", "leak_share", "void_rate_ann", "net_prem_ratio")
    positive = ("liability_severity", "payer_disab_ratio", "broad_def_factor")
    params = (*shares, *positive)
    bad = lines[(~tbl["param"].isin(params)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: param must be one of {', '.join(params)}; it is not on "
                         f"line {bad}")
    faults = []
    for p in sorted(set(tbl["param"][tbl["param"].duplicated()])):
        faults.append(f"{p} is on line {lines[(tbl['param'] == p).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each param must have one row; " + "; ".join(faults))
    absent = [p for p in params if not (tbl["param"] == p).any()]
    if absent:
        raise ValueError(f"{name}: no line holds {absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~(values - values == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number; it is not on line {bad}")
    share = tbl["param"].isin(shares).to_numpy()
    bad = lines[share & (~((values >= 0) & (values <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be from 0 to 1 on a share or a probability, "
                         f"{', '.join(shares)}; it is not on line {bad}")
    bad = lines[~share & (~(values >= 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be 0 or more on {', '.join(positive)}; it is "
                         f"not on line {bad}")
    return tbl.assign(value=values).set_index("param")


def neonatal_table():
    """The 태아 module's nine limbs, from *neonatal_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`neonatal_limbs` checks the table.  Each
    row carries a ``timing`` -- ``birth`` for a 태아보장기간 limb paid at birth, ``block``
    for a limb of the 1년만기 신생아 block -- a frequency per birth, a fixed ``amount``, an
    ``amount_ratio`` to the module's own 가입금액, and the expected number of ``units`` [S1]
    [S8] [R3].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / neonatal_file, index_col="item")               # noqa: F821


def neonatal_limbs():
    """The 태아 module's limbs, checked, indexed by ``item`` in the file's order.

    ``Projection.neonatal_cost_pp`` reads it and sums its limbs in the file's order,
    :mod:`~.Child_KR_S`'s.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. the six columns ``item``, ``timing``, ``freq``, ``amount``, ``amount_ratio`` and
       ``units`` are present;
    2. no ``item`` appears twice, where :mod:`~.Child_KR_S`'s row read would be a frame;
    3. each ``timing`` is ``birth`` or ``block``, the two terms the module pays on;
    4. each of ``freq``, ``amount``, ``amount_ratio`` and ``units`` is a finite number, 0 or
       more.
    """
    name = neonatal_file                                             # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    numbers = ("freq", "amount", "amount_ratio", "units")
    for column in ("item", "timing", *numbers):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    faults = []
    for item in sorted(set(tbl["item"][tbl["item"].duplicated()].astype(str))):
        hit = (tbl["item"].astype(str) == item).to_numpy()
        faults.append(f"{item} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each item must have one row; " + "; ".join(faults))
    bad = lines[(~tbl["timing"].isin(["birth", "block"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: timing must be birth or block; it is not on line {bad}")
    out = {}
    for column in numbers:
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, 0 or more; it is "
                             f"not on line {bad}")
        out[column] = v
    return tbl.assign(**out).set_index("item")


def lapse_table():
    """The three lapse bases, from *lapse_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`lapse_params` checks the table.  Each
    basis carries a first-year rate, the rate reached at 납입완료 and the ultimate rate
    afterwards; ``loglinear`` is the 2024 계리가정 guideline's 원칙모형 [REG-R27] [R11],
    ``disclosed`` the 적용해지율 one carrier publishes [S1], and ``flat`` a level comparison
    vector.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="lapse_basis")     # noqa: F821


def lapse_params():
    """The lapse table, checked, indexed by ``lapse_basis``.

    ``Projection.lapse_param`` and ``Projection.lapse_basis`` read it, and
    :func:`model_point_table` holds each point's basis to it.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. the four columns ``lapse_basis``, ``first_year_rate``, ``completion_rate`` and
       ``ultimate_rate`` are present;
    2. each ``lapse_basis`` is loglinear, disclosed or flat, the three
       ``Projection.lapse_rate`` knows, and none appears twice;
    3. each rate is a number from 0 to 1: past 1 :mod:`~.Child_KR_S`'s monthly rate has no
       real value;
    4. on the ``loglinear`` basis the first-year and completion rates are above 0, the
       logarithm's domain, where :mod:`~.Child_KR_S` met ``math.log`` of 0 unnamed.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    rates = ("first_year_rate", "completion_rate", "ultimate_rate")
    for column in ("lapse_basis", *rates):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bases = ("loglinear", "disclosed", "flat")
    bad = lines[(~tbl["lapse_basis"].isin(bases)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be loglinear, disclosed or flat; it is "
                         f"not on line {bad}")
    faults = []
    for b in sorted(set(tbl["lapse_basis"][tbl["lapse_basis"].duplicated()])):
        hit = (tbl["lapse_basis"] == b).to_numpy()
        faults.append(f"{b} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each lapse_basis must have one row; "
                         + "; ".join(faults))
    out = {}
    for column in rates:
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        out[column] = v
    logged = (tbl["lapse_basis"] == "loglinear").to_numpy()
    for column in ("first_year_rate", "completion_rate"):
        bad = lines[logged & (~(out[column] > 0)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be above 0 on the loglinear basis, "
                             f"the logarithm's domain; it is not on line {bad}")
    return tbl.assign(**out).set_index("lapse_basis")


def av_table():
    """The 해약환급금 progression, read from *av_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`av_curves` checks the table.  Two curves
    in one file, keyed by the ``curve`` column: ``build``, the published 표준형 환급률 grid
    of a current 상품요약서 [S2], indexed by duration in years and held flat beyond 60, and
    ``taper``, the terminal collapse, indexed by the fraction of the 보험기간 run off.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / av_table_file,                                 # noqa: F821
        index_col=["curve", "key"]).sort_index()


def av_curves():
    """The 환급률 progression, checked, indexed by ``curve`` and ``key``, sorted.

    ``Projection.refund_build`` and ``Projection.refund_taper`` read it, each scanning its
    curve's keys in order, as :mod:`~.Child_KR_S` scans them.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. the three columns ``curve``, ``key`` and ``value`` are present;
    2. each ``curve`` is ``build`` or ``taper``;
    3. each ``key`` is a finite number, and no ``curve`` and ``key`` appear together twice,
       where :mod:`~.Child_KR_S`'s interpolation between two equal keys divided by zero;
    4. each curve holds at least one key;
    5. each ``value`` is a finite number, 0 or more, a ratio to the premiums paid, and on the
       ``taper`` at most 1, a share of the build-up value, each a domain chosen.
    """
    name = av_table_file                                             # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("curve", "key", "value"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bad = lines[(~tbl["curve"].isin(["build", "taper"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: curve must be build or taper; it is not on line {bad}")
    keys = pd.to_numeric(tbl["key"], errors="coerce")                # noqa: F821
    bad = lines[(~(keys - keys == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: key must be a finite number; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([tbl["curve"], keys])          # noqa: F821
    faults = []
    for c, k in sorted(set(pairs[pairs.duplicated()])):
        hit = ((tbl["curve"] == c) & (keys == k)).to_numpy()
        faults.append(f"curve {c} key {k!r} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each curve and key must have one row; "
                         + "; ".join(faults))
    absent = [c for c in ("build", "taper") if not (tbl["curve"] == c).any()]
    if absent:
        raise ValueError(f"{name}: each curve must hold at least one key; no line holds "
                         f"{absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~((values >= 0) & (values < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number, 0 or more; it is not on "
                         f"line {bad}")
    taper = (tbl["curve"] == "taper").to_numpy()
    bad = lines[taper & (~(values <= 1)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be at most 1 on the taper; it is not on line "
                         f"{bad}")
    return (tbl.assign(key=keys, value=values)
            .set_index(["curve", "key"]).sort_index())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

incidence_file = "incidence_table.csv"

basis_file = "basis_table.csv"

neonatal_file = "neonatal_table.csv"

lapse_table_file = "lapse_table.csv"

av_table_file = "av_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
