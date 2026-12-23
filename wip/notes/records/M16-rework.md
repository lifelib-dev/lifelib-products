# M16's rework (Immediate's C step, the review's findings 1 to 8)

**Review and rework.**
- *The review* (`reviews/M16.md`). A second agent reviewed the C step's commit as it landed,
  `9966162`, and the record as `f095430` gives it (§6.10, *Record — M16*), against §4's rules
  it was built under (*Decided at M2*; *Decided at the review of M15*, as extended at the
  review of M9 and refined at `d1ee7aa`), the precedent's *Record — M2* with its review, the
  brief, the prompt, JPLIB-SEC-PLAN.md §4 whole, USLIB-SEC-PLAN.md's R14 and *Record — M23*,
  and CLAUDE.md's two rules, and injected 39 faults into copies of its own.
  - It re-derived *no number moved* on 775 rows, 11,044,744 values, the E model and this one
    swept as C4 sweeps on the committed points, the full splice grid, the contract's
    extremes, the rate-0 basis, rows counting no contract, the tables that move every
    vector, the infinite life factor, 110 rows of its own on tables of its own, 102 of them
    again at an `omega_age` of 108, and the committed points at five declared rates from
    −0.9999785 to 1e7: all identical but `annuity_pp_init()` on the 579 rows where it is
    blank, NaN at E and 0.0 here beside its flag (R8); and E's engine cells' 207,283 cached
    values are this model's engine cells' at E's arguments. Every size of `spec_sec.py`,
    the recursion need (1,620), the codes, the floors (the fund's parting 5.38e-14) and the
    powers are the record's. No number the model projects is wrong; three of the record's
    claims are (findings 2, 5 and 7).
  - Its eight findings: six gaps in what the tests hold (1, 2, 3, 4, 6 and 8, the second
    with the record, the eighth carried from the E step) and two in the record and prose (5
    and 7). 30 of its 39 faults were caught, five of them by the compiled refusal test
    alone, built (X1, X2, S1b, I1 and I2); nine, D1, D2, D3, R2, U4, G1, W1, O1 and F1,
    passed the tests meant for them, the default module, the conventions' Immediate cases
    and, together in one tree, the full grid. All eight were accepted; finding 5 was decided
    as its first option, no size moving.
- *How each was closed*, in three commits on `93de93f`, the branch's tip, in the form of
  §6.1's *Review and rework* after *Record — M2*: the model and the sample, the tests, the
  prose. The C step having landed by fast-forward, the clean worktree was brought to
  `d2714a3` (`git merge --ff-only`), and the rework made there; since the C step that tip
  held Term's C rework, the C steps of Medical, VA, WholeLife and Cancer and the E steps
  and reworks of Cancer, LTC, Pension and Child. It was then rebased onto `93de93f`, LTC's
  C step (`194a354`), the harness tests' fix (`6fdf7e9`) and the plan's M14 record,
  without a conflict: the rework changes no shared file, and none of the incoming changes
  touches a file of Immediate's or its entries in the shared ones (LTC's spec and twin
  arguments in `kr_sec_support.py`, LTC's entry in `kr_registry.py`, comments, the
  workflow's `cython_kr` matrix and `index.md`'s sentence on LTC). The checks the incoming
  change could reach ran again on the rebased tree (*Gate*). Every child of the rework's
  scripts ran isolated (`python -I`), one at a time, and none is named after a
  standard-library module (the review's incident).

  | Finding | Commit |
  |---|---|
  | 5, the spec's comment and the sample's 30-year need; and the retention's threshold | `1b3d309` |
  | 1, 2, 3, 4, 6 and 8, the tests, and 5 and 7 in the module's comments | `a1c71a6` |
  | 5 and 7, the page, and the page's list of the tests | `f4e0ec2` |
  | 2, 5 and 7, the record | this record |

  - *Finding 1* (`a1c71a6`). The moved tables' test reads a crediting table written out of
    every order a reading of it could lean on (`BANDS_APART`, as `_bands_apart` writes it,
    the review's `my_crediting` its model): the bases' lines out of their sorted order and
    interleaved, `decl_2017`, `min_guar`, `decl_2017`, `min_guar`, `decl_2017`, then a
    third basis, `a_basis`, sorted first and written last, so that numbering the bases by
    their first appearance gives every basis another number (`decl_2017`, `min_guar` and
    `a_basis` 0, 1 and 2, where sorted order numbers them 1, 2 and 0); each basis's bands
    out of `dur_from`'s order (`decl_2017`'s written [12, 999), [0, 3), [3, 12));
    `a_basis`'s floor, 3.4%, above its declared 3.1% in its first two years; and `decl_2017`'s lines declaring 0.0275, 0.0275000000002 and
    0.0275000000004, which `Data`'s and S's test of the rate's uniformity, to 12 decimal
    places, accepts, so that a rate read from any line but the basis's first, its last or
    its band from 0 among them, parts from S's in its last bits. The bases differ in every
    band, its ends and its floor, as Term's finding 5 asked. Four variants, in the test's
    copy of S's table alone (`APART_VARIANTS`, 21 to 24), put the life shape from female 80
    and the inheritance and certain shapes on `a_basis`, and the life shape on the
    floor-only basis, so that every shape is read on every basis. The test, now a `core` and
    a `full` case, holds `basis_code` to each point's basis by its place among the sorted
    bases, `decl_rate` to each basis's first line by `float.hex`, and the band vectors to
    the file's lines in the file's order; on every one of the 24 twins, the declared rate,
    the crediting rate and the monthly crediting rate in every policy year of its frame,
    against S's at the year's first month, and on a life twin every term of its annuity
    factor and the factor, against S's terms added as `sum` adds them from Python 3.12,
    written out in the module (`_compensated`), each by `float.hex` (`_bits_apart`), which
    reaches no guard and so holds on any Python; and in every cell T1 compares, one twin of
    each shape on each basis S's table and its variants ship (`APART_TWINS`: S points 5, 6,
    8 and 9 and variant 11), by default, and the other 19, the anchor and the four new
    variants among them, on the full grid, each S point released once compared. The
    compiled C4 case on the moved tables reads the 24 twins. D1, D2, D3 and R2 each fail
    it (*The rework's faults*), and D1, D2 and D3 fail its twins too, with the vectors'
    assertions taken out (`m16rw/fault/twins_alone.py`): D1 parts on all 24 twins by
    `float.hex` and on the five compared at 1e-9, D2 on the seven twins on `min_guar` and
    `a_basis` by `float.hex` and on the five compared, and D3 on the 17 twins on
    `decl_2017` by `float.hex` alone, the comparison at 1e-9 seeing none of its 1.5e-11,
    which is why the bits are held.
  - *Finding 2* (`a1c71a6`). `test_an_infinite_present_value_at_inception_is_s_infinity`,
    beside the infinite factor's test, on the review's row (`STEPPING_ROW`: S point 4 with
    a 66-year guarantee on the floor-only basis, which `_stepping` rewrites to credit 0%,
    its floor, in policy years 1 to 5 and −0.999995 after, its declared rate −0.999995 on
    both lines, `STEPPING_RATE`): the life factor is S's 792.0 by `repr`; the identity's
    792 terms are S's by `repr`, finite to policy month 747 and an infinity from 748, the
    discount itself an infinity from 758, a product that raises nothing; S's
    `check_annuity_basis_resid()` is `inf`, and so is this model's, by `repr`; the terms
    added with the carried error put back (`_unguarded`) give NaN; the check is False in
    both, and `result_cf()` S's by `repr` of every column. A compiled C4 case reads the
    row (`test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_present_value`).
    The twins of both infinite rows are built by one helper, `_twin_of`. U4 fails the test:
    `'nan'` where S's is `'inf'`. The record's sentence is corrected (*The record
    corrected*, below).
  - *Finding 3* (`a1c71a6`). The floors' test reads the comment on `RESIDUAL_TOLERANCES`
    (`_comment_above`), as the sample's test reads its comment's need: the fund's largest
    parting, "the fund's, 5.38e-14 of the premium", and the figure, "ten times that parting
    rounded up to one significant figure, 6e-13 of the premium"; it asserts the parting
    5.38e-14, a tenth of the tolerance less than ten times above it, `PARTED_FLOORS` exactly
    ten times it rounded up to one significant figure, 6e-13, computed from the parting,
    and the figure the same and below the tolerance, 1e-12. The comment says "rounded up to
    one significant figure" where it said "ten times that parting", and "ninety thousand
    times" for the count's floors over their parting, 1e-11 over 1.11e-16, where it said a
    hundred thousand. W1 (9e-13) and the rework's W1b (5e-13) fail it.
  - *Finding 4* (`a1c71a6`). `INFINITE_BASES` gains the fund residual's certain branch, on
    the certain twin (S point 9), and its inheritance branch, on the inheritance twin (S
    point 6), each `check_av_roll_fwd_resid(2)` with the monthly crediting rate NaN in both
    models, against S's `nan` by `repr`; each of the six cases now asserts `nan`, this
    model's and S's where S's formula meets the power, which each was, so that each of the
    seven powers in M22's form has a case. An infinite rate on the certain shape divides by
    zero first in both models, so NaN is the base there. G1 (`a_now`), and the rework's G1b
    (`a_left`) and G1c (the inheritance accumulation), each without the finite-base half,
    fail it: `TypeError: exceptions must derive from BaseException` where S's is `nan`.
  - *Finding 5* (`1b3d309`, `a1c71a6`, `f4e0ec2`). No size moves. `spec_sec.py`'s comment
    says the two 2-D caches of `t` take `t`'s outer size, 914, one row past their own
    largest argument, `t = proj_len()`, 912 at most, so that every cache of `t` is one size,
    derived once, and their last row, 913, is read by the compiled refusal test alone,
    which asks `pols_if_at(913, 2)` there; the module's `CODES_IN_CACHE` comment and the
    spec test's docstring say so, and the page's table gives the 2-D caches' largest
    argument as 912 and says the same. Re-measured on this tree: the sample's calls on the
    committed points reach `t` 912 (`obligation_if`), `k` 792, `y` 66 and `x` 110,
    `pols_if_at` 911 and `claims` 912 (`m16rw/recursion/sample_reach_rw.py`); the 2-D
    caches, on the contract's extremes after the full sweep and the also, 912 each
    (`reach2d_rw.py`). The 30-year shapes' need, each call cold in an isolated child, the
    export imported and its table read, nothing asked before the call
    (`m16rw/recursion/need30.py` on `make_case30.py`'s export, after `profile30.py`'s depths
    over 948 cold calls): `claims_lapse` in the last month 760 on the inheritance shape as
    designed and as ordered and on the certain shape, from 45, now and 120 months on;
    `claims(359, LAPSE)` 758, `liability_cf(359)` 757, `cv_pp(360)` and
    `check_av_terminal()` 756, `net_cf(359)` 755 and the dispute's shortfall 754: the
    review's figures. `sample_sec.py`'s comment says 760 where it said 755, the limit, set by
    the life shape's 1,620, unmoved.
  - *Finding 6* (`a1c71a6`). The NaN test's cash flow case replaces `net_cf`, which the
    residual subtracts, by its own formula but NaN at one month
    (`_nan_net_cf_at_the_first_month`, `_nan_net_cf_in_the_frame_s_last_month`,
    `REPLACED_FOR`), the residual's own formula, its guard among it, left as it is: on the
    default run's core rows (`CORE_POINTS`, the life in payment, the inheritance shape, the
    certain shape new and bought 13 months on), the residual is NaN at that month and no
    other of the range, every other month of `net_cf` the shipped value bit for bit, and the
    check False. Each core row projects in full, so the case reads four rows where the
    replaced residual read 29 (about 1 s). O1 fails it: on the anchor in payment at 119,
    the residual 0.0 in the frame's last month, 492, where NaN is due.
  - *Finding 7* (`a1c71a6`, `f4e0ec2`). On a point in payment the fund's check asks the
    residual at `t = 1` before any annuity is struck, and the residual raises its own
    power: `check_av_roll_fwd()` raises `OverflowError` from `check_av_roll_fwd_resid(1)`
    itself, at the certain branch's `a_left`, on the 30-year certain shape in payment at
    month 10 at −0.99999999999 a year, and at the inheritance branch's accumulation on the
    10-year inheritance shape in payment at month 10 at 1e35 a year
    (`m16rw/probe/residual_first_rw.py`). The module's `OVERFLOWS` comment and the page's
    *The compiled model* say so, and that without M22's form there the residual would go on
    to read `av_pp(1)`, and through it `annuity_pp(0)` or `retention_pp(0)`, of the same
    base, and raise the same `OverflowError` one call later, compiled as in modelx, so no
    `OVERFLOWS` case is missing. Where each power starts to overflow, on the longest frames,
    computed by bisection on the model's own conversions: the life annuity's discount
    `v^792` about 2.135e-5 above −1 a year, the certain annuity's `(1 + j)^(−360)` about
    5.31e-11 above −1, the accumulation `(1 + j)^360` about 1.884e10 a year and the fund's
    closed form `(1 + j0)^792` about 4.683e4 a year; the page's *What it refuses* gives
    those, and names −0.9999999, −0.99999999999, 1e31 and 1e7 as the tests' rates, past
    them; and `retention_pp`'s docstring says about 1.9e10 a year, where it said about
    1e10.
  - *Finding 8* (`a1c71a6`). The parameterless test reads S afresh, asks its
    `annuity_factor()` on each of its ten points, a raise on the five off the life shape,
    S's own message, `ADMITTED_RAISES`' text, and a float on the five life points, and
    requires each committed row's outcome to be its S point's (by `source_policy_id`): a
    raise of S's message off the life shape and a float on every life point, every shape
    seen. F1 fails it: a float on every committed point off the life shape where S raises.
    The full sweep's rule test still admits the raise; the parameterless test is what
    requires it.
  - *The CSV parser* (the coordinator's note from CI's pandas 3.1.2, whose default parser
    reads floats exactly where 3.0.5's read some an ulp off): no test of the rework asserts
    that the parser misreads a value. The moved tables' test holds each parsed declared
    rate and floor equal to the value the edit writes, which a parser reading exactly gives
    and 3.0.5 gave here; S and this model read every twin's table through the same parser;
    the stepping row's crossings sit far from the largest float (the term at policy month
    747 0.57 of it and the next 1.58 times it, the discount at 757 0.44 of it and the next
    1.23 times it), which an ulp of the rate, 1.3e-9 of the discount over the frame, cannot
    move; and the fund's floor, sized from a measured parting, is an upper bound, read from
    its comment and not measured.
  - *No number moved.* No formula changed: `1b3d309` changes `retention_pp`'s docstring
    and the spec's and the sample's comments, and no size or limit.
    `gen_sec_points.py --check Immediate_KR_SEC`: "the generated files are current";
    `gen_sec_fingerprint.py --check Immediate_KR_SEC`: "reproduces its fingerprint".
- *The record corrected* (§6.10, *Record — M16*, for the coordinator's edit):
  - *Term's review, read against this step*, 3 (finding 2): for "The identity's sum, the
    annuity's present value, is finite on every accepted row: its terms are at most the
    premium's order where the factor is finite, and 0 where it is infinite." read: "The
    identity's sum, the annuity's present value, is not finite on every accepted row: its
    terms discount from inception along the crediting path, which a basis stepping from a
    floor of 0% to a rate near −1 takes far from the factor's year-1 rate, so that on S
    point 4 with a 66-year guarantee on such a basis the factor is 792.0 and the terms pass
    the largest float from policy month 748; S's sum is an infinity and its carried error
    NaN, left out. A test and a compiled C4 case hold it (*Review and rework*, finding 2)."
  - *Faults*, *A cache one too small* (finding 5): for "The sample reaches every cache's
    last index on the committed points, ... There is no size the sample does not reach, so
    the brief's 'a size one short where the sample does not reach it' has no instance
    here." read: "The sample's calls on the committed points reach `t` 912, through
    `check_pols_roll_fwd_resid(911)`'s `obligation_if(912)`, `k` 792, `y` 66 and `x` 110,
    every cache's last index but `t`'s, 913. So mx2cy enlarges a cache of `k`, `y` or `x`
    one short to the sample's reach, and C4 at the extremes passes it, C3 reporting the
    cache that is not the spec's (`spec_faults`); and `t` one short is the brief's 'a size
    one short where the sample does not reach it': mx2cy would keep 913, and the compiled
    `check_pols_roll_fwd_resid(912)` would raise `IndexError` reading `obligation_if(913)`,
    which C4 at the extremes and the conventions' C4 on the committed 912-month row read;
    the spec's derivation test catches it before any build. The two 2-D caches of `t` take
    `t`'s outer size, one row past their own largest argument, 912, read at 913 by the
    compiled refusal test alone (*Review and rework*, finding 5)."
  - The 30-year inheritance and certain shapes' heads (finding 5): wherever the record or
    the sample's comment gives their need as 755, read 760, `claims_lapse` in the last
    month, now or 120 months on, asked cold with nothing before it; the build's children
    had asked `proj_len()` first, which moved nothing, the limit being the life shape's.
  - *Gate*, names (finding 5): "the 4,676 lines the commit adds" are 4,697.
  - *Departures*, *Two more powers* (finding 7): for "and the certain and inheritance
    branches of the fund's residual, which no accepted input reaches first, the chain's own
    power raising before them" read: "and the certain and inheritance branches of the
    fund's residual, which a point in payment reaches first: its check asks the residual at
    `t = 1` before any annuity is struck, and the residual raises the power itself;
    without M22's form there it would read `av_pp(1)`, and so `annuity_pp(0)` or
    `retention_pp(0)`, of the same base, and raise the same `OverflowError` one call later,
    compiled as in modelx, so no `OVERFLOWS` case is missing". And the rates the
    paragraph gives, −0.9999999, −0.99999999999, 1e31 and 1e7 a year, are the tests'; each
    power starts to overflow, on the longest frames, at about 2.1e-5 above −1, 5.3e-11
    above −1, 1.9e10 and 4.7e4 a year.
  - *What exists now* and *Gate* (the rework's counts): the module collects 514, 13 of them
    marked `cython`, and the `immediate_annuity` shard runs 16; the representation section
    has 17 tests and 29 cases, where it had 16 and 25.
- *The rework's faults*, 13, each injected into a copy of the rework's tree as its three
  commits first held it (`git archive`, `m16rw/fault/base`: the final tree but the moved
  tables' release of each S point once compared, which no fault touches; hard links but
  for the file a fault edits), never into the worktree, one at a time, each run capped at
  6 GB of address space (`m16rw/fault/rework_faults.py`, `results.json`, `run1.log`). All
  13 were caught by the test meant for each:
  - *The review's nine, as it wrote them* (its `faults/inject.py`):
    - D1, `Data.decl_rate`'s bases numbered by their first appearance: the moved tables'
      test, `decl_rate` `0x1.c28f5c28f5c29p-6` (0.0275) at `a_basis`'s number where the
      file's is `0x1.fbe76c8b43958p-6` (0.031), 37.5 s;
    - D2, `Data.band_basis` the same: the band vectors naming `a_basis` on the file's first
      line, `decl_2017`'s, 11.8 s;
    - D3, a basis's declared rate read from its last line: `decl_rate` of `decl_2017`
      `0x1.c28f5c2911e85p-6`, 0.0275000000004, where its first line's is 0.0275, 11.6 s;
    - R2, the bands' contiguity checked in the file's order: the moved tables refused,
      "basis a_basis has no band from 0 to 8; ...", 12.5 s;
    - U4, the identity's carried error added back whatever it is: the stepping row's
      residual `'nan'` where S's is `'inf'`, 3.1 s;
    - G1, the residual's certain `a_now` without the finite-base half: `TypeError:
      exceptions must derive from BaseException` where S's is `nan`, 3.5 s;
    - W1, `PARTED_FLOORS` 9e-13: the floors' test, 9e-13 where ten times the comment's
      parting rounded up is 6e-13, 27.6 s;
    - O1, `check_net_cf_resid` 0.0 from the frame's last month: the NaN test's cash flow
      case, the residual 0.0 at 492 on the anchor in payment at 119, 24.8 s;
    - F1, `annuity_factor` computed on every shape: the parameterless test, a float off
      the life shape where S raises, 24.6 s.
  - *The rework's own*: G1b, the residual's certain `a_left` without the finite-base half,
    and G1c, its inheritance accumulation without it: the infinite-bases test's new cases,
    `TypeError` where S's is `nan`, 3.4 s and 3.7 s; D3b, a basis's declared rate read from
    its band from 0: `decl_rate` of `decl_2017` 0.0275000000002 where its first line's is
    0.0275, 10.5 s; W1b, `PARTED_FLOORS` 5e-13, under ten times the parting: the floors'
    test, 27.7 s.

**Measured.** On the shared 4-CPU machine (2.10 GHz), Python 3.13.18, gcc 13.3.0, modelx
0.33.0, modelx-cython 0.1.0, other agents' heavy runs beside every run; each figure
`scratchpad/bin/timed.py`'s:
- *The default module*, `-m "not cython"`, 296 passed, 205 skipped and 13 deselected (the
  C step's 293, 204 and 12, and the rework's three tests and cases by default, the moved
  tables' full case skipped and the compiled case deselected): 282.1 s at a load of 3.2 to
  5.1, before the moved tables' test was cut to the five twins of the shipped bases in
  every cell (21.8 s of it, its nine compared twins); and on the final tree 201.0 s at 4.1
  to 4.2, the moved tables 11.8 s, the review's 9.7 s for the C step's. Each peaked at
  1,775 to 1,776 MiB. The rework adds about 5 s by default: the stepping row 1.4 s, the
  two new bases about 1 s, the factor's outcome on S's ten points under 1 s, the cash flow
  case's four core rows projected in full about 1 s, and the moved tables' bits on 24
  twins about 1.4 s. On the rebased tree, at a load of 5.1 to 6.2, it took 292.9 s: the
  module stands at KR6's edge at such a load, as the C step's record found it nearly
  did.
- *The full grid* first ran with each S point of the moved tables' full case left swept,
  566.6 s, 501 passed, its peak 2,203 MiB; the case alone peaked at 1,056 MiB. Each S
  point is now released once compared, the case alone 530 MiB (*Gate*).
- *The export's need on the 30-year shapes*: 948 cold calls profiled in 22.9 s; twelve
  bisected in 58.1 s.

**Gate**, each heavy command in its own `heavy.sh` call, other agents' runs beside every
one; on the rebased tree, `f4e0ec2`, the runs the incoming change could reach and those
not made before the rebase, and the rest on the same three commits on `d2714a3` (`dfe1994`,
the moved tables' release of each S point folded into the tests' commit), whose files of
Immediate's are `f4e0ec2`'s:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=immediate_annuity python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`, on `dfe1994`'s tree: 16 passed, the C step's 15 and
  the stepping row's C4, 381.2 s, its peak 1,637 MiB, at a load of 3.5 to 3.9 (C3's call
  with the build 103.7 s, the splice grid's C4 42.4 s, the refusals 41.2 s, the extremes
  37.9 s, the moved tables' C4, now 24 twins, 31.0 s, the stepping row's 3.4 s); the
  stack's warning: ran on 160 KiB to 2,048, not on 64 to 128, and on the main thread.
- The same with `KRLIB_SEC_FULL=1`, on `f4e0ec2`'s tree: 16 passed, 828.9 s, its peak
  1,839 MiB, at a load of 6.2 to 7.0 (the splice grid's C4, 234 rows, 259.2 s; C3's call
  with the build 192.5 s); the same stack bracket. Its sixteen tests are the default run's,
  the splice grid's C4 on every row where the default reads the core, so every compiled
  test passed on the rebased tree as well.
- The module by default, `-m "not cython"`: 296 passed, 205 skipped and 13 deselected, on
  `f4e0ec2`'s tree 292.9 s, its peak 1,776 MiB, at a load of 5.1 to 6.2, and on
  `dfe1994`'s 201.0 s at 4.1 to 4.2 (*Measured*). On the full grid, `KRLIB_SEC_FULL=1
  KRLIB_REQUIRE_DOCUTILS=1`, on `dfe1994`'s tree: 501 passed and 13 deselected, 554.2 s,
  its peak 1,777 MiB, at a load of 5.7 to 4.3, run without a slot, under 2 GB.
- The conventions' Immediate cases, `-k "Immediate or immediate_s_floors"`, on `f4e0ec2`'s
  tree, in one slot: 66 passed, 3 skipped (the three `pols_if` conventions set aside), 92.4
  s, its peak 1,274 MiB.
- `test_compiled_conventions_kr.py` without a compiler, on `d2714a3` with the rework's
  tests: 79 passed, 18 deselected, 190.0 s.
- Python 3.11 (`m2/venv311`): no test a 3.11 node id names changed, nor any helper they
  call (`_compensated`, `_plain`, `_variant_twins`, `_annuity_terms`, `_basis_terms`,
  `_basis_resid` and the guard among them, compared by their syntax trees), so the guarded
  tests and Immediate's conventions were not run there again; the rework's changed modelx
  tests were, on `dfe1994`'s tree: 16 passed and 1 skipped (the moved tables' full case),
  41.1 s, its peak 1,205 MiB, the moved tables' bits among them, which hold on any Python.
- On `f4e0ec2`'s tree: `gen_sec_points.py --check Immediate_KR_SEC`, "the generated files
  are current"; `gen_sec_fingerprint.py --check Immediate_KR_SEC`, "reproduces its
  fingerprint"; `check_sec_harness.py`, exit 0, krlib's copy 149 statements compared, 77
  and 91 set aside; `gen_scaffolding.py lifelib/libraries/krlib --dry-run`, 0 files;
  `md_lint.py lifelib/libraries/krlib`, 0.
- `doccheck.py`: on `dfe1994`'s tree 625 pages, 0 warnings or errors, 395.6 s, its peak
  1,792 MiB; on `f4e0ec2`'s, 625 pages, 0, 651.2 s, its peak 1,805 MiB, at a load of 6.3
  to 7.3, each run without a slot, under 2 GB.
- krlib's whole suite was not run: the rework changes no shared file.
- No CSV changed, so no names search on the inputs was due; the 157 terms of the C step's
  list and the names tool's from immediate annuity's `sources.md`, NFKC-normalised and
  case-insensitive, in the 536 lines the rework adds: none. The tests write their tables,
  the new basis key `a_basis` among them, into temporary directories alone.

**Carried.** Nothing new for later products beyond what the findings state, which §4's rules
already hold: a table `Data` accepts out of order read out of order wherever a reading
depends on its lines' order, a basis's or a key's numbering among them, and a value
`Data`'s tolerance lets differ by line read from a table where its lines differ; a total
held at an infinite total on every sum a C step writes out, the identity's as well as the
factor's; every power in M22's form held from a base that is not finite; a residual's own
range guard read at either end of its check's range by replacing a cell the residual reads,
not the residual; a floor set from a measured parting read from the comment that records
the parting; and a cell C4's full sweep asks off its point's path required to do there what
S does, not admitted.
