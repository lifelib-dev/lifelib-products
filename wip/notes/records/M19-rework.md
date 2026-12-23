# Record — M19's rework: Pension savings's E step after its review (`Pension_KR_SEC`)

Built 2026-12-23, on the review `reviews/M19.md` and the coordinator's word: close its ten
findings in rework commits, in the *Review and rework* form of the plan's earlier blocks,
the build's fourth decision reversed as the review finds it (JPLIB-SEC-PLAN.md §4,
*Decided at the review of M18*, binds: the zero divisors the inputs decide are refused by
name, not projected with a ratio of 0). Worktree
`/home/user/lifelib-products/.claude/worktrees/agent-a0fa8c31d6787ff37`, branch
`worktree-agent-a0fa8c31d6787ff37`, never pushed; KRLIB-SEC-PLAN.md not edited. Paths below
are under `/tmp/claude-0/s/320316467262/scratchpad/` but the repository's.

The build's commits had landed as cherry-picks (`d240517`, `93c5c85`, `596c3c4`), so the
worktree, clean, was reset to the tip, `4b139b0` (`git reset --hard`), as the coordinator
asked. The rework's three commits were built there (`120c12e`, `420db57`, `ac9d5bf`) and
rebased, before the final gate, onto `0e3d8b2` (VA's C step and Child's E step, touching the
registry, the harness, both conventions modules, the workflow and `index.md`), without a
conflict, as below; then the first commit was amended for one docstring line, the
reference rule 23 makes to `pols_if_at` written as a literal, which the docs found
ambiguous (*The gate*); the second for the edges test's floor case, a 평가액 at its floor
the default parser reads back an ulp below it, which R10 found unheld (*The faults*); and
the third for Pension's times in the `sec_kr` job's comment. Pension's files, conftest and
`tools/` are byte for byte the same on `ac9d5bf` and the final tree but for that docstring
line, and the test module but for that case (`git diff --stat ac9d5bf 3dddff9` on them: one
line of `Data` and 27 of the edges test); the harness differs between them by VA's and
Child's entries alone, its shared functions untouched (every hunk in VA's state, Child's
helpers or `SEC_SPECS`), none of which Pension's module reads. So each Pension run on
`ac9d5bf` holds of the final tree but in what those two changes touch, and the module by
default, the edges test on both grids, the docstring tests, the checks and the two
conventions modules, which the tip changed, were run on the final tree itself (*The
gate*).

| Finding | Commit |
|---|---|
| 1, a 평가액 below its floor and an annuity above what its 평가액 strikes, refused; 2, the zero divisors refused by name, decision 4 reversed; with the tests that hold them | `f026a6b` |
| 3 to 8, the tests; and two of the rework's own: rule 23's last age and a credited rate of 0 read | `0581e90` |
| 9, prose | `3dddff9`, and the docstrings and the page in `f026a6b` for findings 1 and 2 |
| 10, the record | this record, below |

No committed number moves: `gen_sec_points.py --check Pension_KR_SEC` ("the generated files
are current") and `gen_sec_fingerprint.py --check Pension_KR_SEC` ("reproduces its
fingerprint") on the final tree (*The gate*). No CSV changes (`git diff --stat 4b139b0 --
'*.csv'`: none). The formulas that move: `Data.model_point_table`'s rules 14 and 19 and its
new rules 23 and 24, and `Projection.pols_if_at`'s payout ratio, which divides by the
survival to the switch where it read 0.

## How each was closed

- *Finding 1* (`f026a6b`). `Pension_KR_S` strikes the 평가액 as `max(0, F + D − L)`, `F =
  max(av, min_fund_ratio × cum_prem)`, and the 연금연액 as `F_net / adue × (1 − c)`. `Data`'s
  rule 19 now refuses, after the annuity on a nil 평가액 (its line kept as the review's E2
  edits it):
  - on a row valued after its 연금개시일 with `min_fund_on` 1, `loan_on` 0 and `par` 0, a
    `annuity_fund_net_pp_init` below `min_fund_ratio × cum_prem_pp_init × (1 − 1e-12)`,
    the floor in S's own product of the two floats as read, less 1e-12 of it for the default
    parser; committed row 28, S point 6 at 61, holds it exactly (`30029999.999999996`, read
    back from `30029999.999999995`, equal to `1.001 × 30000000.0`);
  - on every row in payment, an `annuity_amount_pp_init` above
    `net × (k × (1 − c)) × (1 + 1e-12)`, `k` 12 on the 확정기간연금형 and 24/13 on the
    종신연금형, `c` the model-wide `annuity_charge_rate`: the certain factor is at least a
    twelfth (its first instalment's term) and the life factor at least 13/24 (its first year
    less the `(f − 1)/(2f)` correction), each met only as the credited rate at the switch
    grows without bound. Under an annuity charge of 1 the bound is 0, every annuity S strikes
    0; `TABLE_EDGES`' "an annuity charge of 1" now writes every annuity in payment at 0
    (`_struck_at_nil`), as S strikes them there.
  - On a 배당 or a loan point no floor holds, and none is set: a 납입유예's charges take the
    dividends below 0 (S point 9 from issue, the every-state set below) and the loan nets
    against the fund. The docstring of rule 19 and the page's table say so.
  - Tests: `MALFORMED` gains the 평가액 one float below the floor's edge on row 28, and the
    annuity one float past the strike's edge on row 28 (certain) and on row 16, S point 1
    at 301 (life), each value one the default parser reads back past its edge
    (`_held_below`, `_held_above`, `_read_back`). The edges test reads the floor's edge on
    row 28, which holds it exactly, and, with `0581e90`, one written at its floor that the
    default parser reads back an ulp below it, on the anchor past its guarantee (R10 below);
    and the strike's edge on either form, the certain form's last instalment (row 23) and the
    anchor's last months (row 18), at the largest value held at or below it; it moves its nil 평가액 from the anchor past its guarantee, whose
    floor now refuses it, to the every-module point past its guarantee (row 37), whose loan
    nets against its fund. The by-value test moves its 평가액 on row 28 from 10,000,000 won
    to 40,000,000, above the floor.
- *Finding 2* (`f026a6b`), the build's fourth decision reversed. Each zero divisor the
  tables and the point decide is refused by name, naming every point it reaches:
  - rule 14: `lives_if_init` 0 on a contract in force at or before its 연금개시일, on a
    종신연금형 point (S divides every payout month's count by the survival to the
    연금개시일) and on any point counting contracts (S's count through the deferral is the
    survival times the surrenders' survival, so a survival of 0 holds none). A
    확정기간연금형 point counting none may carry a survival of 0 there, a state S reaches
    under a mortality rate of 1 in the deferral, which its instalments do not divide by:
    the review's fix named every point at or before the switch; the rule is narrowed to the
    states S does not reach, as §4's *Decided at the review of M13* holds `Data` to what S
    holds;
  - rule 23, new, after the joins: on a 종신연금형 point on the issue vintage or the
    commencement one valued at or before its 연금개시일, `mort_be_factor` (1.15) times the
    rate of the table its deferral reads at 1 or more at an age it reads, from the attained
    age at the valuation date to `annuity_age_eff() − 1` (ages at or past the table's
    terminal age left to `proj_len()`'s refusal, below its first age to the read-beyond
    refusal): at 1 or more `mort_rate_mth` spreads the year's deaths over its remaining
    months and the survival is 0 by the 연금개시일;
  - rule 24, new: on a point valued at or before its 연금개시일, the credited rate there,
    the greater of its path's 공시이율 at month `n − duration_mth` and its ladder's floor at
    policy year `n / 12`, read from the two companions as `credit_rate` reads them: on the
    확정기간연금형 a rate above 0 at which `f (1 − (1 − i/(1 + i)) ** (1/f))` is 0, and on the
    종신연금형 one at which `(1 + i) ** (omega − annuity_age_eff())` underflows to 0, on each
    table the factor reads (both on a `ratchet` point), each refused with a message of its
    own, the certain form's first.
  - Where the projection alone decides the survival to the switch, on a `ratchet` point
    whose table the 연금개시일 decides, or where it underflows, `pols_if_at`'s payout ratio
    now divides by `lives_if_base()` and raises S's own `ZeroDivisionError: float division
    by zero`, in every payout month as S's does; it read a ratio of 0 there. Its order is
    kept: the base first (*Departures* 7, the cold depth).
  - Tests: `MALFORMED` gains a survival of 0 in the deferral on the anchor (life) and on the
    5년납 certain form counting contracts (row 26); the edges test reads a survival of 0 on
    that row counting none, projecting zeros, and one float above 0 on the anchor at 125. A
    new test, `ZERO_DIVISORS` (9 cases, 4 by default), refuses by name, through `Data` and a
    projection: a male issue rate of 1 at 50, the first rate past the factor's edge there,
    0.8695652173913044, and a rate of 1 at 64, the last age the anchor's deferral reads;
    every path at 6.106226635438364e-16, the largest rate above 0 a table holds at which
    `d^(12)` is 0, the ladder at 0; every path and the ladder one float above −1, and at
    −0.9999986931314616, the first rate past the life edge, which the points whose last
    power is 55 alone fail; and three rows holding the order through rules 22 to 24 (the
    joins before rule 23, rule 23 before 24, and inside rule 24 the certain factor before the
    life one, the floor scenario's paths, which only the certain form reads, at the certain
    form's past and every other at −1's). `TABLE_EDGES` loses "a mortality rate of 1 before
    the switch", now refused, and reads each edge, every value one a table holds as itself:
    the rate at 50 at 0.8695652173913043, mort_be_factor times it 0.9999999999999999;
    a rate of 1 at 65, the 연금개시나이, which the deferral does not read; every path at
    6.106226635438365e-16 with the ladder at 0, on point 4; every path and the ladder at 0,
    on point 4, at which the certain factor divides by nothing; and every path and the ladder
    at −0.9999986931314614, `(1 + i) ** 55` 5e-324, on the anchor (the rates of 1 at 64 and
    65, and the rate of 0, came with `0581e90`, the rework's own, R5 and R8 below, finding
    them unheld). And a new test,
    `test_a_survival_the_projection_takes_to_0_by_the_switch_raises_s_own_words`, holds S's
    own words: the anchor at 12 with a survival one float above 0, on the edge rate at 50,
    its survival underflowing to 0; and S point 9, the ratchet, on a male issue rate of 1
    at 50, which `Data` does not refuse there, raising the same line in S and in this model.
  - The `Projection` docstring of `pols_if_at`, `Data`'s rule list (14, 19, 22's closing
    sentence, 23, 24), the module docstring's T5 and `model-sec.md` (the interface table's
    `lives_if_init`, `annuity_amount_pp_init` and `annuity_fund_net_pp_init`, `Data`'s
    refusals, the count paragraph, the list of S's defects) say so.
- *Finding 3* (`0581e90`). `MALFORMED` gains a row in each of the thirteen stretches no row
  held, each breaking two rules and named by the first, the review's rows: (1, 2) no
  `premium_pp` column beside a `point_id` twice; (2, 3) that beside a count of −1; (4, 5) a
  duration of −121.5 on the point issued 13 months on; (5, 6) −121 beside a flag of 2;
  (7, 8) a sex X beside an issue age of 40.5; (9, 10) a 7-year premium term, neither the
  sum nor on the menu; (10, 11) one on its sum beside a premium of 0; (12, 13) a dividend
  on a 무배당 point beside a holiday of 4; (13, 14) that holiday beside a survival of 1.5;
  (16, 17) a blank fund beside a loan of −1, (17, 18) that loan beside blank dividends and
  (18, 19) those beside an annuity, on the every-module point at 200; (20, 21) a blank
  survival to the switch beside a blank vintage struck on it at 325. Rules 22 to 24's
  stretches are `ZERO_DIVISORS`' three order rows (finding 2). The page test's
  `_refused_without` counts a column a row takes out beside a second fault as no refusal of
  its own, so that the order row through rule 1 is not counted twice.
- *Finding 4* (`0581e90`). `NOT_ISSUED` gains twin 7, the commencement point, with both male
  terminal ages at 121 under `omega_age_max` 120, named by `annuitant_issue`, which
  `proj_len()` reads first.
- *Finding 5* (`0581e90`). `MALFORMED` takes `issue_age`, `premium_term_y`, `defer_gap_y`,
  `annuity_start_age`, `payout_term_y` (on the certain form) and `guar_term_y` at `2**53`
  beside `holiday_years`, a dividend of one float (5e-324) on a 무배당 point, and a survival
  one float below 1 on new business, each named by its bound's message. `UNREADABLE` takes
  `surr_chg_years` and `surr_chg_cap_level_years` at `2**53` (their bounds of their own,
  `runoff` and `divisor`), `acq_charge_years`, `surr_chg_cap_term_cap`, `loan_draw_year` and
  `holiday_max_years` at `2**53` (the `years` bound), and the tax table's `min_annuity_age`,
  `min_account_years` and `limit_denominator_base`; the run-off, the level period and the
  minimum age by default. `TABLE_EDGES` reads a guarantee ending at the terminal age, point
  3 on the issue table cut at 84, `x + n/12 + g = ω + 1`, by default, beside `NOT_ISSUED`'s
  83.
- *Finding 6* (`0581e90`). The every-state test restates, beside the splice's tables,
  `EVERY_STATE_SETS`: S points 1 and 4 on an annuity charge of 1, asserting an annuity of 0
  on a 평가액 above 0 among the rows; and S point 9 on `holiday_start_year` 0, a 납입유예 from
  issue, asserting a fund and dividends below 0. By default each set is restated on the side
  of the 연금개시일 its state lies on (in payment for the charge, in the deferral for the
  holiday), on both on the full grid. And variant 24, S point 9 on a 기본보험료 of
  1,000,000 won and a 추가납입 of 700,000, whose twelfths are inexact, joins the splice's S,
  restated by the every-state test (and issued a month on in T3's full grid): the test
  asserts its premiums paid lie off the schedule's product, which rule 15's slack admits.
- *Finding 7* (`0581e90`). `NAN_BOUNDS` gains a row for each floor written value first that
  no NaN of its own reached, on a model read for the test: `pricing_basis` answering NaN for
  `surr_chg_years` (`surr_chg_pp(0)` and `cv_pp(0)` on point 8 NaN); `avg_decl_rate` NaN
  (`surr_chg_cap_pp()` and `surr_chg_pp(0)` on point 8); `mort_anchor` answering NaN for
  `age_setback` (`check_mort_law_resid(0)` on point 1); and `tax_basis` answering NaN for
  `credit_cap` (`tax_credit_pp(0)` on point 1).
- *Finding 8* (`0581e90`). Variant 22, S point 2 from issue age 0 to 55 on the ratchet with
  a 20-year guarantee (the review's set b variant 32), restated at 1, 12, 47, 48, 660 and
  661; variant 23, S point 4 on the ratchet with the loan, a 0.2% dividend and a one-year
  납입유예 (its variant 33), at 180, 200, 431, 432, 433 and 600; the core takes (22, 12),
  the law's age at its floor at age 1, and (23, 600), the ratchet on the certain form in
  payment. A class fixture, `capped`, reads S and this model on the charges at 0.5 and 0.5,
  S point 8 restated at 12 and 30, and
  `TestTheSplice::test_the_statutory_cap_at_its_floor_continues_its_s_projection` compares
  each with S as T2 does, asserting the cap 0 in both and the 해약공제액 0 under a run-off
  above 0. The reach test names "the ratchet on the certain form in payment"
  (`AT_VALUATION`), "the law's age at its floor" and "the statutory cap at its floor"
  (`IN_FRAME`), reading the capped pair beside the core.
- *Finding 9* (`3dddff9`; the test module's prose in `0581e90`). `model-sec.md`: the twins
  agree at every argument S evaluates in its sweep, inside the frame, and part outside it,
  S's `mort_rate(-1)` 0.0007900615, `prem_paying(-1)` true, `tax_credit_pp(-1)` 82,500 and
  `mort_rate(972)` 1.0 against 0.0, false, 0.0 and 0.0, its `lapse_rate(-1)` raising; the
  model-wide charges cite §6.8's *Decided* 2 and 7; the floors that keep a NaN name the
  law's age, each sent its own; the *Tests* name what they hold now, the order in every
  stretch, every `2**53` bound, the zero divisors, the every-state sets, the fourteen
  variants and the cap's pair, and the stray indent goes. The test module's docstring names
  the zero divisors and the new variants; `VARIANT_MTHS`' entry 18 and the spec's comment
  line in `kr_sec_support.py` lose their extra indent. The `Projection` docstring's list of
  floors that keep a NaN stands: finding 7's rows make it true.

## Corrections to the record

`records/M19.md` and the plan's *Record — M19*, which this rework does not edit:
- *Departures* 6, the survival of 0 at the 연금개시일 projected with a ratio of 0, and the
  plan's *Decided* 4 (the orchestrator's): reversed. `Data` refuses the survival's zero
  where the tables and the point decide it (rules 14 and 23), and the projection raises S's
  own words where only it decides it (finding 2). The page's "where `Pension_KR_S` divides
  by zero" goes with it.
- *Departures* 18: the states S never reaches refused by name were five; with finding 1 they
  are seven, the 평가액 below its floor and the annuity above what its 평가액 strikes added,
  and rule 14's survival of 0 in the deferral besides.
- *What exists now*, the tests: 564 cases read 635 (632 at the rework's second commit's first
  form); `MALFORMED` 139 reads 165, `UNREADABLE` 84 reads 93, `TABLE_EDGES` 13 reads 18,
  `NOT_ISSUED` 13 reads 14, `NAN_BOUNDS` 12 reads 16, `ZERO_DIVISORS` 9 new, T2's splices
  179 read 192 with the cap's pair (32 in the core), T3's futures 33 read 36 (5 in the
  core); and "T5: 139 malformed tables (the rules in order, each threshold one float past
  its edge ...)" was not so: findings 3 and 5 say where it failed, which this rework closes.
- *Measured*: CPU times are not ones "which load does not inflate". The review's default run
  took 364.6 s of CPU at loads 4.5 to 6.3 and 235.7 s on the same tests at load 0.82, a
  factor of 1.55; *Departures* 24's reading of KR6 stands.
- *Measured*, the residuals' partings: the full grid's 212 rows part by at most 1.08e-19 of
  a count and 1.70e-17 of the premium, as the record says; the review's 124 rows of its own
  part by more, 1.11e-16 and 2.91e-17, each floor still 9 × 10^4 times above, and the floors
  stand.
- *Faults*: "77 ... every one but S5 ... caught" held of the classes the build reached; the
  review's findings 3 to 8 are the classes it did not, the orders of `Data`'s other
  stretches, six thresholds and fifteen `2**53` bounds, the every-state sets, four floors'
  NaN and three branches.
- *Carried into the C step*: the annuity factors' zero divisors, the certain form's
  `d^(12)` of 0 and the life form's power underflowing to 0, are refused at E (rule 24), so
  the compiled model meets no such input; the powers that overflow stay carried as they
  are. The survival to the switch the projection alone takes to 0 raises S's own words at
  E's cell, `pols_if_at`, which the C step keeps, in both engines.

## The faults

Each in a copy of its own of `git archive <commit> lifelib/libraries/krlib tools .github`,
by the review's runner (`review/M19/faults/faults.py`, imported by `m19r/faults/rework.py`,
which sets only the base tree and adds the rework's own), hard links but for the file the
fault edits, never in the worktree; each against the tests the review named for it, `-x`,
by default. The review's 25 ran on `ac9d5bf`, whose Pension files are the final tree's but
for `Data`'s one docstring line and the edges test's floor case below, which bear on none
of them, the floor case failing only where rule 19's slack goes, as R10 does (the light
ones three times, on `a406917`, `3857a3f` and `ac9d5bf`, alike); the
rework's own R1, R2 and R4 to R9 on `ac9d5bf`, R3 on `fe13cb5` and R10 on `fe13cb5` and on
the final tree. The light runs, under 120 MiB each, ran outside the slots; T5, E2, B1, B2
and B3, which read the splice or the every-state test, each took a `heavy.sh` call, and R3
and R10, about 1 GB each, ran outside them, the line hours long. Results in
`m19r/faults/results.jsonl` and `logs/`.

- *The review's 25 missed*, re-run as it wrote them, each with the tests the review named
  for it: every one caught, all by the default run's tests:
  - D1 to D6, D8 to D10: `MALFORMED`'s order rows, each its stretch's (D4 "a sex and an
    issue age", D5 "a premium term neither the sum nor on the menu", D6 "a dividend on a
    mubaedang point and a holiday", D8 "a blank fund and a loan", D9 "blank dividends and an
    annuity", D10 "a blank survival to the switch and a blank vintage struck"), 17 to 29 s;
  - P1: `NOT_ISSUED`'s "both terminal ages above omega_age_max on the commencement
    vintage", 20 s;
  - T1: `MALFORMED`'s "issue_age at 2**53"; T2: `UNREADABLE`'s "a minimum age of 2**53"; T3:
    its "a run-off of 2**53"; T4: `TABLE_EDGES`' "a guarantee ending at the terminal age";
    T6: `MALFORMED`'s "a dividend of one float on a mubaedang point"; T7: its "a survival of
    one float below 1 on new business"; 17 to 88 s;
  - T5: the every-state test, variant 24's rows refused without the slack, 28 s in a slot;
  - E2: the every-state test's "charged" set, an annuity of 0 on a 평가액 above 0 refused
    under the fault, 48 s in a slot;
  - B1: the statutory cap's pair, `TestTheSplice::test_the_statutory_cap_at_its_floor_
    continues_its_s_projection`, the cap below 0 at month 12, 130 s in a slot; B2: T2's
    `point22-d12`, `mort_rate_law` parting from S at the female ages below the setback,
    119 s; B3: T2's `point23-d600`, the certain form's ratchet in payment reading its blank
    struck table and raising a bare `KeyError`, where S continues, 134 s;
  - N1 to N4: `NAN_BOUNDS`' four new rows, 36 to 50 s.
- *The rework's own ten*, each on a new rule's edge or condition, by default:
  - R1, rule 14's survival of 0 refused on the life form alone: `MALFORMED`'s "a survival of
    0 on the certain form counting contracts", 20 s;
  - R2, the life form's strike held to 12 times the 평가액: `MALFORMED`'s "an annuity a
    float past what its pyeonggaaek strikes, life", 21 s;
  - R3, the 평가액's floor held on loan and 배당 points too: the every-state test, variant
    10's rows in payment, whose loan nets against the fund, refused, 22 s, 1,003 MiB,
    outside a slot, under 2 GB;
  - R4, rule 23 reading the deferral from the issue age, not the attained age:
    `ZERO_DIVISORS`' "a mortality rate a float past the factor's edge before the switch",
    its points' list longer, 5 s;
  - R5, rule 23 reading the 연금개시나이 too: `TABLE_EDGES`' "a mortality rate of 1 at the
    yeongeum gaesi nai", refused, 24 s;
  - R6, rule 23 reading the ratchet as the issue vintage: the same `ZERO_DIVISORS` case,
    the ratchet points named, 6 s;
  - R7, the payout ratio's guard restored, 0 where the survival to the switch is 0: the
    S-words test, 18 s;
  - R8, rule 24 refusing the certain factor's `d^(12)` of 0 at a rate of 0 too:
    `TABLE_EDGES`' "a credited rate of 0 at the switch", 28 s;
  - R9, rule 24 reading the life factor's powers a year short of the terminal age:
    `ZERO_DIVISORS`' "a credited rate a float past the life factor's edge", 9 s;
  - R10, the 평가액's floor held with no 1e-12 of slack: missed first (186 passed): every
    floor-binding 평가액 the tests restate reads back as itself. The edges test now writes
    one at its floor that the default parser reads back an ulp below it, the anchor past
    its guarantee paying 6,293,000 won a year (premiums paid 125,859,999.99999999, their
    floor 125,985,859.99999997 read as ...96, found by search over whole thousands of won,
    `_FLOORED_PREMIUM`), which the slack admits; run again, R10 is caught there, 66 s.
  The rework's ten: every one caught by default, R10 after the test it was missed by.

## The gate

On the shared 4-CPU machine, Python 3.13, modelx 0.33.0, pandas 3.0.5, each heavy run in a
`heavy.sh` slot of its own, other agents' runs beside it, loads 3 to 10; timed by
`scratchpad/bin/timed_cpu.py` (elapsed, the children's CPU, their peak resident memory, the
1-minute load at start and end); logs in `m19r/`. The module's full grid ran on a snapshot
of `ac9d5bf` (`git archive`), whose Pension files are the final tree's but for one docstring
line, `Data`'s reference to `pols_if_at` made a literal so that the docs resolve it (below),
which no test reads but the rst parse, run again on the final tree's files, and the edges
test's floor case (finding 1, R10), whose test was run again on the final tree on both
grids; the module by default, the conventions, the compiled conventions, the checks and the
doccheck on the final tree.

- *The module by default* (`-m "not cython"`), on the final tree: 343 passed, 292 skipped
  (M19's 298 and 266), the fingerprint test among the passed; 421.2 s wall, CPU 419.6 s,
  peak 3,259 MiB, load 4.1 to 2.0. On `ac9d5bf`: the same counts, 746.5 s wall, CPU 423.4
  s, 3,257 MiB, load 7.1 to 4.4. An earlier run of the rework's second commit's first form,
  the page test then failing on the order row through rule 1 and the every-state sets
  restated on both sides: 499.5 s wall, CPU 405.1 s, load 3.5 to 4.3.
- *The edges test* on the final tree, both grids (`KRLIB_SEC_FULL=1`, `-k
  edges_of_the_in_force`): 2 passed, 25.0 s, 862 MiB.
- *The full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`): 635 passed (M19's 564);
  1,772.5 s wall, CPU 1,218.6 s, peak 4,007 MiB, load 7.1 to 5.9.
- *The conventions' `Pension_KR` cases* (`test_model_conventions_kr.py -k Pension_KR`, one
  slot, on the final tree): 66 passed and 2 skipped, as at M19 and in the review; 90.7 s,
  CPU 87.5 s, peak 1,945 MiB, load 4.9 to 4.3; the twins against S at rtol 0 among them.
- *The compiled conventions* (`test_compiled_conventions_kr.py`, no marker, one slot, on the
  final tree): 80 passed and 1 skipped (the review's 69 passed; VA's C step since adds its
  compiled cases), 530.1 s, CPU 533.4 s, peak 3,792 MiB with the builds' compilers, load
  2.0; its uncompiled cases alone, `-m "not cython"`, 68 passed, 1 skipped and 12
  deselected, 38.2 s, 1,424 MiB, the `sec_kr` matrix's job cases among them.
- *The docstring tests* (`-k docstrings`, `KRLIB_REQUIRE_DOCUTILS=1`, one slot, on the final
  tree's model files): 2 passed, the rst parse of every docstring and their claims, 61.1 s,
  CPU 60.5 s, peak 2,788 MiB.
- *The checks*, on the final tree: `gen_sec_points.py --check Pension_KR_SEC`, "the
  generated files are current"; `gen_sec_fingerprint.py --check Pension_KR_SEC`, "reproduces
  its fingerprint", 35.1 s, CPU 34.8 s, 1,488 MiB, load 3.7 (40.7 s of CPU at load 6.1 to
  6.8 on the rebased tree's files, 46.9 s at 9.3 to 9.9 on `ac9d5bf`'s, 41.4 s at 2.5 on the
  first commit's: the hour's factor, the same work each time, up to 1.35);
  `check_sec_harness.py`, exit 0, krlib's copy 149 statements compared, 77 and 85 set aside
  (VA's C step and Child's E step since the review's 78); `gen_scaffolding.py
  lifelib/libraries/krlib --dry-run`, 0 files, the rework adding no cell;
  `gen_citation_links.py lifelib/libraries/krlib --dry-run`, no change; the worktree clean.
- *`doccheck.py`*, on the rebased tree with the docstring's fix, whose pages and docstrings
  are the final tree's: 625 pages, 0 warnings or errors, 438.0 s, CPU 260.0 s, 1,801 MiB. Its first run on the rebased tree found one warning, the reference rule
  23's docstring made to `Projection.pols_if_at`, which every library's `Projection`
  holds: the commit making the rule (`f026a6b`) writes it as a literal now.
- *krlib's whole suite*: not run, as the coordinator's word has it: the rework changes two
  shared files, each in a comment alone (the spec's comment line's indent in
  `kr_sec_support.py`, and Pension's times in the `sec_kr` job's comment).
- *Names*: no CSV changes (`git diff --stat 4b139b0 -- '*.csv'`: none); `names_search.py`
  on the product's 12 CSVs, 94 terms from `sources.md`: no hits. In the 954 lines the three
  commits add, the 94 terms and §6.8 *Names*' 21 publishers, brands and document codes
  (all but `hybrid`, *Decided* 9's key), 115 terms searched NFKC-folded and
  case-insensitive, short Latin tokens as whole words: no hit.

*KR6.* The module's default run passes the five minutes by more than before: 419.6 and
423.4 s of CPU on the final tree's tests at loads 2 to 7, against the review's 364.6 s at
4.5 to 6.3 for M19's tests, a sixth more, and the review's 235.7 s at a quiet hour for
those tests puts the rework's at about 270 s there: at the edge, within at a quiet hour and past at a loaded one, as M19's
*Departures* 24 reads it (JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's second
part*). What the rework adds by default, from the final run's durations at its load: the
every-state test 74.7 s wall against the review's 25.0 s, its two sets and variant 24 the
most of it, each set restated on its own side of the 연금개시일 by default; the two new
core splices, 13.5 s and under 4.6 s; the statutory cap's pair, 12.1 s; and the new cases
of `MALFORMED`, `UNREADABLE`, `TABLE_EDGES`, `ZERO_DIVISORS`, `NAN_BOUNDS`, `NOT_ISSUED`
and the S-words test, about 30 s together. What a cut would cost, read against the
machine's hour: the two every-state sets to the full grid alone, about 30 s, dropping by
default the states on an annuity charge of 1 and a 납입유예 from issue, E2 then caught by
default only if `TABLE_EDGES`' "an annuity charge of 1" joined the core; the review's cut
that keeps every kind, the two cold-chain tests sharing one traversal of the nine heads,
about 16 s. None is taken: every fault of the review's and the rework's is caught by
default as the module stands, and the `sec_kr` job's comment gives it as about eight minutes
over its core and thirty over its full grid, inside the job's 150 minutes.
