# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Medical_KR_SEC.Projection` as ``data``. :mod:`~.Medical_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/indemnity_medical/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Medical_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Medical_KR_S's.** The mortality, lapse, utilisation, severity,
claim-shape and 본인부담상한제 tables are the files :mod:`~.Medical_KR_S` reads, read here
in place by :mod:`~.Medical_KR_S`'s own readers: one copy of each table serves both
models, so an edit to one reaches both. The model point table,
``model_point_table_sec.csv``, is this model's own, and sits beside
:mod:`~.Medical_KR_S`'s ``model_point_table.csv``, which this model never opens. There is
no companion: the opening state of a point in force is ten scalar columns of its row.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ============================  ==========================
Reference               Cells                         File
======================  ============================  ==========================
model_point_file        model_point_table()           model_point_table_sec.csv
mort_table_file         mort_table()                  mort_table.csv
lapse_table_file        lapse_table()                 lapse_table.csv
utilisation_table_file  utilisation_table()           utilisation_table.csv
severity_table_file     severity_table()              severity_table.csv
claim_shape_file        claim_shape_table()           claim_shape_table.csv
oop_ceiling_file        oop_ceiling_table()           oop_ceiling_table.csv
======================  ============================  ==========================

**The model point table is checked as it is read.** Twelve of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
ten of a point's opening state, the renewal ledger of the policy year in force entering the
valuation month. :func:`model_point_table` refuses a table that lacks one, repeats a
``point_id``, holds a count, a duration or a state no policy can have, or a policy to be
issued more than ``future_horizon_mth`` months after the valuation date, 120 as shipped:
future new business is written over a stated horizon, so that no frame runs longer than
cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.Medical_KR_S` projects without a word or meets
only when a projection reaches it: a flag that is not 0 or 1, which
:mod:`~.Medical_KR_S`'s ``bool(int(...))`` reads as off at 0.5 and as on at 2, and raises
on unnamed at a blank; a sex it does not know; an issue age or a decile that is not a
whole number, which ``int`` truncates, or a decile the 본인부담상한제 does not have; an
issue premium, a rider's share, an annual limit, a per-visit cap, a provider mix, a
suspension rate or a multiplier outside its domain. The checks run in turn, and the first
that fails raises, naming the missing column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file,
the column and its lines, whether or not a point reads it. :mod:`~.Medical_KR_S` reads a
blank rate as NaN, which every flow would carry, and a severity distribution whose
probabilities sum to 0.95 or a negative 본인부담상한액 projects with every check passing
(KRLIB-SEC-PLAN.md §6.4, *S's own defects met*). The check of each table is in the cell a
projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`lapse_last_year` for the lapse
table; :func:`util_band_last` for the utilisation table; :func:`sev_table` for the severity
table; :func:`shape_table` for the claim-shape table; and :func:`oop_ceilings` for the
본인부담상한제 table. A read below the mortality table's first age is refused by the
``Projection`` cell that reads it, naming the point, where :mod:`~.Medical_KR_S`'s lookup
raised ``KeyError``.

.. rubric:: Every one of these files is a [std] construction, and that is a finding

As in :mod:`~.Medical_KR_S`: 보험개발원 (Korea Insurance Development Institute) is the
statutory 보험요율 산출기관 under 보험업법 제176조, and the 장기손해보험 참조순보험요율 it
publishes does not cover 실손의료보험; the 산출방법서, where an insurer's 예정위험률 and
예정사업비율 live, is a 기초서류 filed under 보험업법 제5조제3호 and 제127조 and not
published. There is therefore **no public Korean indemnity-medical morbidity or severity
basis at all**, and every table here is anchored on the aggregate experience the supervisor
does publish; :mod:`~.Medical_KR_S`'s ``Data`` docstring gives each construction. The one
transcription is ``oop_ceiling_table.csv``, the 2026 본인부담상한제 scale. To swap in a
company basis, replace the CSVs with same-schema files, or point the ``*_file`` References
at different names, and clear the cache; the change reaches :mod:`~.Medical_KR_S` too,
which reads the same files.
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

    Indexed by ``point_id``.  Twelve columns are the in-force interface: ``policy_count``
    and ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the ten of a point's opening state, each the
    :mod:`~.Medical_KR_S` value of the policy year in force entering the valuation month,
    the year of policy month ``duration_mth - 1``: its two 기준보험료 (``prem_ge_base_init``
    and ``prem_np_base_init``), its five 요율 상대도 band shares (``band_share_1_init`` to
    ``band_share_5_init``), its 무사고 share (``noclaim_share_init``), and, where read, the
    rated 비급여 claim of a year that closed at the valuation date
    (``claims_np_rated_init``) and the office premium of a year under way
    (``prem_gross_mth_init``).  The rest are :mod:`~.Medical_KR_S`'s, but ``pols_if_init``,
    which ``policy_count`` replaces, and ``row_kind``, ``source_policy_id``,
    ``source_mth`` and ``source_refs``, which record where the generator took each shipped
    row from and which no formula reads.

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
    6. each of ``np_rider``, ``three_np``, ``nhi_covered``, ``reld_on`` and ``noclaim_on``
       is 0 or 1.  :mod:`~.Medical_KR_S` reads each with ``bool(int(...))``, which raises
       an unnamed ``ValueError`` at a blank, reads 0.5 as off and 2 as on;
    7. ``sex`` is M or F;
    8. ``issue_age`` and ``oop_decile`` are whole numbers, below ``2**53`` in size:
       :mod:`~.Medical_KR_S` reads each with ``int``, which truncates 40.9 to 40;
    9. ``oop_decile`` is from 1 to 10, the deciles of the 본인부담상한제 [R10];
    10. ``premium``, the first-year office premium, is a number above 0;
    11. ``np_share``, the rider's share of it, is a number above 0 and below 1 on a point
        holding the rider, ``np_rider`` 1, and 0 on one without: at 0 with the rider its
        premium would be nothing, and without it the share would take the main contract's
        premium away (KRLIB-SEC-PLAN.md §6.4, *Caches and bounds*);
    12. ``annual_limit`` is a number above 0, at most 50,000,000 won, and ``visit_cap`` one
        above 0, at most 200,000 won, the ceilings of the 표준약관 [S1 제5조];
    13. ``clinic_share`` and ``suspend_rate`` are numbers from 0 to 1, a share and an
        annual rate, which past 1 :mod:`~.Medical_KR_S` projects as a complex count;
    14. ``trend_mult`` is a finite number and ``util_mult`` a number, zero or more, a
        multiplier on frequencies;
    15. a policy not yet in force, ``duration_mth`` 0 or less, holds no opening state:
        each of the ten columns is blank, the policy having no year in force;
    16. on a point in force, ``prem_ge_base_init`` is a number above 0, and
        ``prem_np_base_init`` a number above 0 on a point holding the rider and 0 on one
        without, as :mod:`~.Medical_KR_S` holds it;
    17. on a point in force, each ``band_share_b_init`` is a number from 0 to 1, and the
        five sum to 1 within ``band_share_tol``, a partition of the contracts; in the first
        policy year, ``duration_mth`` 12 or less, they are 0, 1, 0, 0 and 0, every contract
        at 2단계; and past it, on a point without the rider, whose rated 비급여 claim is 0
        in every year, bands 2 to 5 are 0, every contract at 1단계, band 1 then 1 within
        the tolerance: each as :mod:`~.Medical_KR_S` holds them.  The tolerance itself is
        refused unless a finite number, at which no sum could fail the rule or every sum
        would, before the sums are compared (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md
        §4);
    18. on a point in force, ``noclaim_share_init`` is a number from 0 to
        ``band_share_1_init``, the product of two years' band-1 shares, and 0 where
        :mod:`~.Medical_KR_S` holds it 0: without the 무사고 할인, ``noclaim_on`` 0, and
        before the third policy year; and on a point without the rider holding the
        discount, from the third policy year, band 1's share squared, within
        ``band_share_tol``, two years at 1단계, as :mod:`~.Medical_KR_S` holds it;
    19. ``claims_np_rated_init`` is a number, zero or more, on a point in force valued on a
        policy anniversary, ``duration_mth`` above 0 and a whole number of years, whose
        renewal at ``t = 0`` draws its band mix from that claim, 0 on such a point without
        the rider; and blank on every other point, which no formula reads it on;
    20. ``prem_gross_mth_init`` is a number above 0 on a point in force valued in the
        middle of a policy year, ``duration_mth`` above 0 and not a whole number of years,
        whose office premium was fixed at the renewal that opened the year; and blank on
        every other point, whose year at ``t = 0``, if any, is priced at the valuation
        date's References.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("prem_ge_base_init", "prem_np_base_init", "band_share_1_init",
             "band_share_2_init", "band_share_3_init", "band_share_4_init",
             "band_share_5_init", "noclaim_share_init", "claims_np_rated_init",
             "prem_gross_mth_init")
    read = ("point_id", "policy_count", "duration_mth", *state, "sex", "issue_age",
            "premium", "np_share", "np_rider", "three_np", "annual_limit", "visit_cap",
            "oop_decile", "clinic_share", "nhi_covered", "trend_mult", "util_mult",
            "reld_on", "noclaim_on", "suspend_rate")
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
    for column in ("np_rider", "three_np", "nhi_covered", "reld_on", "noclaim_on"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    bad = table.index[~table["sex"].isin(("M", "F"))].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not at point_id {bad}")
    for column in ("issue_age", "oop_decile"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
    decile = pd.to_numeric(table["oop_decile"], errors="coerce")     # noqa: F821
    bad = table.index[~((decile >= 1) & (decile <= 10))].tolist()
    if bad:
        raise ValueError(f"{name}: oop_decile must be from 1 to 10; it is not at point_id "
                         f"{bad}")
    v = pd.to_numeric(table["premium"], errors="coerce")             # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium must be a number above 0; it is not at "
                         f"point_id {bad}")
    rider = pd.to_numeric(table["np_rider"], errors="coerce") == 1   # noqa: F821
    share = pd.to_numeric(table["np_share"], errors="coerce")        # noqa: F821
    bad = table.index[rider & ~((share > 0) & (share < 1))].tolist()
    if bad:
        raise ValueError(f"{name}: np_share must be a number above 0 and below 1 on a "
                         f"point holding the rider; it is not at point_id {bad}")
    bad = table.index[~rider & ~(share == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: np_share must be 0 on a point without the rider; it is "
                         f"not at point_id {bad}")
    for column, ceiling in (("annual_limit", 50000000), ("visit_cap", 200000)):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v <= ceiling))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0, at most "
                             f"{ceiling:,} won; it is not at point_id {bad}")
    for column in ("clinic_share", "suspend_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
    v = pd.to_numeric(table["trend_mult"], errors="coerce")          # noqa: F821
    bad = table.index[~((v > -float("inf")) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: trend_mult must be a finite number; it is not at "
                         f"point_id {bad}")
    v = pd.to_numeric(table["util_mult"], errors="coerce")           # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: util_mult must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    in_force = months > 0
    bad = table.index[~in_force & table[list(state)].notna().any(axis=1)].tolist()
    if bad:
        raise ValueError(f"{name}: the opening state must be blank on a policy not yet in "
                         f"force, duration_mth 0 or less; it is not at point_id {bad}")
    ge = pd.to_numeric(table["prem_ge_base_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((ge > 0) & (ge < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_ge_base_init must be a number above 0 on a point "
                         f"in force; it is not at point_id {bad}")
    rider_base = pd.to_numeric(table["prem_np_base_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & rider & ~((rider_base > 0)
                                           & (rider_base < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_np_base_init must be a number above 0 on a point "
                         f"in force holding the rider; it is not at point_id {bad}")
    bad = table.index[in_force & ~rider & ~(rider_base == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: prem_np_base_init must be 0 on a point in force "
                         f"without the rider; it is not at point_id {bad}")
    bands = pd.DataFrame({b: pd.to_numeric(table[f"band_share_{b}_init"],  # noqa: F821
                                            errors="coerce")
                          for b in range(1, 6)})
    bad = table.index[in_force & ~((bands >= 0) & (bands <= 1)).all(axis=1)].tolist()
    if bad:
        raise ValueError(f"{name}: each band_share_b_init must be a number from 0 to 1 on "
                         f"a point in force; it is not at point_id {bad}")
    if not band_share_tol - band_share_tol == 0.0:                   # noqa: F821
        raise ValueError(f"band_share_tol must be a finite number, not "
                         f"{float(band_share_tol)}")                 # noqa: F821
    total = bands[1] + bands[2] + bands[3] + bands[4] + bands[5]
    bad = table.index[in_force & ~((total - 1.0).abs() <= band_share_tol)].tolist()  # noqa: F821
    if bad:
        raise ValueError(f"{name}: the five band_share_b_init must sum to 1 within "
                         f"band_share_tol, {float(band_share_tol)!r}, on a point in force; "
                         f"they do not at point_id {bad}")       # noqa: F821
    first = in_force & (months <= 12)
    year_one = ((bands[1] == 0) & (bands[2] == 1) & (bands[3] == 0) & (bands[4] == 0)
                & (bands[5] == 0))
    bad = table.index[first & ~year_one].tolist()
    if bad:
        raise ValueError(f"{name}: the band shares must be 0, 1, 0, 0 and 0, every "
                         f"contract at 2단계, in the first policy year; they are not at "
                         f"point_id {bad}")
    upper = (bands[2] == 0) & (bands[3] == 0) & (bands[4] == 0) & (bands[5] == 0)
    bad = table.index[in_force & ~rider & (months > 12) & ~upper].tolist()
    if bad:
        raise ValueError(f"{name}: band_share_2_init to band_share_5_init must be 0 on a "
                         f"point without the rider past its first policy year, whose rated "
                         f"claim is 0, every contract at 1단계; they are not at point_id "
                         f"{bad}")
    noclaim = pd.to_numeric(table["noclaim_share_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((noclaim >= 0) & (noclaim <= bands[1]))].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be a number from 0 to "
                         f"band_share_1_init on a point in force; it is not at point_id "
                         f"{bad}")
    year = (months - 1) // 12 + 1
    held_off = (pd.to_numeric(table["noclaim_on"], errors="coerce") == 0) | (year < 3)  # noqa: F821
    bad = table.index[in_force & held_off & ~(noclaim == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be 0 without the noclaim "
                         f"discount and before the third policy year; it is not at "
                         f"point_id {bad}")
    off_square = ~((noclaim - bands[1] * bands[1]).abs() <= band_share_tol)  # noqa: F821
    bad = table.index[in_force & ~rider & ~held_off & off_square].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be band_share_1_init squared, "
                         f"within band_share_tol, {float(band_share_tol)!r}, on a point "  # noqa: F821
                         f"without the rider holding the noclaim discount from the third "
                         f"policy year, two years at 1단계; it is not at point_id {bad}")
    anniversary = in_force & (months % 12 == 0)
    rated = pd.to_numeric(table["claims_np_rated_init"], errors="coerce")  # noqa: F821
    bad = table.index[anniversary & ~((rated >= 0) & (rated < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be a number, zero or more, on "
                         f"a point in force valued on a policy anniversary; it is not at "
                         f"point_id {bad}")
    bad = table.index[anniversary & ~rider & ~(rated == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be 0 on a point without the "
                         f"rider; it is not at point_id {bad}")
    bad = table.index[~anniversary & table["claims_np_rated_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be blank where no year closed "
                         f"at the valuation date, the only one whose claim a renewal at "
                         f"t = 0 reads; it is not at point_id {bad}")
    mid_year = in_force & (months % 12 != 0)
    gross = pd.to_numeric(table["prem_gross_mth_init"], errors="coerce")  # noqa: F821
    bad = table.index[mid_year & ~((gross > 0) & (gross < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_gross_mth_init must be a number above 0 on a point "
                         f"in force valued in the middle of a policy year; it is not at "
                         f"point_id {bad}")
    bad = table.index[~mid_year & table["prem_gross_mth_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: prem_gross_mth_init must be blank where no policy year "
                         f"under way began before the valuation month, whose premium is "
                         f"priced at the valuation date; it is not at point_id {bad}")
    return table


def mort_table():
    """The **[std]** mortality construction by sex and age, from *mort_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    Not a copy of 제10회 경험생명표, which 보험개발원 does not publish in full: a Makeham
    construction fitted to the four summary statistics 국가데이터처 does publish.  Read as
    an annual rate of mortality at 만나이 ``age``.  On this product death is a liability
    *release*, so the usual direction of prudence is inverted.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate`` asks it, and :func:`mort_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches, and
       holds the last age's rate past it.  Every fault is named in one message: an age
       below 0 and an age a sex repeats each with its lines, and each span of ages a sex
       lacks, found from the ages it holds, so that a stray age far past the others is
       named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Medical_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and
       its counts go complex with every check passing (KRLIB-SEC-PLAN.md §6.4, *Caps*).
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
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table.  ``Projection.mort_rate`` holds the rate
    there past it, as :mod:`~.Medical_KR_S` does."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def lapse_table():
    """The **[std]** annual lapse rates by policy year, from *lapse_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    Policy years beyond the last row take that row.  Non-payment lapse only: the
    policyholder's separate right to decline the annual renewal is a different decrement
    and carries its own rate, ``Projection.renewal_decline_rate``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, where
    :mod:`~.Medical_KR_S` read ``tbl.index.max()`` in every call, so a table it cannot read
    is refused before any rate of it is.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``policy_year`` is a whole number, read by its value, below ``2**53`` in size;
    2. the policy years run from 1 to the table's last, one row a year: every policy year
       of a frame up to the last reads its own row, and a gap would read as pandas'
       ``KeyError`` only where a projection reached it.  Every fault is named in one
       message: a year below 1 or repeated with its lines, and each span the table lacks;
    3. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value, which :mod:`~.Medical_KR_S` projects as a complex count.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~(years % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(years.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be below 2**53 in size; it is not on "
                         f"line {bad}")
    years = years.astype("int64")
    faults = []
    for y in sorted(set(years[years < 1])):
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    kept = years[years >= 1]
    for y in sorted(set(kept[kept.duplicated()])):
        faults.append(f"policy_year {y} repeats on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    last = int(kept.max()) if not kept.empty else 0
    expected = 1
    for y in sorted(set(kept.tolist())):
        if y > expected:
            faults.append(f"no line holds "
                          + (f"policy years {expected} to {y - 1}" if y - 1 > expected
                             else f"policy year {expected}"))
        expected = y + 1
    if kept.empty:
        faults.append("no line holds policy year 1")
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1 to {last}, the "
                         f"table's last, one row a year; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return last


def utilisation_table():
    """The **[std]** annual claim frequencies by sex and age band, from
    *utilisation_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`util_band_last` checks the table.
    Indexed by ``sex`` and ``age_start``, the lower edge of the five-year band.  The
    columns are the frequencies of events giving rise to a **paid** claim, per policy per
    year, averaged over a population most of which claims nothing: ``adm_rate``,
    ``visit_rate_ge``, ``visit_rate_np``, ``act_rate_physio``, ``act_rate_inject`` and
    ``act_rate_mri``, plus ``los_days``, the mean length of stay the 상급병실료
    daily-average cap is applied against.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / utilisation_table_file,                        # noqa: F821
        index_col=["sex", "age_start"])


def util_band_last():
    """The lower edge of the utilisation table's last five-year band, the table checked
    first.

    ``Projection.util_band`` asks it, where :mod:`~.Medical_KR_S` read the index's largest
    ``age_start`` in every call, so a table it cannot read is refused before any value of
    it is.  The rules, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1:

    1. each ``sex`` is M or F, the codes the model point table holds;
    2. each ``age_start`` is a whole number, read by its value, below ``2**53`` in size;
    3. each sex holds the bands 0, 5, 10, ... to the table's last, one row a band: a band
       is ``5 (x // 5)`` of the attained age ``x``, held at the last past it, and every band
       a frame reaches reads its own row.  Every fault is named in one message: an
       ``age_start`` that is not a band's edge, a band a sex repeats, each with its lines,
       and each band a sex lacks;
    4. each of the six frequencies, ``adm_rate`` to ``act_rate_mri``, and ``los_days`` is a
       number, zero or more: a count of events a year, or of days.
    """
    name = utilisation_table_file                                    # noqa: F821
    tbl = utilisation_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    starts = pd.to_numeric(tbl["age_start"], errors="coerce")        # noqa: F821
    bad = lines[(~(starts % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(starts.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be below 2**53 in size; it is not on "
                         f"line {bad}")
    starts = starts.astype("int64")
    faults = []
    off = (starts < 0) | (starts % 5 != 0)
    for a in sorted(set(starts[off])):
        faults.append(f"age_start {a}, not a band's edge 0, 5, 10, ..., is on lines "
                      f"{lines[(starts == a).to_numpy()].tolist()}")
    edges = starts[~off]
    last = int(edges.max()) if not edges.empty else 0
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & ~off).to_numpy()
        run = starts[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age_start {a} repeats on lines "
                          f"{lines[group & (starts == a).to_numpy()].tolist()}")
        held = set(run.tolist())
        missing = [a for a in range(0, last + 1, 5) if a not in held]
        if missing:
            faults.append(f"no line holds sex {s}, age_start {missing}")
    if faults:
        raise ValueError(f"{name}: each sex must hold the bands 0, 5, 10, ... to {last}, "
                         f"the table's last, one row a band; " + "; ".join(faults))
    for column in ("adm_rate", "los_days", "visit_rate_ge", "visit_rate_np",
                   "act_rate_physio", "act_rate_inject", "act_rate_mri"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
    return last


def severity_table():
    """The **[std]** discrete cost distribution per event, from *severity_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`sev_table` checks the table.
    Indexed by ``stream`` and ``point``.  Eight streams: ``ge_in`` and ``ge_out`` are the
    급여 본인부담금 per admission and per visit, ``np_in`` and ``np_room`` the 비급여 cost
    per admission excluding and comprising the 상급병실료 차액, ``np_out`` the 비급여 cost
    per visit, and ``physio``, ``inject`` and ``mri`` the per-act cost of the three
    3대비급여 classes.  The deductible is a kinked function of cost, so the shape of each
    distribution, not its mean, decides the claim.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / severity_table_file,                           # noqa: F821
        index_col=["stream", "point"])


def sev_table():
    """The severity table, indexed by ``stream`` and ``point``, checked first.

    ``Projection.sev_points`` reads a stream's rows of it, in the file's order, as
    :mod:`~.Medical_KR_S` reads them, so a table it cannot read is refused before any value
    of it is.  The rules, each over the whole table, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``stream`` is one of the eight the projection reads, ``ge_in``, ``ge_out``,
       ``np_in``, ``np_room``, ``np_out``, ``physio``, ``inject`` and ``mri``, and each of
       the eight has a line: a stream the projection reads and the table lacks would read
       as pandas' ``KeyError``;
    2. each ``point`` is a whole number, read by its value, 1 or more, below ``2**53`` in
       size, and no stream and point appear together twice;
    3. each ``cost`` is a number, zero or more, an amount of money: a negative cost would
       pay a benefit no loss incurred (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*);
    4. each ``prob`` is a number from 0 to 1, a probability;
    5. each stream's probabilities sum to 1 within ``sev_prob_tol``: a distribution summing
       to 0.95 would take 5% of every expected cost away with every check passing.  The
       tolerance itself is refused unless a finite number, before the sums are compared.
    """
    name = severity_table_file                                       # noqa: F821
    tbl = severity_table().reset_index()
    lines = tbl.index + 2
    streams = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")
    faults = []
    bad = lines[(~tbl["stream"].isin(streams)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no stream")
    missing = [s for s in streams if not (tbl["stream"] == s).any()]
    if missing:
        faults.append(f"no line holds stream {missing}")
    if faults:
        raise ValueError(f"{name}: the streams must be {', '.join(streams)}, each on a "
                         f"line; " + "; ".join(faults))
    points = pd.to_numeric(tbl["point"], errors="coerce")            # noqa: F821
    bad = lines[(~((points % 1 == 0) & (points >= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point must be a whole number, 1 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(points.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point must be below 2**53 in size; it is not on line "
                         f"{bad}")
    keys = pd.MultiIndex.from_arrays([tbl["stream"], points.astype("int64")])  # noqa: F821
    faults = []
    for s, p in sorted(set(keys[keys.duplicated()])):
        at = ((tbl["stream"] == s) & (points == p)).to_numpy()
        faults.append(f"stream {s}, point {p} is on lines {lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each stream and point must have one row; "
                         + "; ".join(faults))
    cost = pd.to_numeric(tbl["cost"], errors="coerce")               # noqa: F821
    bad = lines[(~((cost >= 0) & (cost < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: cost must be a number, zero or more; it is not on line "
                         f"{bad}")
    prob = pd.to_numeric(tbl["prob"], errors="coerce")               # noqa: F821
    bad = lines[(~((prob >= 0) & (prob <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prob must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    if not sev_prob_tol - sev_prob_tol == 0.0:                       # noqa: F821
        raise ValueError(f"sev_prob_tol must be a finite number, not "
                         f"{float(sev_prob_tol)}")                   # noqa: F821
    faults = []
    for s in streams:
        at = (tbl["stream"] == s).to_numpy()
        total = sum(prob[at].tolist())
        if not abs(total - 1.0) <= sev_prob_tol:                     # noqa: F821
            faults.append(f"stream {s} sums to {total!r} on lines {lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each stream's prob must sum to 1 within sev_prob_tol, "
                         f"{float(sev_prob_tol)!r}; " + "; ".join(faults))  # noqa: F821
    return severity_table()


def claim_shape_table():
    """The **[std]** distribution of a policy's annual rated 비급여 claim, from
    *claim_shape_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`shape_table` checks the table.
    Indexed by ``bucket``.  ``share`` is the proportion of contracts in the bucket and
    ``claim_amount`` the representative annual rated 비급여 claim of a contract in it, in
    KRW at the anchor cell's first-year level; the model reads the amounts as multiples of
    the table's own mean and rescales them to whatever claim level it is projecting.
    Bucket 0 is the no-claim mass that becomes 1단계.  This is the table the 비급여
    할인·할증 loop runs on.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / claim_shape_file, index_col="bucket")          # noqa: F821


def shape_table():
    """The claim-shape table, indexed by ``bucket``, checked first.

    ``Projection.shape_buckets``, ``Projection.shape_share``, ``Projection.shape_mean`` and
    ``Projection.shape_rel`` read it, in the file's order, as :mod:`~.Medical_KR_S` reads
    it, so a table it cannot read is refused before any value of it is.  The rules, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``bucket`` is a whole number, read by its value, below ``2**53`` in size, and
       no bucket appears twice;
    2. each ``claim_amount`` is a number, zero or more, an annual claim: a negative one
       would sit in 1단계 as no claim at all;
    3. each ``share`` is a number from 0 to 1, a share of the contracts.

    That the shares sum to 1 and the relative amounts average to 1 is
    ``Projection.check_claim_shape``'s, as in :mod:`~.Medical_KR_S`, which a table whose
    shares do not sum to 1 fails.
    """
    name = claim_shape_file                                          # noqa: F821
    tbl = claim_shape_table().reset_index()
    lines = tbl.index + 2
    buckets = pd.to_numeric(tbl["bucket"], errors="coerce")          # noqa: F821
    bad = lines[(~(buckets % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: bucket must be a whole number; it is not on line {bad}")
    bad = lines[(~(buckets.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: bucket must be below 2**53 in size; it is not on line "
                         f"{bad}")
    faults = []
    for k in sorted(set(buckets[buckets.duplicated()].astype("int64"))):
        faults.append(f"bucket {k} is on lines {lines[(buckets == k).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each bucket must have one row; " + "; ".join(faults))
    amounts = pd.to_numeric(tbl["claim_amount"], errors="coerce")    # noqa: F821
    bad = lines[(~((amounts >= 0) & (amounts < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: claim_amount must be a number, zero or more; it is not "
                         f"on line {bad}")
    shares = pd.to_numeric(tbl["share"], errors="coerce")            # noqa: F821
    bad = lines[(~((shares >= 0) & (shares <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: share must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    return claim_shape_table()


def oop_ceiling_table():
    """The 본인부담상한제 annual ceiling by NHI-contribution decile, from
    *oop_ceiling_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`oop_ceilings` checks the table.
    Indexed by ``decile``, 1 to 10, on the 2026 scale.  The NHIS refunds a member's annual
    본인일부부담금 above this amount, and the 표준약관 excludes anything so refundable from
    cover outright, so this is the level at which the 급여 half of the insured loss stops
    accruing.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / oop_ceiling_file, index_col="decile")          # noqa: F821


def oop_ceilings():
    """The 본인부담상한제 table, indexed by ``decile``, checked first.

    ``Projection.oop_ceiling`` reads the point's decile of it, so a table it cannot read is
    refused before any value of it is.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``decile`` is a whole number, read by its value, below ``2**53`` in size;
    2. the deciles are 1 to 10, one row each, the deciles a model point may hold: every
       fault is named in one message, a decile outside them or repeated with its lines, and
       each the table lacks;
    3. each ``ceiling`` is a number above 0, an annual amount of money: a negative ceiling
       would truncate the 급여 claim below nothing with every check passing
       (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*).
    """
    name = oop_ceiling_file                                          # noqa: F821
    tbl = oop_ceiling_table().reset_index()
    lines = tbl.index + 2
    deciles = pd.to_numeric(tbl["decile"], errors="coerce")          # noqa: F821
    bad = lines[(~(deciles % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: decile must be a whole number; it is not on line {bad}")
    bad = lines[(~(deciles.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: decile must be below 2**53 in size; it is not on line "
                         f"{bad}")
    deciles = deciles.astype("int64")
    faults = []
    for k in sorted(set(deciles[(deciles < 1) | (deciles > 10)])):
        faults.append(f"decile {k}, outside 1 to 10, is on lines "
                      f"{lines[(deciles == k).to_numpy()].tolist()}")
    for k in range(1, 11):
        at = (deciles == k).to_numpy()
        if at.sum() > 1:
            faults.append(f"decile {k} repeats on lines {lines[at].tolist()}")
        if at.sum() == 0:
            faults.append(f"no line holds decile {k}")
    if faults:
        raise ValueError(f"{name}: the deciles must be 1 to 10, one row each; "
                         + "; ".join(faults))
    ceilings = pd.to_numeric(tbl["ceiling"], errors="coerce")        # noqa: F821
    bad = lines[(~((ceilings > 0) & (ceilings < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: ceiling must be a number above 0; it is not on line "
                         f"{bad}")
    return oop_ceiling_table()


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

utilisation_table_file = "utilisation_table.csv"

severity_table_file = "severity_table.csv"

claim_shape_file = "claim_shape_table.csv"

oop_ceiling_file = "oop_ceiling_table.csv"

future_horizon_mth = 120

band_share_tol = 1e-12

sev_prob_tol = 1e-12

pd = ("Module", "pandas")
