# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.TD_FR_SEC.Projection` as ``data``. :mod:`~.TD_FR_SEC.Projection` is parameterized
by ``idx``, a model point's position in the vectors below, so each ``Projection[N]`` is a
separate ItemSpace with its own cells cache; if the readers lived there, every model point
would re-read every file. Holding them in an unparameterized Space reads each file once no
matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/temporaire_deces/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``TD_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Five of the tables are TD_FR_S's.** The rate card, the mortality and lapse tables, the
payment modes and the benefit schedule are the files :mod:`~.TD_FR_S` reads, read here in
place by its own readers: one copy of each table serves both models, so an edit to one
reaches both. The model point table, ``model_point_table_sec.csv``, is this model's own; it
sits beside :mod:`~.TD_FR_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so
the model works wherever the repository is checked out. Each table has a filename
Reference and a reader Cells:

========================  ============================  ==============================
Reference                 Cells                         File
========================  ============================  ==============================
model_point_file          model_point_table()           model_point_table_sec.csv
premium_rate_file         premium_rate_table()          premium_rate_table.csv
mort_table_file           mort_table()                  mort_table.csv
lapse_file                lapse_table()                 lapse_table.csv
freq_loading_file         freq_loading_table()          freq_loading_table.csv
benefit_schedule_file     benefit_schedule()            benefit_schedule.csv
========================  ============================  ==============================

**The model point table is checked as it is read.** Ten of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``; the
opening state of a point in force, ``lapse_cum_init``, ``lapse_cum_prev_anniv_init``,
``cohort_frac_init``, ``tariff_factor_init``, ``prem_pp_init``, ``prem_pp_prev_init`` and
``prem_refund_pp_init``; and ``level_premium``, which a ``constante`` point in force must
give. :func:`model_point_table` refuses a table that lacks one, or any other column a
formula or a check reads but the two a label alone returns, repeats a ``point_id``, or holds
a count, a duration or a state no policy can have, or a policy to be issued more than
``future_horizon_mth`` months after the valuation date, 120 as shipped: future new business
is written over a stated horizon, so that no frame runs longer than cover from issue plus
that horizon. Set to 0, the Reference refuses future new business altogether. A longer
horizon projects in modelx, but the compiled model's caches are sized for the shipped 120
months (``spec_sec.py``): it needs ``t`` there raised to 12 x 57 + the horizon + 1 and a
rebuild, or a frame longer than 804 months raises ``IndexError`` compiled, naming nothing,
where it first reads past the caches. It refuses, too, what :mod:`~.TD_FR_S` projects
without a word or meets only when a projection reaches it: a code that names no form, shape,
sex or smoker status, a key its table lacks, and an age, a window or an amount that is not a
number in its range. The checks run in turn, and the first that fails raises, naming the
missing column or every point that fails it. Whether the contract issues a point, and
whether it is still in cover at the valuation date, are rules of the product, and
``Projection.proj_len`` checks them, against its own References, the contract the compiled
model's caches are sized from as they are from the horizon.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``58.0`` is age 58, and a key that is blank, text or not
whole is refused, naming the file, the column and its lines; so are keys that repeat or
leave a gap the projection would read, naming the keys. A value that is blank, text,
infinite or outside its range is refused, naming the file, the column and its lines,
whether or not a point reads it: a rate is a probability or a fraction of the capital, and
``min`` and ``max`` lose a NaN, or read an infinity as their bound. The check of each table
is in one cells, an int, which every cells made from the table asks first: a table's first
age, :func:`mort_age_first`, or its last policy year, :func:`lapse_last_year`, for the
mortality and the lapse tables, which the projection asks before it reads a rate; and a
count, :func:`card_count` for the rate card, :func:`schedule_count` for the benefit
schedules and :func:`freq_loading_count` for the payment modes, which
:func:`model_point_table` asks before it holds each point's keys to them. A read beyond a
table's extent is refused by the one ``Projection`` cells that reads the table, naming the
point, where :mod:`~.TD_FR_S`'s lookup raises ``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.TD_FR_SEC.Projection` cells reads them but two reporting ones, ``model_point`` and
``prem_freq``, and ``prem_rate_py`` in the words of its refusal, which name the card. Every
other reads the arrays below instead, one element at a time, a model point's attribute being
the element at its position, ``data.issue_age()[idx]``. That is what lets the model compile
to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and each
count or extent of a table is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.TD_FR_S` reads each value. The form of the cotisation becomes a flag, 1
where ``constante``. The rate card and the benefit schedule a point names become a row each,
the cards and the schedules numbered from 0 in the order their files first name them. The
payment mode becomes what its row of *freq_loading_table.csv* holds for it, the instalments,
the loading and the fee, and the months between instalments. ``level_premium`` keeps its
value, beside a 0/1 flag for :mod:`~.TD_FR_S`'s 0, which asks for the level to be derived.
``prem_pp_prev_init`` alone stays NaN where its column is blank, on every point no formula
asks it of. And each table becomes an array indexed by integers: the rate card by card and
age and the mortality table by age, each held from its first age, so that the index is the
attained age less the first; the lapse table by policy year; and the benefit schedules by
schedule and policy year:

==============================  =======  ===================  ==============================
Cells                           dtype    Shape                From
==============================  =======  ===================  ==============================
point_id()                      int64    [point]              the table's index
is_constante()                  int64    [point]              ``premium_form``, 1 where
                                                              ``constante``
issue_age()                     int64    [point]              ``issue_age``
sum_assured()                   float64  [point]              ``sum_assured``
cover_end_age()                 int64    [point]              ``cover_end_age``
ptia_end_age()                  int64    [point]              ``ptia_end_age``
premium_rate_code()             int64    [point]              ``premium_rate_id``, the
                                                              card's row
benefit_schedule_code()         int64    [point]              ``benefit_schedule_id``, the
                                                              schedule's row
rating_factor()                 float64  [point]              ``rating_factor``
prem_instalments()              int64    [point]              ``prem_freq``, its
                                                              ``instalments``
prem_cycle()                    int64    [point]              ``prem_freq``, 12 over its
                                                              ``instalments``
prem_freq_load()                float64  [point]              ``prem_freq``, its
                                                              ``prem_freq_load``
prem_freq_fee()                 float64  [point]              ``prem_freq``, its
                                                              ``prem_freq_fee``
level_premium()                 float64  [point]              ``level_premium``
has_level_premium()             int64    [point]              ``level_premium``, 1 where
                                                              above 0
waiting_period_y()              int64    [point]              ``waiting_period_y``
accident_multiplier()           float64  [point]              ``accident_multiplier``
policy_count()                  float64  [point]              ``policy_count``
duration_mth()                  int64    [point]              ``duration_mth``
lapse_cum_init()                float64  [point]              ``lapse_cum_init``
lapse_cum_prev_anniv_init()     float64  [point]              ``lapse_cum_prev_anniv_init``
cohort_frac_init()              float64  [point]              ``cohort_frac_init``
tariff_factor_init()            float64  [point]              ``tariff_factor_init``
prem_pp_init()                  float64  [point]              ``prem_pp_init``
prem_pp_prev_init()             float64  [point]              ``prem_pp_prev_init``, NaN
                                                              where blank
prem_refund_pp_init()           float64  [point]              ``prem_refund_pp_init``
card_count()                    int      scalar               *premium_rate_table.csv*,
                                                              checked
card_age_first()                int64    [card]               *premium_rate_table.csv*
card_age_last()                 int64    [card]               *premium_rate_table.csv*
premium_rate_table_array()      float64  [card, age]          *premium_rate_table.csv*
mort_age_first()                int      scalar               *mort_table.csv*, checked
mort_age_last()                 int      scalar               *mort_table.csv*
mort_table_array()              float64  [age]                *mort_table.csv*
lapse_last_year()               int      scalar               *lapse_table.csv*, checked
lapse_table_array()             float64  [policy year]        *lapse_table.csv*
freq_loading_count()            int      scalar               *freq_loading_table.csv*,
                                                              checked
schedule_count()                int      scalar               *benefit_schedule.csv*,
                                                              checked
schedule_last_year()            int64    [schedule]           *benefit_schedule.csv*
benefit_schedule_array()        float64  [schedule, year]     *benefit_schedule.csv*
==============================  =======  ===================  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.TD_FR_SEC.Projection`. The compiler types an array cells as a memoryview only once
it has seen that every use of it, in either Space, is an element read: one ``len()``, slice,
loop over it or numpy call on it anywhere, and the cells compiles as a Python object. So an
array derived here reads the table's column, never another cells' array, and a width comes
from a table.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an age, a window or a
duration that is not, by :func:`model_point_table` itself, which numpy would otherwise cast
to the least int64 without a word.

Two of the six deserve a word about what they are and are not.

``premium_rate_table.csv`` is the one genuinely French artefact in the set: a published
*tarif de base annuel* by attained age, in per cent of the guaranteed capital, shipped
here as the decimal fraction the cotisation rule multiplies by. It is a real rate card
of a 2019–2021 vintage, and its shape — including the +38 % step from age 59 to 60
against a trend of about +8 % — is what a fitted curve would smooth away. Use it for
shape, not for level. Every renewal from the valuation date on is struck on its rates times
the point's ``tariff_factor_init``, the re-ratings given since issue that the file does not
hold: ``1.02^5`` beside the card a policy was issued on, where its class has been re-rated
2 % five times since, and 1 beside the card in force, which holds them already. The
cotisation of the policy year a point in force has under way was struck at its last
renewal, and is a column of the model point.

``mort_table.csv`` is the opposite: a **[std] Gompertz-form proxy**,
``0.00400 x 1.09^(age - 58)`` over ages 18–74, not a fitted or homologated table. The
regulatory non-annuity tables TH 00-02 and TF 00-02 are annexed to the arrêté du
20 décembre 2005 and are cited by name in this library rather than redistributed, and no
French insurer publishes a basis of its own. The 9 % per year of age slope is calibrated
on the published tariff grid — the one observable French artefact — and sits at the top
of it rather than inside a tight band: the grid rises at roughly 7–9 % per year of age
from age 35, compounding at 7,7 % over ages 42–58 and 8,98 % over the whole rated span
35 to 74. A tariff gradient is not a mortality gradient, so both the level and the slope
are placeholders. **The anchor a substitute table must preserve is the rate at age 58 =
0.00400**, so the notes' worked example still closes. INSEE's national series is the
intended base for a replacement; it is *population*, not insured, mortality, and the
INSEE page states no licence or reuse conditions — standard open-data terms are assumed
there and that assumption is [unverified], so confirm before redistributing derived CSVs.
Dropping a licensed or company table in place of this one changes the basis with no
formula change, and changes :mod:`~.TD_FR_S` too, which reads the same file.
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

    Inputs are *external* files, not data stored inside the model, so the model
    folder is pure formulas.  The path is resolved at run time from where the model
    was read, following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Ten columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; the seven of a point's opening state; and ``level_premium``,
    :mod:`~.TD_FR_S`'s column, which a ``constante`` point in force must give.  The rest are
    :mod:`~.TD_FR_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs``, which record
    where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on.  *In force* is
    ``duration_mth`` above 0, and *the year entering month 0* the policy year of the month
    before the valuation date, an anniversary at the valuation date being month 0's own
    event:

    1. every column a formula or a check reads is present, ``point_id`` first, then the ten
       in-force columns.  A column a label alone returns, ``policy_id`` or ``issue_date``,
       is not asked for: without it every point projects, and that label raises
       ``KeyError``, as :mod:`~.TD_FR_S`'s does;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, 0 or more;
    4. ``duration_mth`` is a whole number of months below ``2**53`` in size, which numpy
       would otherwise cast to the least int64 without a word: positive for a policy in
       force, 0 for one issued at the valuation date, negative for one issued later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date.  At 0 the model takes no future new business, and the message says so; a
       horizon that is not a whole number of months, 0 or more, is itself refused;
    6. each opening-state column is a number in its range: ``lapse_cum_init``,
       ``lapse_cum_prev_anniv_init`` and ``cohort_frac_init``, shares of the issued cohort,
       from 0 to 1; ``tariff_factor_init``, above 0; ``prem_pp_init`` and
       ``prem_refund_pp_init``, amounts, 0 or more;
    7. a policy not yet in force holds the issue values: 0 for the two lapse ratios and the
       two amounts, 1 for the cohort's share and the card's factor;
    8. a policy in force has struck and collected a cotisation, its first instalment falling
       due at issue: ``prem_pp_init`` and ``prem_refund_pp_init`` are above 0;
    9. a point standing for any policy in force has some of its cohort in force:
       ``cohort_frac_init`` is above 0 where ``policy_count`` is;
    10. the cohort is in force, has lapsed or has claimed, so ``lapse_cum_init`` and
        ``cohort_frac_init`` come to at most 1, to 1.5e-6: an extract may carry each to six
        decimals, and each is then within half a millionth of its value;
    11. ``lapse_cum_prev_anniv_init`` is 0 in the first policy year, fewer than 12 months in
        force, which opened at issue; ``lapse_cum_init`` itself on a point valued on an
        anniversary, whose year opens at the valuation date; and at most ``lapse_cum_init``
        on any, since the share lapsed never falls;
    12. a policy in force 12 months or fewer has been through no re-rating of the card, its
        first anniversary falling in month 0 or later: ``tariff_factor_init`` is 1;
    13. ``prem_pp_prev_init`` is a number above 0 on a point valued mid-year from its second
        policy year on, where a formula reads it, and blank on every other;
    14. ``premium_form`` is revisable or constante, ``benefit_shape`` constant, the only
        shape modelled, ``sex`` M or F and ``smoker`` N or S; ``premium_rate_id`` is a card
        of *premium_rate_table.csv*, ``benefit_schedule_id`` a schedule of
        *benefit_schedule.csv* and ``prem_freq`` a mode of *freq_loading_table.csv*; the
        three ages and ``waiting_period_y`` are whole numbers, 0 or more, which
        :mod:`~.TD_FR_S` reads with ``int``, so that a window of half a year would read as
        none; ``sum_assured`` and ``rating_factor`` are numbers above 0, ``level_premium`` 0
        or more, and ``accident_multiplier`` 1 or more, an *additional* capital;
    15. on a ``constante`` point in force ``level_premium`` is above 0, the cotisation
        struck when the policy was written, and each annual cotisation carried is that and a
        fee, so it is at least that, to a cent;
    16. ``prem_refund_pp_init`` is what the point's own cotisations make it: the instalments
        due before month 0 of the year entering it, shares of ``prem_pp_init``, and
        ``prem_pp_prev_init`` whole where the point carries it.  In the first two policy
        years, up to 23 months in force, there is no other, and it is exactly that; from 24
        on earlier years add to it, and it is no less.  An extract holds each amount to the
        cent, within half a cent of its value, and bills each instalment to the cent too, so
        the three columns can miss by a cent and a half, and by half a cent more for each
        instalment counted: by two cents on an annual payer in its first policy year, and by
        thirteen on a monthly one at 23 months.

    :mod:`~.TD_FR_S` meets few of these, and none that names a point: a blank
    ``level_premium`` derives one, a blank or text amount projects NaN or raises where a
    formula reaches it, and a ``decreasing`` shape projects a constant capital.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_count", "duration_mth", "lapse_cum_init",
                   "lapse_cum_prev_anniv_init", "cohort_frac_init", "tariff_factor_init",
                   "prem_pp_init", "prem_pp_prev_init", "prem_refund_pp_init",
                   "level_premium", "premium_form", "benefit_shape", "sex", "smoker",
                   "premium_rate_id", "benefit_schedule_id", "prem_freq", "issue_age",
                   "cover_end_age", "ptia_end_age", "waiting_period_y", "sum_assured",
                   "rating_factor", "accident_multiplier"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    inf = float("inf")
    count = pd.to_numeric(table["policy_count"], errors="coerce")    # noqa: F821
    bad = table.index[~((count >= 0) & (count < inf))].tolist()
    if bad:
        raise ValueError(f"{name}: policy_count must be a number, 0 or more; it is not at "
                         f"point_id {bad}")
    months = pd.to_numeric(table["duration_mth"], errors="coerce")   # noqa: F821
    bad = table.index[~((months % 1 == 0) & (months.abs() < 2.0 ** 53))].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be a whole number of months below "
                         f"2**53; it is not at point_id {bad}")
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < 2.0 ** 53 and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or more, "
                         f"below 2**53, not {float(horizon)}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, a policy "
                         f"issued at most {int(horizon)} months after the valuation date; "
                         f"it is not at point_id {bad}")
    in_force = months > 0
    state = {}
    for column, rule, holds in (
            ("lapse_cum_init", "a number from 0 to 1, a share of the issued cohort",
             lambda v: (v >= 0) & (v <= 1)),
            ("lapse_cum_prev_anniv_init",
             "a number from 0 to 1, a share of the issued cohort",
             lambda v: (v >= 0) & (v <= 1)),
            ("cohort_frac_init", "a number from 0 to 1, a share of the issued cohort",
             lambda v: (v >= 0) & (v <= 1)),
            ("tariff_factor_init", "a number above 0", lambda v: (v > 0) & (v < inf)),
            ("prem_pp_init", "a number, 0 or more", lambda v: (v >= 0) & (v < inf)),
            ("prem_refund_pp_init", "a number, 0 or more",
             lambda v: (v >= 0) & (v < inf))):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~holds(v)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        state[column] = v
    for column, value in (("lapse_cum_init", 0), ("lapse_cum_prev_anniv_init", 0),
                          ("cohort_frac_init", 1), ("tariff_factor_init", 1),
                          ("prem_pp_init", 0), ("prem_refund_pp_init", 0)):
        bad = table.index[~in_force & (state[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    for column in ("prem_pp_init", "prem_refund_pp_init"):
        bad = table.index[in_force & ~(state[column] > 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be above 0 on a policy in force, "
                             f"whose first instalment fell due at issue; it is not at "
                             f"point_id {bad}")
    lapsed, frac = state["lapse_cum_init"], state["cohort_frac_init"]
    opened = state["lapse_cum_prev_anniv_init"]
    bad = table.index[(count > 0) & ~(frac > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: cohort_frac_init must be above 0 where policy_count is, "
                         f"a point with a policy in force having some of its cohort in "
                         f"force; it is not at point_id {bad}")
    bad = table.index[~(lapsed + frac <= 1.0000015)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_init and cohort_frac_init must come to at "
                         f"most 1, the shares of the issued cohort lapsed and still in "
                         f"force, to 1.5e-6; they do not at point_id {bad}")
    bad = table.index[in_force & (months < 12) & (opened != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_prev_anniv_init must be 0 on a policy in "
                         f"force fewer than 12 months, whose policy year opened at issue; "
                         f"it is not at point_id {bad}")
    bad = table.index[in_force & (months % 12 == 0) & (opened != lapsed)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_prev_anniv_init must be lapse_cum_init on a "
                         f"policy valued on an anniversary, whose policy year opens at the "
                         f"valuation date; it is not at point_id {bad}")
    bad = table.index[~(opened <= lapsed)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_prev_anniv_init must be at most "
                         f"lapse_cum_init, the share lapsed since issue never falling; it "
                         f"is not at point_id {bad}")
    bad = table.index[in_force & (months <= 12)
                      & (state["tariff_factor_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: tariff_factor_init must be 1 on a policy in force 12 "
                         f"months or fewer, whose first anniversary falls in month 0 or "
                         f"later; it is not at point_id {bad}")
    before = pd.to_numeric(table["prem_pp_prev_init"], errors="coerce")  # noqa: F821
    read = in_force & (months > 12) & (months % 12 != 0)
    bad = table.index[read & ~((before > 0) & (before < inf))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_pp_prev_init must be a number above 0 on a policy "
                         f"valued mid-year from its second policy year on; it is not at "
                         f"point_id {bad}")
    bad = table.index[~read & table["prem_pp_prev_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: prem_pp_prev_init must be blank but on a policy valued "
                         f"mid-year from its second policy year on, the only one whose "
                         f"last renewal's rise is history; it is not at point_id {bad}")
    for column, codes in (
            ("premium_form", "revisable or constante"), ("benefit_shape", "constant"),
            ("sex", "M or F"), ("smoker", "N or S")):
        bad = table.index[~table[column].isin(codes.split(" or "))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {codes}; it is not at point_id "
                             f"{bad}")
    freq_loading_count()
    card_count()
    schedule_count()
    modes = freq_loading_table()["instalments"]
    cards = premium_rate_table().index.get_level_values("rate_id")
    schedules = benefit_schedule().index.get_level_values("schedule_id")
    for column, held, what, file in (
            ("premium_rate_id", cards, "a rate_id", premium_rate_file),  # noqa: F821
            ("benefit_schedule_id", schedules, "a schedule_id",
             benefit_schedule_file),                                 # noqa: F821
            ("prem_freq", modes.index, "a prem_freq", freq_loading_file)):  # noqa: F821
        bad = table.index[~table[column].isin(held)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what} of {file}; it is not at "
                             f"point_id {bad}")
    for column in ("issue_age", "cover_end_age", "ptia_end_age", "waiting_period_y"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v % 1 == 0) & (v >= 0) & (v < 2.0 ** 53))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number below 2**53, 0 or "
                             f"more; it is not at point_id {bad}")
    for column, rule, holds in (
            ("sum_assured", "a number above 0", lambda v: (v > 0) & (v < inf)),
            ("rating_factor", "a number above 0", lambda v: (v > 0) & (v < inf)),
            ("level_premium", "a number, 0 or more", lambda v: (v >= 0) & (v < inf)),
            ("accident_multiplier", "a number, 1 or more",
             lambda v: (v >= 1) & (v < inf))):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~holds(v)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
    level = pd.to_numeric(table["level_premium"])                    # noqa: F821
    constante = in_force & (table["premium_form"] == "constante")
    bad = table.index[constante & ~(level > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: level_premium must be above 0 on a constante policy in "
                         f"force, the cotisation struck when it was written; it is not at "
                         f"point_id {bad}")
    year = state["prem_pp_init"]
    for column, v in (("prem_pp_init", year), ("prem_pp_prev_init", before)):
        bad = table.index[constante & (v < level - 0.01)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be at least level_premium, to a cent, "
                             f"on a constante policy in force, its annual cotisation the "
                             f"level one and the fee; it is not at point_id {bad}")
    k = table["prem_freq"].map(modes).astype("float64")
    run = (months - 1) % 12 + 1
    due = (run - 1) // (12 // k) + 1
    owed = before.fillna(0.0) + year * due / k
    cents = 0.015 + 0.005 * (due + k * before.notna())
    paid = state["prem_refund_pp_init"]
    bad = table.index[in_force & (((months < 24) & ((paid - owed).abs() > cents))
                                  | (paid < owed - cents))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_refund_pp_init must be the cotisations collected "
                         f"since issue: prem_pp_prev_init where it is given, and the "
                         f"instalments of prem_pp_init due before month 0, exactly up to "
                         f"23 months in force and at least from 24, to a cent and a half "
                         f"and half a cent for each instalment; it is not at point_id "
                         f"{bad}")
    return table


def premium_rate_table():
    """The tariff rates by rate id and attained age, from *premium_rate_table.csv*.

    An **annual** *tarif de base* by attained age, held as the decimal fraction of the
    guaranteed capital, so the published 1,05 % at age 58 is stored as ``0.0105`` and
    ``sum_assured x prem_rate`` is the annual cotisation before the *surprime* and the
    fractionation loading.  A point in force strikes its renewals on it times
    ``tariff_factor_init``, the re-ratings since issue it does not hold, 1 where it is the
    card in force; what the point pays for the policy year it has under way was struck at
    its last renewal.  :mod:`~.TD_FR_S`'s reader, unchanged; :func:`card_count` checks the
    table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / premium_rate_file,                             # noqa: F821
        index_col=["rate_id", "age"])


def mort_table():
    """The **annual** death rates by attained age, from *mort_table.csv*.

    A **[std]** proxy, not a homologated table; see the Space docstring for what it is
    and what a replacement must preserve.  :mod:`~.TD_FR_S`'s reader, unchanged;
    :func:`mort_age_first` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col="age")               # noqa: F821


def lapse_table():
    """The lapse rates by policy year, read from *lapse_table.csv*.

    The rates are **annual** rates by policy year; ``Projection.lapse_rate_mth`` converts
    them to the month.  ``policy_year`` is the **contractual 1-based** label, 1 to 4, not
    the model's 0-based month index: ``Projection.lapse_rate_base`` reads it through
    ``Projection.policy_year``, on the policy clock.  :mod:`~.TD_FR_S`'s reader, unchanged;
    :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_file, index_col="policy_year")           # noqa: F821


def freq_loading_table():
    """The fractionation loadings and fees by payment frequency.

    Read from *freq_loading_table.csv*: the number of ``instalments`` per policy year,
    the multiplier ``prem_freq_load`` embedded in the cotisation TTC and the fixed annual
    *frais d'échéance* ``prem_freq_fee``, which is a euro amount and not a second
    percentage.  The last two are the only disclosed charge figures in the whole source
    corpus, and the first is what ``Projection.prem_cycle`` and
    ``Projection.prem_inst_pp`` collect them on.  :mod:`~.TD_FR_S`'s reader, unchanged;
    :func:`freq_loading_count` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / freq_loading_file, index_col="prem_freq")      # noqa: F821


def benefit_schedule():
    """The benefit factors by schedule id and policy year, from *benefit_schedule.csv*.

    One schedule ships, ``constant``, whose factor is 1.0 in every year: the capital of
    a French standalone temporaire décès does not amortize, and
    :func:`model_point_table` takes no point of another shape.

    ``policy_year`` is the **contractual 1-based** label, 1 to 57, not the model's 0-based
    month index: ``Projection.benefit_factor`` reads it through ``Projection.policy_year``,
    on the policy clock.  :mod:`~.TD_FR_S`'s reader, unchanged; :func:`schedule_count`
    checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / benefit_schedule_file,                         # noqa: F821
        index_col=["schedule_id", "policy_year"])


def card_count():
    """The number of rate cards *premium_rate_table.csv* holds, the table checked first.

    :func:`model_point_table` asks it before it holds each point's ``premium_rate_id`` to
    the cards, so a table it cannot read is refused before any point of one is projected,
    and so does every cells made from the table.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each line names its card, a ``rate_id``;
    2. each ``age`` is a whole number, read by its value, so ``58.0`` is 58;
    3. each card runs over its ages from the first to the last, one row an age, none below
       0, since the projection reads a rate at each attained age a policy reaches.  Every
       fault is named in one message, an age below 0 and one a card repeats each with its
       lines, and each span of ages a card lacks;
    4. each ``prem_rate`` is a fraction of the guaranteed capital, a number above 0 and at
       most 1: the rise :func:`~.TD_FR_SEC.Projection.shock_lapse_factor` reads divides by
       the cotisation it makes, which a rate of 0 would leave nothing but the fee.
    """
    name = premium_rate_file                                         # noqa: F821
    tbl = premium_rate_table().reset_index()
    lines = tbl.index + 2
    bad = lines[tbl["rate_id"].isna().to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each line must name its rate_id; it does not on line "
                         f"{bad}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages % 1 == 0) & (ages.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53; it is not on "
                         f"line {bad}")
    ages = ages.astype("int64")
    faults = []
    cards = tbl["rate_id"].unique()
    for card in cards:
        mine = ages[tbl["rate_id"] == card]
        for a in sorted(set(mine[(mine < 0) | mine.duplicated()].tolist())):
            faults.append(f"{card}, age {a}, {'below 0, is' if a < 0 else 'repeats'} on "
                          f"lines {(mine.index[mine == a] + 2).tolist()}")
        held = sorted(set(mine.tolist()))
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {card}, "
                              + (f"ages {low + 1} to {high - 1}" if high > low + 2
                                 else f"age {low + 1}"))
    if faults:
        raise ValueError(f"{name}: the ages of each rate_id must run from its first to its "
                         f"last, one row an age, none below 0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["prem_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates > 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prem_rate must be a number above 0 and at most 1; it is "
                         f"not on line {bad}")
    return len(cards)


def card_age_first():
    """The first attained age each card of *premium_rate_table.csv* rates: int64 [card].

    Row ``c`` is a card, numbered from 0 in the order the file first names them, as
    :func:`premium_rate_code` numbers each point's.  ``Projection.prem_rate_py`` refuses an
    age before it, or past :func:`card_age_last`, before it reads the card.  Asks
    :func:`card_count` first, which checks the table.
    """
    card_count()
    tbl = premium_rate_table().reset_index()
    ages = pd.to_numeric(tbl["age"])                                 # noqa: F821
    return ages.groupby(tbl["rate_id"], sort=False).min().to_numpy(dtype="int64")


def card_age_last():
    """The last attained age each card of *premium_rate_table.csv* rates: int64 [card],
    the cards numbered and the table checked as :func:`card_age_first` has them."""
    card_count()
    tbl = premium_rate_table().reset_index()
    ages = pd.to_numeric(tbl["age"])                                 # noqa: F821
    return ages.groupby(tbl["rate_id"], sort=False).max().to_numpy(dtype="int64")


def premium_rate_table_array():
    """The tariff rates by card and attained age, from *premium_rate_table.csv*: float64
    [card, age].

    Row ``c`` is a card, numbered as :func:`card_age_first` numbers them, and column
    ``a - first`` the attained age ``a``, ``first`` being the card's first age, 18 as
    shipped: each card's own ages alone, as wide as the longest card, 57 as shipped, with
    NaN past the last age of a shorter one.  ``basiclife.BasicTerm_SC``'s
    ``mort_table_array`` pads its table from age 0, so that the index is the age; padded so,
    a card moved whole to far ages, which every point on it refuses by name, would make the
    array as wide as its last age (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ``Projection.prem_rate_py`` alone reads it, once it has refused an age the point's card
    does not rate, so no formula reads the padding.  Asks :func:`card_count` first, which
    checks the table: each card runs over its ages without a gap or a repeat, and each rate
    is a number above 0 and at most 1.
    """
    count = card_count()
    tbl = premium_rate_table().reset_index()
    card = tbl["rate_id"].factorize()[0]
    ages = pd.to_numeric(tbl["age"]).astype("int64")                 # noqa: F821
    col = (ages - ages.groupby(card).transform("min")).to_numpy()
    rates = pd.to_numeric(tbl["prem_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full((count, col.max() + 1), np.nan)                    # noqa: F821
    out[card, col] = rates
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_base_py`` asks it, and :func:`mort_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is.  The rules, each
    over the whole table, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1: each ``age`` is a whole number, read by its value; the ages run from
    the first to the last, one row an age, none below 0, every fault named in one message;
    and each ``mort_rate`` is a number from 0 to 1, a probability, which the cap on
    mortality reads: ``min`` keeps its first argument unless a later one compares smaller,
    so a blank would stay NaN there and an infinity read as certain death.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table().reset_index()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages % 1 == 0) & (ages.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53; it is not on "
                         f"line {bad}")
    ages = ages.astype("int64")
    faults = []
    for a in sorted(set(ages[(ages < 0) | ages.duplicated()].tolist())):
        faults.append(f"age {a}, {'below 0, is' if a < 0 else 'repeats'} on lines "
                      f"{lines[(ages == a).to_numpy()].tolist()}")
    held = sorted(set(ages.tolist()))
    if not held:
        raise ValueError(f"{name} holds no age")
    for low, high in zip(held, held[1:]):
        if high > low + 1:
            faults.append("no line holds " + (f"ages {low + 1} to {high - 1}"
                                              if high > low + 2 else f"age {low + 1}"))
    if faults:
        raise ValueError(f"{name}: the ages must run from the first to the last, one row "
                         f"an age, none below 0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return held[0]


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    return int(pd.to_numeric(mort_table().reset_index()["age"]).max())  # noqa: F821


def mort_table_array():
    """The annual death rates by attained age, from *mort_table.csv*: float64 [age].

    Element ``a - first`` is the rate at attained age ``a``, ``first`` being
    :func:`mort_age_first`, 18 as shipped: the table's ages alone, 57 as shipped, and none
    of the ages from 0 a table read by its age would pad, which would make one moved whole
    to far ages as wide as its last (:func:`premium_rate_table_array`).
    ``Projection.mort_rate_base_py`` alone reads it, once it has refused an age outside the
    table.  Asks :func:`mort_age_first` first, which checks the table: one row an age, so no
    element is padding, and each rate a number from 0 to 1.
    """
    first = mort_age_first()
    last = mort_age_last()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last - first + 1, np.nan)                          # noqa: F821
    out[ages - first] = rates
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.TD_FR_S`'s ``tbl.index.max()``.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1: each
    ``policy_year`` is a whole number, read by its value; the years run from 1, one row a
    year, without a gap or a repeat, every fault named in one message; and each
    ``lapse_rate`` is a number from 0 to 1, a probability, which the lapse rate's ``min``
    reads with its bound first, so that a blank would read as certain lapse.
    """
    name = lapse_file                                                # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number below 2**53; it is "
                         f"not on line {bad}")
    years = years.astype("int64")
    faults = []
    for y in sorted(set(years[(years < 1) | years.duplicated()].tolist())):
        faults.append(f"policy_year {y}, {'below 1, is' if y < 1 else 'repeats'} on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    held = [0, *sorted({y for y in years.tolist() if y >= 1})]
    for low, high in zip(held, held[1:]):
        if high > low + 1:
            faults.append("no line holds " + (f"policy years {low + 1} to {high - 1}"
                                              if high > low + 2
                                              else f"policy_year {low + 1}"))
    if faults or held == [0]:
        raise ValueError(f"{name}: the policy years must run from 1, one row a year, "
                         f"without a gap or a repeat; "
                         + ("; ".join(faults) or "no line holds one"))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return held[-1]


def lapse_table_array():
    """The annual lapse rates by policy year, from *lapse_table.csv*: float64 [policy year].

    Element ``y`` is the rate of policy year ``y``, from 1 to :func:`lapse_last_year`, which
    checks the table first: the years run from 1 without a gap.  Element 0, no policy year,
    holds NaN, which no formula reads: ``Projection.lapse_rate_base`` reads a policy year of
    cover, 1 or more, and every year past the last at the last, as :mod:`~.TD_FR_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def schedule_count():
    """The number of schedules *benefit_schedule.csv* holds, the table checked first.

    :func:`model_point_table` asks it before it holds each point's ``benefit_schedule_id``
    to the schedules, and so does every cells made from the table.  The rules are those
    :func:`lapse_last_year` gives its own: each line names its schedule; each
    ``policy_year`` is a whole number; the years of each schedule run from 1, one row a
    year, without a gap or a repeat, every fault named in one message; and each
    ``benefit_factor`` is a number, 0 or more, a multiple of the capital.
    """
    name = benefit_schedule_file                                     # noqa: F821
    tbl = benefit_schedule().reset_index()
    lines = tbl.index + 2
    bad = lines[tbl["schedule_id"].isna().to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each line must name its schedule_id; it does not on "
                         f"line {bad}")
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number below 2**53; it is "
                         f"not on line {bad}")
    years = years.astype("int64")
    faults = []
    schedules = tbl["schedule_id"].unique()
    for schedule in schedules:
        mine = years[tbl["schedule_id"] == schedule]
        for y in sorted(set(mine[(mine < 1) | mine.duplicated()].tolist())):
            faults.append(f"{schedule}, policy_year {y}, "
                          f"{'below 1, is' if y < 1 else 'repeats'} on lines "
                          f"{(mine.index[mine == y] + 2).tolist()}")
        held = [0, *sorted({y for y in mine.tolist() if y >= 1})]
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {schedule}, "
                              + (f"policy years {low + 1} to {high - 1}" if high > low + 2
                                 else f"policy_year {low + 1}"))
    if faults:
        raise ValueError(f"{name}: the policy years of each schedule_id must run from 1, "
                         f"one row a year, without a gap or a repeat; " + "; ".join(faults))
    factors = pd.to_numeric(tbl["benefit_factor"], errors="coerce")  # noqa: F821
    bad = lines[(~((factors >= 0) & (factors < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: benefit_factor must be a number, 0 or more; it is not "
                         f"on line {bad}")
    return len(schedules)


def schedule_last_year():
    """The last policy year of each schedule of *benefit_schedule.csv*: int64 [schedule].

    Row ``s`` is a schedule, numbered from 0 in the order the file first names them, as
    :func:`benefit_schedule_code` numbers each point's.  ``Projection.benefit_factor`` reads
    every later policy year at it, as :mod:`~.TD_FR_S` does.  Asks :func:`schedule_count`
    first, which checks the table.
    """
    schedule_count()
    tbl = benefit_schedule().reset_index()
    years = pd.to_numeric(tbl["policy_year"])                        # noqa: F821
    return years.groupby(tbl["schedule_id"], sort=False).max().to_numpy(dtype="int64")


def benefit_schedule_array():
    """The benefit factors by schedule and policy year, from *benefit_schedule.csv*: float64
    [schedule, policy year].

    Row ``s`` is a schedule, numbered as :func:`schedule_last_year` numbers them, and column
    ``y`` its policy year ``y``, from 1 to its last, as wide as the longest schedule; column
    0, no policy year, and the years past the last of a shorter schedule hold NaN, which no
    formula reads: ``Projection.benefit_factor`` reads a policy year of cover, 1 or more,
    and every year past the last at the last.  Asks :func:`schedule_count` first, which
    checks the table.
    """
    count = schedule_count()
    tbl = benefit_schedule().reset_index()
    schedule = tbl["schedule_id"].factorize()[0]
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    factors = pd.to_numeric(tbl["benefit_factor"])                   # noqa: F821
    out = np.full((count, years.max() + 1), np.nan)                  # noqa: F821
    out[schedule, years] = factors.to_numpy(dtype="float64")
    return out


def freq_loading_count():
    """The number of payment modes *freq_loading_table.csv* holds, the table checked first.

    :func:`model_point_table` asks it before it reads a mode, so every read of the loading,
    the fee and the instalments follows the check.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each line names its
    ``prem_freq``, and no two name one; ``instalments`` is 1, 2, 3, 4, 6 or 12, a number
    that divides the year, since :func:`prem_cycle` is ``12 // instalments`` months and ten
    instalments would fall due every month, twelve a year; ``prem_freq_load`` is a number
    above 0, a multiplier; and ``prem_freq_fee`` a number of euros, 0 or more.
    """
    name = freq_loading_file                                         # noqa: F821
    tbl = freq_loading_table().reset_index()
    lines = tbl.index + 2
    bad = lines[tbl["prem_freq"].isna().to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each line must name its prem_freq; it does not on line "
                         f"{bad}")
    twice = [f"{mode} is on lines {lines[(tbl['prem_freq'] == mode).to_numpy()].tolist()}"
             for mode in tbl["prem_freq"][tbl["prem_freq"].duplicated()].unique()]
    if twice:
        raise ValueError(f"{name}: each prem_freq must have one line; " + "; ".join(twice))
    for column, rule, holds in (
            ("instalments", "1, 2, 3, 4, 6 or 12, a number of instalments that divides the "
             "year", lambda v: v.isin([1, 2, 3, 4, 6, 12])),
            ("prem_freq_load", "a number above 0", lambda v: (v > 0) & (v < float("inf"))),
            ("prem_freq_fee", "a number, 0 or more",
             lambda v: (v >= 0) & (v < float("inf")))):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~holds(v)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not on line {bad}")
    return len(tbl)


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes it.
    Read by value, so that a label written ``3.0`` is 3, and refused when it is first read,
    naming every label at fault, where one is not a whole number, text and a blank among
    them, or is ``2**53`` or more in size.  A projection that names no point reads no label,
    and runs.
    """
    table = model_point_table()
    labels = pd.to_numeric(pd.Series(table.index), errors="coerce")  # noqa: F821
    bad = table.index[~(labels % 1 == 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be a whole "  # noqa: F821
                         f"number; {bad} is not")
    bad = table.index[~(labels.abs() < 2.0 ** 53).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be below 2**53 "  # noqa: F821
                         f"in size; {bad} is not")
    return labels.to_numpy(dtype="int64")


def is_constante():
    """1 where a model point's ``premium_form`` is ``constante``, 0 where ``revisable``:
    int64 [point].

    :mod:`~.TD_FR_S`'s comparison, ``premium_form() == "constante"``, made element by
    element, exactly; :func:`model_point_table` has refused any other form.
    """
    forms = model_point_table()["premium_form"].tolist()
    out = np.zeros(len(forms), dtype="int64")                        # noqa: F821
    for i in range(len(forms)):
        out[i] = 1 if forms[i] == "constante" else 0
    return out


def issue_age():
    """The issue age of every model point: int64 [point].

    :func:`model_point_table` has held it, as every age and the window, to a whole number, 0
    or more and below ``2**53``, so an age written ``58.0`` is the int 58.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def sum_assured():
    """The guaranteed capital of every model point, in euros: float64 [point]."""
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def cover_end_age():
    """The attained age each model point's death cover ends at: int64 [point]."""
    ages = pd.to_numeric(model_point_table()["cover_end_age"])       # noqa: F821
    return ages.to_numpy(dtype="int64")


def ptia_end_age():
    """The attained age each model point's PTIA cover ends at: int64 [point]."""
    ages = pd.to_numeric(model_point_table()["ptia_end_age"])        # noqa: F821
    return ages.to_numpy(dtype="int64")


def premium_rate_code():
    """The row of the rate card each model point's ``premium_rate_id`` names: int64 [point].

    The cards are numbered from 0 in the order *premium_rate_table.csv* first names them, as
    :func:`card_age_first`, :func:`card_age_last` and :func:`premium_rate_table_array`
    number theirs.  :func:`model_point_table` has refused a card the file does not hold,
    naming the point.
    """
    cards = premium_rate_table().index.get_level_values("rate_id").unique().tolist()
    ids = model_point_table()["premium_rate_id"].tolist()
    out = np.zeros(len(ids), dtype="int64")                          # noqa: F821
    for i in range(len(ids)):
        out[i] = cards.index(ids[i])
    return out


def benefit_schedule_code():
    """The row of the benefit schedule each model point's ``benefit_schedule_id`` names:
    int64 [point].

    The schedules are numbered from 0 in the order *benefit_schedule.csv* first names them,
    as :func:`schedule_last_year` and :func:`benefit_schedule_array` number theirs.
    :func:`model_point_table` has refused a schedule the file does not hold, naming the
    point.
    """
    schedules = benefit_schedule().index.get_level_values("schedule_id").unique().tolist()
    ids = model_point_table()["benefit_schedule_id"].tolist()
    out = np.zeros(len(ids), dtype="int64")                          # noqa: F821
    for i in range(len(ids)):
        out[i] = schedules.index(ids[i])
    return out


def rating_factor():
    """The *surprime* multiplier of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["rating_factor"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_instalments():
    """The instalments a policy year of every model point: int64 [point].

    The ``instalments`` *freq_loading_table.csv* gives the point's ``prem_freq``, 1, 2, 3,
    4, 6 or 12 (:func:`freq_loading_count`).  :func:`model_point_table` has refused a mode
    the file does not hold, naming the point.
    """
    modes = model_point_table()["prem_freq"]    # first: it has the table of modes checked
    held = pd.to_numeric(freq_loading_table()["instalments"])        # noqa: F821
    return modes.map(held).to_numpy(dtype="int64")


def prem_cycle():
    """The months between instalments of every model point: int64 [point].

    ``12 // instalments`` of the point's ``prem_freq``, 12 annual, 6 half-yearly, 3
    quarterly and 1 monthly: arithmetic of the elected mode, whose instalments
    :func:`freq_loading_count` has held to a divisor of 12.
    """
    modes = model_point_table()["prem_freq"]    # first: it has the table of modes checked
    held = 12 // pd.to_numeric(freq_loading_table()["instalments"])  # noqa: F821
    return modes.map(held).to_numpy(dtype="int64")


def prem_freq_load():
    """The fractionation multiplier of every model point, *freq_loading_table.csv*'s for its
    ``prem_freq``: float64 [point]."""
    modes = model_point_table()["prem_freq"]    # first: it has the table of modes checked
    held = pd.to_numeric(freq_loading_table()["prem_freq_load"])     # noqa: F821
    return modes.map(held).to_numpy(dtype="float64")


def prem_freq_fee():
    """The fixed annual *frais d'échéance* of every model point, in euros,
    *freq_loading_table.csv*'s for its ``prem_freq``: float64 [point]."""
    modes = model_point_table()["prem_freq"]    # first: it has the table of modes checked
    held = pd.to_numeric(freq_loading_table()["prem_freq_fee"])      # noqa: F821
    return modes.map(held).to_numpy(dtype="float64")


def level_premium():
    """The ``level_premium`` of every model point, in euros a year: float64 [point].

    0 where the level is to be derived, or where the form reads none;
    :func:`has_level_premium` is the flag beside it.
    """
    return pd.to_numeric(model_point_table()["level_premium"]).to_numpy(  # noqa: F821
        dtype="float64")


def has_level_premium():
    """1 where a model point supplies its level cotisation, ``level_premium`` above 0, else
    0: int64 [point].

    :mod:`~.TD_FR_S`'s test, ``level_premium() > 0``: at 0 a ``constante`` point derives the
    level (``Projection.prem_level_pp``).
    """
    given = pd.to_numeric(model_point_table()["level_premium"]) > 0  # noqa: F821
    return given.to_numpy(dtype="int64")


def waiting_period_y():
    """The *délai d'attente* of every model point, in policy years: int64 [point]."""
    years = pd.to_numeric(model_point_table()["waiting_period_y"])   # noqa: F821
    return years.to_numpy(dtype="int64")


def accident_multiplier():
    """The accidental-capital option of every model point: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["accident_multiplier"]).to_numpy(dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size, so
    a duration written ``54.0`` is the int 54.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def lapse_cum_init():
    """The share of the issued cohort that had lapsed at the valuation instant: float64
    [point]."""
    return pd.to_numeric(model_point_table()["lapse_cum_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def lapse_cum_prev_anniv_init():
    """The same share at the anniversary that opened the policy year under way: float64
    [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["lapse_cum_prev_anniv_init"]).to_numpy(dtype="float64")


def cohort_frac_init():
    """The share of the issued cohort in force at the valuation instant: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["cohort_frac_init"]).to_numpy(dtype="float64")


def tariff_factor_init():
    """The re-ratings given before month 0 that the rate card's file does not hold, as one
    factor: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["tariff_factor_init"]).to_numpy(dtype="float64")


def prem_pp_init():
    """The annual cotisation of the policy year entering month 0, fee included: float64
    [point]."""
    return pd.to_numeric(model_point_table()["prem_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_pp_prev_init():
    """The annual cotisation of the policy year before it, fee included: float64 [point],
    NaN where the column is blank.

    :func:`model_point_table` holds it present exactly where a formula reads it, on a point
    valued mid-year from its second policy year on.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["prem_pp_prev_init"]).to_numpy(dtype="float64")


def prem_refund_pp_init():
    """The cotisations collected since issue and before month 0, per policy: float64
    [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["prem_refund_pp_init"]).to_numpy(dtype="float64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

premium_rate_file = "premium_rate_table.csv"

mort_table_file = "mort_table.csv"

lapse_file = "lapse_table.csv"

freq_loading_file = "freq_loading_table.csv"

benefit_schedule_file = "benefit_schedule.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
