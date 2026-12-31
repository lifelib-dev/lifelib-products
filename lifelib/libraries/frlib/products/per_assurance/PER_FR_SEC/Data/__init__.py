# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.PER_FR_SEC.Projection` as ``data``. :mod:`~.PER_FR_SEC.Projection` is parameterized
by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its own cells
cache; if the readers lived there, every model point would re-read every file. Holding
them in an unparameterized Space reads each file once no matter how many policies are
projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/per_assurance/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``PER_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Four of the tables are PER_FR_S's.** The assumption tables are the files
:mod:`~.PER_FR_S` reads, read here in place, to its readers' values: one copy of each serves
both models, so an edit to one reaches both. The model point table is this model's own,
beside the one :mod:`~.PER_FR_S` reads and never opened by it.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
allocation_grid_file    allocation_grid()               allocation_grid.csv
mort_table_file         mort_table()                    mort_table.csv
exit_table_file         exit_table()                    exit_table.csv
annuity_factor_file     annuity_factor_table()          annuity_factor.csv
======================  ==============================  ==========================

Four of the five carry a compound key, because every one of them is a *ladder* rather
than a single number. ``allocation_grid`` is indexed by
(``allocation_profile``, ``years_to_horizon``) so the four qualified profiles of the
de-risking arrêté sit in one file and an insurer ladder finer than the four regulatory
bands substitutes without touching a formula; ``mort_table`` by (``sex``, ``age``);
``exit_table`` by (``compartment``, ``duration``), because compartment 3 is closed to the
main-residence early-release case and therefore does not carry the same decrement as
compartments 1 and 2; and ``annuity_factor_table`` by (``sex``, ``age``).

**The model point table is checked as it is read.** Five of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
three amounts a plan opens with, its two supports and its *garantie plancher* base.
:func:`model_point_table` refuses a table that lacks a column a formula or a check reads,
but those a label alone returns, repeats a ``point_id``, or holds a count, a duration or an
amount no plan can have; and a plan to be opened more than ``future_horizon_mth`` months
after the valuation date, 120 as shipped, so that future new business is written over a
stated horizon, and none at all where the Reference is 0. It refuses, too, what
:mod:`~.PER_FR_S` projects without a word or meets only when a formula reaches it: a support
below 0, a rate that is not a number in its range, an election the contract does not admit,
a year and a half where a whole number is read, a horizon the annuity table does not rate.
The checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it. What depends on a Reference of the projection, ``Projection.proj_len``
checks.

**Each assumption table is checked before a value of it is read**, by :func:`year_table` or
:func:`age_table`. Its keys are read by their value, so an age written ``55.0`` is age 55,
and a key that is blank, text or not whole is refused, naming the file, the column and its
lines; so are keys that repeat, and years or ages that leave a gap where the projection
reads each in turn. A value that is blank, text, infinite or outside its range is refused,
whether or not a point reads it.

**The glide path being a file is the point of the file list.** It is the product's
dominant financial lever — moving the *équilibré* grid to the *prudent* one replaces most
of a 5.00% UC return with a 3.38% euro return over the anchor cell's twelve years — and
the regulatory grid is a *minimum* that insurers may sit above and restate unilaterally.
A published grid is a snapshot, so it belongs in a table a reader can edit and diff, not
in a chain of ``if`` statements.

**What is not in a file, and why.** The charge levels — the entry loading, the two
management charges, the arbitrage rate, the *frais d'arrérages* — are ``Projection``
References rather than table columns. The *encadré* requires maxima to be disclosed and
caps nothing, so a charge level is never a contractual constant, and the sampled range is
wide: entry loadings from 0% to 4.80%, euro management charges from 0.50% to 2.30%. Every
adopted level is a standardization, and putting them where a reader trips over them is
better than filing them in a table that looks like data.

To swap in a licensed basis — TH 00-02 / TF 00-02 for the death benefit during
accumulation, or the generational TGH05 / TGF05 for the annuity conversion, neither of
which is redistributed here — replace ``mort_table.csv`` or ``annuity_factor.csv`` with a
same-schema file, or point ``mort_table_file`` / ``annuity_factor_file`` at a different
name, then clear the cache. No formula changes.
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

    Indexed by ``point_id``.  Five columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the months since the plan's first *versement* at the valuation date,
    as in ``basiclife.BasicTerm_SE``; and ``av_euro_pp_init``, ``av_uc_pp_init`` and
    ``death_floor_pp_init``, the balances of the two supports and the *garantie plancher*
    base at the start of month 0, before any month-0 event, or on a plan not yet in force
    those it is opened with.  ``age_at_entry`` is the holder's age when the plan's years
    started.  The rest are :mod:`~.PER_FR_S`'s, but ``row_kind``, ``source_policy_id`` and
    ``source_mth``, which record where the generator took each shipped row from and which
    no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on.  *In force* is
    ``duration_mth`` above 0:

    1. every column a formula or a check reads is present, ``point_id`` first.  The two a
       label alone returns, ``policy_id`` and ``deduction_elected``, are not asked for:
       without one every point projects, and the label of its name raises ``KeyError``, as
       :mod:`~.PER_FR_S`'s does;
    2. each ``point_id`` is a whole number, read by its value, and none appears twice;
    3. ``policy_count`` is a number, 0 or more;
    4. ``duration_mth`` is a whole number of months below ``2**53`` in size, which numpy
       would otherwise cast to the least int64 without a word: positive for a plan in
       force, 0 for one opened at the valuation date, negative for one opened later;
    5. no plan is opened more than ``future_horizon_mth`` months after the valuation date.
       At 0 the model takes no future new business, and the message says so; a horizon that
       is not a whole number of months, 0 or more, is itself refused;
    6. ``sex`` is M or F, ``compartment`` c1, c2 or c3, ``exit_form`` one of
       capital_single, capital_staged, annuity and mixed, ``mort_basis`` flat or table, and
       ``death_floor_flag`` True or False, which :mod:`~.PER_FR_S` reads with ``bool``, so
       that a blank is a cover;
    7. ``allocation_profile`` is a profile of *allocation_grid.csv* and ``compartment`` one
       *exit_table.csv* rates; and ``sex`` one *mort_table.csv* rates where ``mort_basis``
       is table, where :mod:`~.PER_FR_S` raises the table's ``KeyError``;
    8. ``age_at_entry`` and ``retirement_age`` are whole numbers, 0 or more, and
       ``capital_instalments`` one of 1 or more, which :mod:`~.PER_FR_S` reads with ``int``,
       so that a year and a half would read as one;
    9. ``exit_form`` is annuity on a c3 plan, whose rights are delivered no other way;
    10. ``annuity_share`` is above 0 and below 1 where ``exit_form`` is mixed.  On the other
        forms it is 1 or 0, as the form says, or blank, since nothing reads it there;
        and ``capital_instalments`` is 1 but where ``exit_form`` is capital_staged;
    11. ``retirement_age`` is an age *annuity_factor.csv* rates for the point's sex where a
        share of the plan is converted, ``exit_form`` annuity or mixed: there alone the
        factor enters a cash flow, and there :mod:`~.PER_FR_S` raises ``KeyError``;
    12. ``premium``, ``av_euro_pp_init`` and ``av_uc_pp_init`` are numbers, 0 or more.
        :mod:`~.PER_FR_S` projects a support of -100 with every check True;
    13. ``death_floor_pp_init`` is a finite number of either sign, since a release from a
        balance that has grown can pass the *versements* it came from, or blank.  It may
        stand above the account, and not after a loss alone: the charges are not in it, and
        the guarantee of a plan not yet in force need not take off one its money bore on the
        way in.
        ``Projection.proj_len`` refuses a blank where a claim reads the base;
    14. ``mort_rate_flat`` is a number from 0 to 1 where ``mort_basis`` is flat: nothing
        reads it elsewhere, and elsewhere it may be blank.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_count", "duration_mth", "age_at_entry", "sex",
                   "retirement_age", "compartment", "allocation_profile", "premium",
                   "av_euro_pp_init", "av_uc_pp_init", "death_floor_pp_init",
                   "death_floor_flag", "exit_form", "annuity_share",
                   "capital_instalments", "mort_basis", "mort_rate_flat"):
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
           f"duration_mth must be -{int(horizon)} or more, a plan opened at most "
           f"{int(horizon)} months after the valuation date")
    for column, codes, said in (
            ("sex", ("M", "F"), "M or F"),
            ("compartment", ("c1", "c2", "c3"), "c1, c2 or c3"),
            ("exit_form", ("capital_single", "capital_staged", "annuity", "mixed"),
             "capital_single, capital_staged, annuity or mixed"),
            ("mort_basis", ("flat", "table"), "flat or table")):
        refuse(~table[column].isin(codes), f"{column} must be {said}")
    flag = table["death_floor_flag"].map(lambda v: str(v).strip().lower())
    refuse(~flag.isin(("true", "false", "1", "0", "1.0", "0.0")),
           "death_floor_flag must be True or False")
    table = table.assign(death_floor_flag=flag.isin(("true", "1", "1.0")))
    form, tabled = table["exit_form"], table["mort_basis"] == "table"
    refuse(~table["allocation_profile"].isin(allocation_grid().index.get_level_values(0)),
           f"allocation_profile must be a profile of {allocation_grid_file}")  # noqa: F821
    refuse(~table["compartment"].isin(exit_table().index.get_level_values(0)),
           f"compartment must be one {exit_table_file} rates")       # noqa: F821
    refuse(tabled & ~table["sex"].isin(mort_table().index.get_level_values(0)),
           f"sex must be one {mort_table_file} rates where mort_basis is "  # noqa: F821
           f"table")
    for column, least in (("age_at_entry", 0), ("retirement_age", 0),
                          ("capital_instalments", 1)):
        v = number(column)
        refuse(~((v % 1 == 0) & (v >= least) & (v < 2.0 ** 53)),
               f"{column} must be a whole number below 2**53, {least} or more")
    refuse((table["compartment"] == "c3") & (form != "annuity"),
           "exit_form must be annuity on a c3 plan, whose rights may be delivered only as "
           "a life annuity")
    share = number("annuity_share")
    refuse((form == "mixed") & ~((share > 0) & (share < 1)),
           "annuity_share must be a number above 0 and below 1 where exit_form is mixed")
    whole = (form == "annuity").astype("float64")
    refuse((form != "mixed") & table["annuity_share"].notna()
           & ~((share - whole).abs() <= 1e-12),
           "annuity_share must be 1 where exit_form is annuity and 0 where it is a "
           "capital, or blank")
    refuse((number("capital_instalments") > 1) & (form != "capital_staged"),
           "capital_instalments must be 1 but where exit_form is capital_staged")
    rated = set(annuity_factor_table().index)
    refuse(form.isin(("annuity", "mixed")) & ~pd.Series(             # noqa: F821
               [key in rated for key in zip(table["sex"], number("retirement_age"))],
               index=table.index, dtype="bool"),
           f"retirement_age must be an age {annuity_factor_file} rates for "  # noqa: F821
           f"the point's sex where a share of the plan is converted")
    for column in ("premium", "av_euro_pp_init", "av_uc_pp_init"):
        v = number(column)
        refuse(~((v >= 0) & (v < inf)), f"{column} must be a number, 0 or more")
    base = number("death_floor_pp_init")
    refuse(table["death_floor_pp_init"].notna() & ~((base > -inf) & (base < inf)),
           "death_floor_pp_init must be a finite number, or blank where no claim reads it")
    rate = number("mort_rate_flat")
    refuse(~tabled & ~((rate >= 0) & (rate <= 1)),
           "mort_rate_flat must be a number from 0 to 1 where mort_basis is flat")
    return table


def year_table(name, label, key, columns):
    """The values of a table keyed by a name and a year, checked.

    The file *name*'s one read, indexed by ``label`` and ``key`` and sorted:
    *allocation_grid.csv* by ``allocation_profile`` and ``years_to_horizon``, and
    *exit_table.csv* by ``compartment`` and ``duration``.  The projection reads a name at
    each year from 1, and every year past its last at the last.  The rules, each over the
    whole table, the first that fails raising ``ValueError`` and naming the missing column
    or the lines, the header line 1:

    1. ``label``, ``key`` and each of ``columns`` are present, and the table holds a line;
    2. each ``label`` is a name, neither blank nor a number;
    3. each ``key`` is a whole number, read by its value, so ``5.0`` is 5;
    4. the years of each name run from 1, one line a year, without a gap or a repeat, every
       fault named in one message;
    5. each value is a number from 0 to 1, a share of the balance or a probability.

    That the two shares of a profile's year come to 1 is
    ``Projection.check_glide_path_closes``'s to say, as it is in :mod:`~.PER_FR_S`.
    """
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in (label, key, *columns):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if len(table) == 0:
        raise ValueError(f"{name} holds no line")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    bad = lines(~table[label].map(lambda v: isinstance(v, str)).astype("bool"))
    if bad:
        raise ValueError(f"{name}: {label} must be a name; it is not on line {bad}")
    years = pd.to_numeric(table[key], errors="coerce").astype("float64")  # noqa: F821
    bad = lines(~((years % 1 == 0) & (years.abs() < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: {key} must be a whole number below 2**53; it is not on "
                         f"line {bad}")
    years = years.astype("int64")
    faults = []
    for who in table[label].unique().tolist():
        mine = years[table[label] == who]
        for y in sorted(set(mine[(mine < 1) | mine.duplicated()].tolist())):
            faults.append(f"{who}, {key} {y}, {'below 1, is' if y < 1 else 'repeats'} on "
                          f"lines {(mine.index[mine == y] + 2).tolist()}")
        held = [0, *sorted({y for y in mine.tolist() if y >= 1})]
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {who}, {key} {low + 1}"
                              + (f" to {high - 1}" if high > low + 2 else ""))
    if faults:
        raise ValueError(f"{name}: the years of each {label} must run from 1, one line a "
                         f"year, without a gap or a repeat; " + "; ".join(faults))
    for column in columns:
        values = pd.to_numeric(table[column], errors="coerce")       # noqa: F821
        bad = lines(~((values >= 0) & (values <= 1)))
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
    return table.assign(**{key: years}).set_index([label, key]).sort_index()


def age_table(name, column, most):
    """The values of a table keyed by sex and age, checked.

    The file *name*'s one read, indexed by ``sex`` and ``age`` and sorted: *mort_table.csv*
    and *annuity_factor.csv*, each looked up at an exact age.  The rules, each over the
    whole table, the first that fails raising ``ValueError`` and naming the missing column
    or the lines, the header line 1:

    1. ``sex``, ``age`` and ``column`` are present, and the table holds a line;
    2. each ``sex`` is M or F;
    3. each ``age`` is a whole number, 0 or more, read by its value, so ``55.0`` is 55;
    4. no ``sex`` and ``age`` have two lines;
    5. each value is a number from 0 to ``most``, a probability, or, where ``most`` is
       infinite, a finite number above 0, the instalments of an annuity.
    """
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for key in ("sex", "age", column):
        if key not in table.columns:
            raise ValueError(f"{name} has no {key} column")
    if len(table) == 0:
        raise ValueError(f"{name} holds no line")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    bad = lines(~table["sex"].isin(("M", "F")))
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(table["age"], errors="coerce")              # noqa: F821
    bad = lines(~((ages % 1 == 0) & (ages >= 0) & (ages < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53, 0 or more; it "
                         f"is not on line {bad}")
    table = table.assign(age=ages.astype("int64"))
    faults = [f"{sex}, {age} is on lines {(g.index + 2).tolist()}"
              for (sex, age), g in table.groupby(["sex", "age"]) if len(g) > 1]
    if faults:
        raise ValueError(f"{name}: each sex and age must have one line; "
                         + "; ".join(faults))
    values = pd.to_numeric(table[column], errors="coerce")           # noqa: F821
    if most < float("inf"):
        bad = lines(~((values >= 0) & (values <= most)))
        said = f"a number from 0 to {most}"
    else:
        bad = lines(~((values > 0) & (values < most)))
        said = "a finite number above 0"
    if bad:
        raise ValueError(f"{name}: {column} must be {said}; it is not on line {bad}")
    return table.set_index(["sex", "age"]).sort_index()


def allocation_grid():
    """The *gestion pilotée par horizon* glide path, from *allocation_grid.csv*.

    Indexed by (``allocation_profile``, ``years_to_horizon``), with an ``euro_share``
    and a ``uc_share`` column.  The four qualified profiles of the de-risking arrêté are
    shipped at their regulatory minimum — the *équilibré* ladder is 0 / 20 / 50 / 70% in
    the low-risk bucket as the horizon closes — because in this market the regulatory
    grid is not a floor insurers beat; it is the product.  ``dynamique`` and ``offensif``
    are shipped **identical**, which is what the arrêté says rather than an oversight.

    The band edges are a **[std]** convention: the tighter minimum applies at a boundary,
    so ``k = 10`` reads 20% and not 0%.  Sorted on read, because
    ``Projection.alloc_euro`` indexes into it.  :mod:`~.PER_FR_S`'s reader's value, once
    :func:`year_table` has checked the table.
    """
    return year_table(allocation_grid_file, "allocation_profile",    # noqa: F821
                      "years_to_horizon", ("euro_share", "uc_share"))


def mort_table():
    """The base annual mortality rates by sex and age, from *mort_table.csv*.

    A **[std]** proxy shaped on French population mortality, which through INSEE is the
    only freely redistributable French mortality data.  The homologated tables that
    actually govern the death benefit during accumulation — TH 00-02 and TF 00-02, and
    the *décalage d'âge* age shifts annexed with them — are cited and **not shipped**.

    The *level* is anchored, not measured: the whole table is scaled by one constant so
    that ``Projection.mort_be_factor`` times ``q(M, 52)`` reproduces the technical notes'
    flat 0.00500 placeholder exactly, which is what makes the worked example close on
    either mortality basis.  That places the table above French population mortality,
    because the placeholder is above it.  Sorted on read, because
    ``Projection.mort_rate`` indexes into it.

    :mod:`~.PER_FR_S`'s reader's value, once :func:`age_table` has checked the table and
    this that the ages of each sex run from its first to its last without a gap, since a
    plan reads each of them in turn.
    """
    name = mort_table_file                                           # noqa: F821
    table = age_table(name, "mort_rate", 1)
    faults = []
    for sex in table.index.get_level_values(0).unique().tolist():
        held = table.loc[sex].index.tolist()
        for low, high in zip(held, held[1:]):
            if high > low + 1:
                faults.append(f"no line holds {sex}, "
                              + (f"ages {low + 1} to {high - 1}" if high > low + 2
                                 else f"age {low + 1}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from its first to its "
                         f"last without a gap; " + "; ".join(faults))
    return table


def exit_table():
    """The two accumulation-phase exit decrements, from *exit_table.csv*.

    Indexed by (``compartment``, ``duration``), with an ``early_release_rate`` and a
    ``transfer_out_rate`` column.  The ``duration`` key is the plan's own *ancienneté*
    year and is **1-based**: its first row is the plan's first year, so
    ``Projection.early_release_rate`` keys it with ``plan_year(t)`` — the 1-based label —
    and not with the 0-based ``duration(t)``.

    **Neither is a lapse rate** and the file deliberately does not use the word: the plan
    carries no surrender right, and these are a *déblocage anticipé* on one of the seven
    statutory cases and a transfer of acquired rights to another PER.

    Both are **[std]**.  The one citable anchor is an aggregate — early releases and
    transfers together were €1 651 m against €63.0 bn of accumulation-phase provisions in
    2024, i.e. 2.62% — which the shipped split of 1.60% / 1.00% reproduces to 2.60%.  Two
    caveats travel with it: it is an *amount* ratio adopted as a *policy* decrement rate,
    and it is contaminated by a book growing 18.7% a year, so it is not a steady-state
    rate.

    The compartment key earns its place.  Compartment 3 is excluded from the
    main-residence limb of L. 224-4, which is the only discretionary case of the seven,
    so it carries a lower early-release rate; the transfer rate does not vary by
    compartment, because a transfer moves the rights without changing them.  Sorted on
    read, because ``Projection.early_release_rate`` indexes into it.  :mod:`~.PER_FR_S`'s
    reader's value, once :func:`year_table` has checked the table.
    """
    return year_table(exit_table_file, "compartment", "duration",    # noqa: F821
                      ("early_release_rate", "transfer_out_rate"))


def annuity_factor_table():
    """The annuity conversion factors by sex and age, from *annuity_factor.csv*.

    A **[std]** placeholder ladder anchored at 22.0000 for a male aged 64 — annual in
    arrears, no reversion — which is the figure the technical notes' worked example uses.
    No sampled insurer publishes an annuity rate card: the contracts say only "la table
    de mortalité en vigueur" and "le taux d'intérêt technique en vigueur", and the
    homologated generational TGH05 / TGF05 are cited and not shipped.

    At the 0% technical rate a PER tariff is capped at, the factor is an **undiscounted
    expected-instalment count** rather than a discounted annuity factor — so this file
    holds a number of payments, and applying any discount to it would be a second,
    unauthorised technical rate.  Sorted on read, because
    ``Projection.annuity_factor`` indexes into it.

    :mod:`~.PER_FR_S`'s reader's value, once :func:`age_table` has checked the table.  Its
    ages may leave a gap: a plan reads one of them, its declared age, which
    :func:`model_point_table` holds to the table.
    """
    return age_table(annuity_factor_file, "annuity_factor",          # noqa: F821
                     float("inf"))


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

allocation_grid_file = "allocation_grid.csv"

mort_table_file = "mort_table.csv"

exit_table_file = "exit_table.csv"

annuity_factor_file = "annuity_factor.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
