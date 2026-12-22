# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.Euro_FR_SEC.Projection` as ``data``. :mod:`~.Euro_FR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with
its own cells cache; if the readers lived there, every model point would re-read every
file. Holding them in an unparameterized Space reads each file once no matter how many
policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/assurance_vie_euro/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Euro_FR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Two of the tables are Euro_FR_S's.** The mortality and lapse tables are the files
:mod:`~.Euro_FR_S` reads, read here in place, to its readers' values: one copy of each table
serves both models, so an edit to one reaches both. The other three are this model's own,
beside the ones :mod:`~.Euro_FR_S` reads and never opened by it: the model point table; the
open vintages of the PPB of each point in force, which :mod:`~.Euro_FR_S` rebuilds as equal
shares of the balance; and the scenario paths, :mod:`~.Euro_FR_S`'s three and one more for
each point restated at a later date, whose path is :mod:`~.Euro_FR_S`'s from that date on.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
ppb_vintages_file       ppb_vintages()              ppb_vintages_sec.csv
mort_table_file         mort_table()                mort_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
fin_rate_file           fin_rate_table()            fin_rate_table_sec.csv
======================  ==========================  ==============================

The three rate tables are read in the order of their lines, by :func:`mort_table_rows`,
:func:`lapse_table_rows` and :func:`fin_rate_table_rows`, which the checks read, so that a
line they name is the file's; the readers above sort those rows by their keys.

**The model point table is checked as it is read.** Seven of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
opening state of a point in force, ``av_pp_init``, ``ppb_pp_init``, ``guar_floor_pp_init``,
``soc_levy_cum_pp_init`` and ``pb_cum_pp_init``, with the vintages of ``ppb_pp_init`` in the
file :func:`ppb_vintages` reads. :func:`model_point_table` refuses a table that lacks a
column a formula or a check reads, but the one a label alone returns, repeats a
``point_id``, or holds a count, a duration or a state no contract can have; a policy to be
issued off a 1 January, or more than ``future_horizon_mth`` months after the valuation date,
120 as shipped, so that future new business is written over a stated horizon, and none at
all where the Reference is 0; and a point electing an `avance`, whose terms no retrieved
document gives. It refuses, too, what :mod:`~.Euro_FR_S` projects without a word or meets
only when a projection reaches it: a blank target rate, which its ``max`` and ``min`` lose,
a code that names no sex or form, a scenario the paths do not hold, and an age, a year, a
rate or an amount that is not a number in its range. The checks run in turn, and the first
that fails raises, naming the missing column or every point that fails it. Whether the
product admits the issue age, and whether the mortality table rates the point, turn on
References of the projection, and ``Projection.proj_len`` checks them.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``58.0`` is age 58, and a key that is blank, text or not
whole is refused, naming the file, the column and its lines; so are keys that repeat or
leave a gap the projection would read, naming the keys. A value that is blank, text,
infinite or outside its range is refused, naming the file, the column and its lines,
whether or not a point reads it: ``min`` and ``max`` lose a NaN, or read an infinity as
their bound. The check of each table is in the cells that gives the table's extent:
:func:`mort_age_first` for the mortality table, which ``Projection.proj_len`` asks;
:func:`lapse_last_year` for the lapse table, which ``Projection.lapse_rate_base`` asks; and
:func:`fin_rate_first` for the scenario paths, which :func:`model_point_table` asks, since
it holds each point's ``scenario_id`` to them. The table's reader asks it first too, so that
whichever cells of this Space is asked first refuses a table in the same words.

Note what is **not** in a file. The crediting rule that actually drives this product —
the target `taux servi`, the dotation and release policy, the FIFO release order, the
expense loadings, the dynamic-surrender coefficients — lives in model point columns and
``Projection`` References rather than in a rate table, and that is not an oversight.
**None of it is published.** Only the outer bounds of the discretion are public: at
least 85% of the `compte financier` and the art. A132-11 technical share must reach
policyholders, and the PPB must be released within eight years. Between those bounds no
insurer publishes its own rule, so every value is a standardization, and putting them
where a reader trips over them is better than filing them in a table that looks like
data.

The three rate tables each carry a ``provenance`` column that says in words what the
numbers are. That column is never read by a formula; it is there so that a file lifted
out of this directory still says what it is.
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

    Indexed by ``point_id``.  Seven columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; and the five of a point's opening state, measured at the
    31 December that closed the last financial year, after its crediting and its levy.  The
    rest are :mod:`~.Euro_FR_S`'s, but ``pols_if_init`` and ``duration_init``, which
    ``policy_count`` and ``duration_mth`` replace, and ``row_kind``, ``source_policy_id``
    and ``source_mth``, which record where the generator took each shipped row from and
    which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on.  *In force* is
    ``duration_mth`` above 0:

    1. every column a formula or a check reads is present, ``point_id`` first.  The one a
       label alone returns, ``policy_id``, is not asked for: without it every point
       projects, and that label raises ``KeyError``, as :mod:`~.Euro_FR_S`'s does;
    2. each ``point_id`` is a whole number, read by its value, and none appears twice;
    3. ``policy_count`` is a number, 0 or more;
    4. ``duration_mth`` is a whole number of months below ``2**53`` in size, which numpy
       would otherwise cast to the least int64 without a word: positive for a contract in
       force, 0 for one issued at the valuation date, negative for one issued later;
    5. no contract is issued more than ``future_horizon_mth`` months after the valuation
       date.  At 0 the model takes no future new business, and the message says so; a
       horizon that is not a whole number of months, 0 or more, is itself refused;
    6. one issued later is issued on a 1 January, ``duration_mth`` a multiple of 12: the
       crediting base takes the balance the financial year opens on, so an initial
       `versement` paid inside the year would earn nothing until the next;
    7. ``sex`` is M or F and ``guarantee_form`` net or gross; and ``avance_on`` is 0: the
       rate, the ceiling and the duration of an `avance` are pushed into a document no
       retrieved contract publishes, so a point electing one is refused, here and nowhere
       else;
    8. ``issue_age``, ``wd_start_year`` and ``ppb_vintages_init`` are whole numbers, 0 or
       more, which :mod:`~.Euro_FR_S` reads with ``int``, so that a year and a half would
       read as one;
    9. ``prem_charge_rate``, ``fee_rate``, ``tmg_rate``, ``ts_target`` and ``soc_levy_rate``
       are numbers from 0 to 1.  A blank target is what :mod:`~.Euro_FR_S` projects with
       every check True, its ``max`` and ``min`` losing the NaN on the way to a PPB that is
       never drawn on;
    10. ``av_pp_init`` is a number above 0, on a contract in force the balance it has and on
        one not yet in force its initial `versement`: :mod:`~.Euro_FR_S` projects an account
        of -1,000 with every check True.  ``prem_gross_pp``, ``wd_pp``,
        ``soc_levy_cum_pp_init`` and ``pb_cum_pp_init`` are numbers, 0 or more;
        ``ppb_pp_init`` one of -0.01 or more, nothing to a cent, which is how a balance
        released to its last euro can close; and ``guar_floor_pp_init`` a finite number of
        either sign, since the `rachats partiels` of a drawdown contract can take out more
        than its `versements` put in;
    11. a contract not yet in force holds the values of its issue: ``guar_floor_pp_init`` is
        ``av_pp_init``, ``soc_levy_cum_pp_init`` and ``pb_cum_pp_init`` are 0,
        ``ppb_pp_init``, the PPB attributed to it, is 0 or more, and ``ppb_vintages_init``,
        the equal vintages that PPB is split across, from 1 to 8;
    12. a contract in force has its vintages in *ppb_vintages_sec.csv*, one by one, so
        ``ppb_vintages_init`` is 0;
    13. ``guar_floor_pp_init`` is at most ``av_pp_init`` plus ``soc_levy_cum_pp_init``, the
        account before levies, which the contract states its floor against and which every
        year's credit lifts further above it: credited interest is never negative.  The
        account after them is no bound: the base of the levy is **[std]**
        (``Projection.soc_levy_pp``), and a levy struck before the `frais de gestion` can
        pass the interest of a year.  Each of the three may be held to the cent, within half
        a cent of its value, so the sum can miss by a cent and a half, and half a cent more
        is allowed;
    14. ``scenario_id`` names a path of *fin_rate_table_sec.csv* that opens no later than
        the first financial year the point is on the books.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_count", "duration_mth", "sex", "issue_age",
                   "av_pp_init", "ppb_pp_init", "ppb_vintages_init", "guar_floor_pp_init",
                   "soc_levy_cum_pp_init", "pb_cum_pp_init", "prem_gross_pp",
                   "prem_charge_rate", "wd_pp", "wd_start_year", "fee_rate", "tmg_rate",
                   "ts_target", "soc_levy_rate", "guarantee_form", "avance_on",
                   "scenario_id"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    ids = pd.to_numeric(table["point_id"], errors="coerce")          # noqa: F821
    bad = (table.index[~((ids % 1 == 0) & (ids.abs() < 2.0 ** 53))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: point_id must be a whole number below 2**53; it is not "
                         f"on line {bad}")
    table = table.assign(point_id=ids.astype("int64")).set_index("point_id")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    inf = float("inf")

    def number(column):
        return pd.to_numeric(table[column], errors="coerce")         # noqa: F821

    def refuse(bad, what):
        points = table.index[bad].tolist()
        if points:
            raise ValueError(f"{name}: {what}; it is not at point_id {points}")

    count = number("policy_count")
    refuse(~((count >= 0) & (count < inf)), "policy_count must be a number, 0 or more")
    months = number("duration_mth")
    refuse(~((months % 1 == 0) & (months.abs() < 2.0 ** 53)),
           "duration_mth must be a whole number of months below 2**53")
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < 2.0 ** 53 and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or more, "
                         f"below 2**53, not {float(horizon)}")
    if horizon == 0:
        refuse(months < 0, "duration_mth must be 0 or more: this model takes no future new "
                           "business")
    refuse(months < -horizon,
           f"duration_mth must be -{int(horizon)} or more, a contract issued at most "
           f"{int(horizon)} months after the valuation date")
    refuse((months < 0) & (months % 12 != 0),
           "duration_mth must be a multiple of 12 on a contract issued after the valuation "
           "date, which is issued on a 1 January")
    in_force = months > 0
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["guarantee_form"].isin(("net", "gross")),
           "guarantee_form must be net or gross")
    refuse(~(number("avance_on") == 0),
           "avance_on must be 0: the terms of an avance are unpublished, and no point "
           "electing one is projected")
    for column in ("issue_age", "wd_start_year", "ppb_vintages_init"):
        v = number(column)
        refuse(~((v % 1 == 0) & (v >= 0) & (v < 2.0 ** 53)),
               f"{column} must be a whole number below 2**53, 0 or more")
    for column in ("prem_charge_rate", "fee_rate", "tmg_rate", "ts_target",
                   "soc_levy_rate"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    av = number("av_pp_init")
    refuse(~((av > 0) & (av < inf)), "av_pp_init must be a number above 0")
    for column in ("prem_gross_pp", "wd_pp", "soc_levy_cum_pp_init", "pb_cum_pp_init"):
        v = number(column)
        refuse(~((v >= 0) & (v < inf)), f"{column} must be a number, 0 or more")
    ppb = number("ppb_pp_init")
    refuse(~((ppb >= -0.01) & (ppb < inf)),
           "ppb_pp_init must be a number, 0 or more to a cent")
    floor = number("guar_floor_pp_init")
    refuse(~((floor > -inf) & (floor < inf)), "guar_floor_pp_init must be a finite number")
    levies, credited = number("soc_levy_cum_pp_init"), number("pb_cum_pp_init")
    refuse(~in_force & (floor != av),
           "guar_floor_pp_init must be av_pp_init on a contract not yet in force, "
           "duration_mth 0 or less")
    for column, v in (("soc_levy_cum_pp_init", levies), ("pb_cum_pp_init", credited)):
        refuse(~in_force & (v != 0),
               f"{column} must be 0 on a contract not yet in force, duration_mth 0 or less")
    refuse(~in_force & (ppb < 0),
           "ppb_pp_init must be 0 or more on a contract not yet in force, duration_mth 0 "
           "or less")
    split = number("ppb_vintages_init")
    refuse(~in_force & ~((split >= 1) & (split <= 8)),
           "ppb_vintages_init must be from 1 to 8 on a contract not yet in force, "
           "duration_mth 0 or less, the equal vintages its PPB is split across")
    refuse(in_force & (split != 0),
           f"ppb_vintages_init must be 0 on a contract in force, whose vintages are in "
           f"{ppb_vintages_file}")                                   # noqa: F821
    refuse(~(floor <= av + levies + 0.02),
           "guar_floor_pp_init must be at most av_pp_init plus soc_levy_cum_pp_init, the "
           "account before levies, to two cents")
    first = fin_rate_first()
    refuse(~table["scenario_id"].isin(first.index),
           f"scenario_id must be a scenario_id of {fin_rate_file}")  # noqa: F821
    entry = (-months).clip(lower=0) // 12
    refuse(entry < table["scenario_id"].map(first),
           "the path of scenario_id must be open by the first financial year the contract "
           "is on the books, 0 or -duration_mth / 12")
    return table


def ppb_vintages():
    """The open PPB vintages of each point in force, from *ppb_vintages_sec.csv*, checked.

    One row a point in force and one column an age, 1 to 8, holding the vintage's balance
    per policy entering month 0, 0.0 where the file holds none.  The **age** of a vintage is
    the number of financial years since the one it was carried in, at the valuation date: 1
    for a dotation of the year just closed, 8 for one that art. A132-16 has applied or paid
    by the end of the year now opening.  ``point_id`` is the only key to a point, and
    nothing else in the file names one.

    The vintages are the state, and ``ppb_pp_init`` is held to them: the projection opens
    the PPB on their sum, so that its balance and its ledger start as one number, and the
    column beside them is the total they must come to.  A contract not yet in force holds no
    row here: the PPB attributed to it at issue is split equally, by ``ppb_vintages_init``,
    in ``Projection.ppb_vintage_pp_init``.

    The checks run over the whole file at once, and the first that fails raises
    ``ValueError``, naming the missing column or the lines, the header line 1, or the points
    it fails on:

    1. the three columns are present, ``point_id``, ``age`` and ``ppb_vintage_pp_init``;
    2. each ``point_id`` and each ``age`` is a whole number below ``2**53`` in size, read by
       its value;
    3. each ``point_id`` is a point of :func:`model_point_table`, and one in force;
    4. each ``age`` is from 1 to 8: a vintage older than that was due before the valuation
       date, and the year now opening has carried none yet;
    5. no ``point_id`` and ``age`` appear together twice;
    6. each ``ppb_vintage_pp_init`` is a number, 0 or more: a release is bounded by the
       vintage it draws on, so none is ever below 0;
    7. ``ppb_pp_init`` is the sum of the point's vintages, 0 where it holds none, to half a
       cent an amount, the vintages and the balance, and half a cent more: an extract may
       hold each to the cent, and eight vintages and a balance can then miss by four cents
       and a half.
    """
    name = ppb_vintages_file                                         # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "age", "ppb_vintage_pp_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    keys = {}
    for column in ("point_id", "age"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = lines(~((v % 1 == 0) & (v.abs() < 2.0 ** 53)))
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number below 2**53; it is "
                             f"not on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()
    months = pd.to_numeric(model_points["duration_mth"])             # noqa: F821
    for held, what in ((model_points.index, f"no point of {points}"),
                       (model_points.index[months > 0],
                        "a contract not yet in force, whose vintages are "
                        "ppb_vintages_init equal ones")):
        strange = ~keys["point_id"].isin(held)
        if strange.any():
            raise ValueError(f"{name}: point_id "
                             f"{sorted(set(keys['point_id'][strange].tolist()))} on line "
                             f"{lines(strange)} is {what}")
    bad = lines(~((keys["age"] >= 1) & (keys["age"] <= 8)))
    if bad:
        raise ValueError(f"{name}: age must be from 1 to 8, the financial years since the "
                         f"one the vintage was carried in; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["age"]],  # noqa: F821
                                      names=["point_id", "age"])
    faults = []
    for p, a in sorted(set(pairs[pairs.duplicated()].tolist())):
        both = (keys["point_id"] == p) & (keys["age"] == a)
        faults.append(f"point_id {p} age {a} is on line {lines(both)}")
    if faults:
        raise ValueError(f"{name}: each point_id and age must have one row; "
                         + "; ".join(faults))
    v = pd.to_numeric(table["ppb_vintage_pp_init"], errors="coerce")  # noqa: F821
    bad = lines(~((v >= 0) & (v < float("inf"))))
    if bad:
        raise ValueError(f"{name}: ppb_vintage_pp_init must be a number, 0 or more; it is "
                         f"not on line {bad}")
    wide = pd.Series(v.to_numpy(dtype="float64"), index=pairs).unstack("age")  # noqa: F821
    wide = wide.reindex(index=model_points.index[months > 0], columns=range(1, 9))
    ppb = pd.to_numeric(model_points["ppb_pp_init"])[months > 0]     # noqa: F821
    slack = 0.005 * (wide.notna().sum(axis=1) + 1) + 0.005
    wide = wide.fillna(0.0)
    bad = wide.index[~((ppb - wide.sum(axis=1)).abs() <= slack)].tolist()
    if bad:
        raise ValueError(f"{points}: ppb_pp_init must be the sum of the point's vintages "
                         f"in {name}, to half a cent an amount and half a cent more; it is "
                         f"not at point_id {bad}")
    return wide


def mort_table_rows():
    """*mort_table.csv*'s rows in the order of its lines, the file's one read.

    :func:`mort_age_first` checks them, naming the file's lines, and :func:`mort_table`
    sorts them by their keys.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_table():
    """The base annual mortality rates by sex and age, from *mort_table.csv*.

    A **[std]** proxy shaped like French population mortality.  The statutory tables -
    TH00-02/TF00-02 and TGH05/TGF05, annexed to the arrêté du 1er août 2006 - are cited
    in the documents but **not redistributed here**, and the Institut des actuaires'
    certified experience tables are not public either, so no permitted insured basis can
    be reproduced.  INSEE population data is the only freely redistributable French
    mortality source, and this is a Makeham curve fitted to its shape.
    ``Projection.mort_be_factor`` carries the allowance for population mortality being
    heavier than insured experience; the table is anchored so that the two together give
    the notes' placeholder ``q = 0.0060`` at male age 60 exactly.  Sorted on read,
    because ``Projection.mort_rate`` indexes into it.  :mod:`~.Euro_FR_S`'s reader's value,
    unchanged: :func:`mort_table_rows` indexed by ``sex`` and ``age`` and sorted, once
    :func:`mort_age_first` has checked the table.
    """
    mort_age_first()
    return mort_table_rows().set_index(["sex", "age"]).sort_index()


def lapse_table_rows():
    """*lapse_table.csv*'s rows in the order of its lines, the file's one read.

    :func:`lapse_last_year` checks them, naming the file's lines, and :func:`lapse_table`
    sorts them by their key.
    """
    return pd.read_csv(input_dir() / lapse_table_file)               # noqa: F821


def lapse_table():
    """The base annual surrender rates by completed policy duration, from *lapse_table.csv*.

    4% at durations 1-7, **8% at duration 8**, 5% at durations 9 and beyond.  The
    duration-8 step is the tax threshold rather than a behavioural guess: the reduced
    7.5% rate and the EUR 4 600 / EUR 9 200 annual allowance both switch on at eight
    years, and a French savings projection with no surrender step there has ignored the
    single strongest driver of French partial-surrender timing.  The **levels** are
    **[std]** - the ACPR publishes aggregate surrender flows with no split by duration,
    age or vintage - and the dynamic term layered on them in ``Projection.lapse_rate``
    matters more than the levels do.  :mod:`~.Euro_FR_S`'s reader's value, unchanged:
    :func:`lapse_table_rows` indexed by ``policy_duration`` and sorted, once
    :func:`lapse_last_year` has checked the table.
    """
    lapse_last_year()
    return lapse_table_rows().set_index("policy_duration").sort_index()


def fin_rate_table_rows():
    """*fin_rate_table_sec.csv*'s rows in the order of its lines, the file's one read.

    :func:`fin_rate_first` checks them, naming the file's lines, and
    :func:`fin_rate_table` sorts them by their keys.
    """
    return pd.read_csv(input_dir() / fin_rate_file)                  # noqa: F821


def fin_rate_table():
    """The financial scenario paths, from *fin_rate_table_sec.csv*.

    Paths by projection year: the fund's `taux de rendement de l'actif` ``r_fin`` and the
    market reference rate ``ref_rate`` the dynamic surrender term keys off.  The key column
    is ``y``, the model's own **projection year**, 0-based: ``y = 0`` is the first financial
    year after the valuation date.  It is named ``y`` and not ``t`` because ``t`` is a
    **month** everywhere else in this model - the table is an annual path and
    ``Projection.r_fin`` reads it at ``proj_year(t) = t // 12``.

    ``base``, ``low`` and ``high`` are :mod:`~.Euro_FR_S`'s three scenarios, row for row, 0
    to 39.  The base path runs 3.30% down to 2.30% over twelve years and stays there,
    anchored to the ACPR's observed asset return - 2.8% in 2025, 2.5% in 2024, half of
    undertakings between 2.4% and 3.3% - and to the reinvestment picture behind it.
    ``ref_rate`` is 2.20% throughout, the 2025 average Livret A rate.  These are
    **[std]** scenarios, not forecasts.

    A row restated from :mod:`~.Euro_FR_S` at a later date stands where that model stands
    then, on the rest of its path: ``base-M60`` is ``base`` from its year 5 on, renumbered
    from 0.  ``base-F24`` is ``base`` put off by two years, for the contract issued then; it
    opens at ``y = 2``, since nothing reads a rate before a contract is on the books.  A
    block of a company's own points needs none of these: every contract in it earns what the
    one fund earns, on one path from the valuation date.

    :mod:`~.Euro_FR_S`'s reader's value on this file: :func:`fin_rate_table_rows` indexed by
    ``scenario_id`` and ``y`` and sorted, once :func:`fin_rate_first` has checked the table.
    """
    fin_rate_first()
    return fin_rate_table_rows().set_index(["scenario_id", "y"]).sort_index()


def mort_age_first():
    """The first attained age *mort_table.csv* rates, by sex, the table checked first.

    :func:`mort_table` and :func:`mort_age_last` ask it first, and ``Projection.proj_len``
    asks both ages before a rate is read, so a table that cannot be read is refused before
    any value of it is.  The rules, each over the whole table, the first that fails raising
    ``ValueError`` and naming the missing column or the lines, the header line 1:

    1. the three columns are present, ``sex``, ``age`` and ``mort_rate``;
    2. each ``sex`` is M or F;
    3. each ``age`` is a whole number, read by its value, so ``58.0`` is 58;
    4. the ages of each sex run from the first to the last, one row an age, none below 0,
       every fault named in one message;
    5. each ``mort_rate`` is a number from 0 to 1, a probability.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table_rows()
    for column in ("sex", "age", "mort_rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(("M", "F"))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages % 1 == 0) & (ages.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53; it is not on "
                         f"line {bad}")
    ages = ages.astype("int64")
    faults, first = [], {}
    for sex in tbl["sex"].unique():
        mine = ages[tbl["sex"] == sex]
        for a in sorted(set(mine[(mine < 0) | mine.duplicated()].tolist())):
            faults.append(f"{sex}, age {a}, {'below 0, is' if a < 0 else 'repeats'} on "
                          f"lines {(mine.index[mine == a] + 2).tolist()}")
        held = sorted(set(mine.tolist()))
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {sex}, "
                              + (f"ages {low + 1} to {high - 1}" if high > low + 2
                                 else f"age {low + 1}"))
        first[sex] = held[0]
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from its first to its "
                         f"last, one row an age, none below 0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return pd.Series(first, dtype="int64")                           # noqa: F821


def mort_age_last():
    """The last attained age *mort_table.csv* rates, by sex, read once
    :func:`mort_age_first` has checked the table."""
    first = mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"])                                 # noqa: F821
    return ages.groupby(tbl["sex"]).max().reindex(first.index).astype("int64")


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, as :func:`lapse_table`
    does, and reads every later policy year at it, :mod:`~.Euro_FR_S`'s ``tbl.index.max()``.
    The rules, the first that fails raising ``ValueError`` and naming the missing column or
    the lines, the header line 1: ``policy_duration`` and ``lapse_rate_base`` are present;
    each ``policy_duration`` is a whole number, read by its value; the durations run from 1,
    one row a year, without a gap or a repeat, every fault named in one message; and each
    ``lapse_rate_base`` is a number from 0 to 1, a probability, which the surrender rate's
    ``min`` reads with its cap first, so that a blank would read as the cap.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table_rows()
    for column in ("policy_duration", "lapse_rate_base"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_duration"], errors="coerce")   # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_duration must be a whole number below 2**53; it "
                         f"is not on line {bad}")
    years = years.astype("int64")
    faults = []
    for y in sorted(set(years[(years < 1) | years.duplicated()].tolist())):
        faults.append(f"policy_duration {y}, {'below 1, is' if y < 1 else 'repeats'} on "
                      f"lines {lines[(years == y).to_numpy()].tolist()}")
    held = [0, *sorted({y for y in years.tolist() if y >= 1})]
    for low, high in zip(held, held[1:]):
        if high > low + 1:
            faults.append("no line holds " + (f"durations {low + 1} to {high - 1}"
                                              if high > low + 2
                                              else f"policy_duration {low + 1}"))
    if faults or held == [0]:
        raise ValueError(f"{name}: the durations must run from 1, one row a year, without "
                         f"a gap or a repeat; "
                         + ("; ".join(faults) or "no line holds one"))
    rates = pd.to_numeric(tbl["lapse_rate_base"], errors="coerce")   # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate_base must be a number from 0 to 1; it is not "
                         f"on line {bad}")
    return held[-1]


def fin_rate_first():
    """The first year of each path of *fin_rate_table_sec.csv*, by ``scenario_id``.

    :func:`model_point_table` asks it for the scenarios the file holds, and
    :func:`fin_rate_table` before it sorts them, so the table is checked before any point is
    projected.  A path is read at its last row in every later year, as :mod:`~.Euro_FR_S`
    reads it, and has no rate before its first, which each point on it must have reached.
    The rules, each over the whole table, the first that fails raising ``ValueError`` and
    naming the missing column or the lines, the header line 1:

    1. the four columns are present, ``scenario_id``, ``y``, ``r_fin`` and ``ref_rate``;
    2. each line names its scenario, a ``scenario_id`` in text, as the projection reads it;
    3. each ``y`` is a whole number, read by its value;
    4. the years of each path run from the first to the last, one row a year, none below 0,
       every fault named in one message;
    5. each ``r_fin`` and each ``ref_rate`` is a finite number, -1 or more: a fund loses at
       most the whole of itself.
    """
    name = fin_rate_file                                             # noqa: F821
    tbl = fin_rate_table_rows()
    for column in ("scenario_id", "y", "r_fin", "ref_rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    named = tbl["scenario_id"].map(lambda v: isinstance(v, str)).to_numpy(dtype=bool)
    bad = lines[~named].tolist()
    if bad:
        raise ValueError(f"{name}: each line must name its scenario_id in text; it does "
                         f"not on line {bad}")
    years = pd.to_numeric(tbl["y"], errors="coerce")                 # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years.abs() < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: y must be a whole number below 2**53; it is not on line "
                         f"{bad}")
    years = years.astype("int64")
    faults, first = [], {}
    for scenario in tbl["scenario_id"].unique():
        mine = years[tbl["scenario_id"] == scenario]
        for y in sorted(set(mine[(mine < 0) | mine.duplicated()].tolist())):
            faults.append(f"{scenario}, y {y}, {'below 0, is' if y < 0 else 'repeats'} on "
                          f"lines {(mine.index[mine == y] + 2).tolist()}")
        held = sorted(set(mine.tolist()))
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {scenario}, "
                              + (f"y {low + 1} to {high - 1}" if high > low + 2
                                 else f"y {low + 1}"))
        first[scenario] = held[0]
    if faults:
        raise ValueError(f"{name}: the years of each scenario_id must run from its first "
                         f"to its last, one row a year, none below 0; " + "; ".join(faults))
    for column in ("r_fin", "ref_rate"):
        rates = pd.to_numeric(tbl[column], errors="coerce")          # noqa: F821
        bad = lines[(~((rates >= -1) & (rates < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, -1 or more; it is "
                             f"not on line {bad}")
    return pd.Series(first, dtype="int64")                           # noqa: F821


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

ppb_vintages_file = "ppb_vintages_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

fin_rate_file = "fin_rate_table_sec.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
