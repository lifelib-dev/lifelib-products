**Review and rework.**
- *The review* (`reviews/M18.md`). A second agent reviewed the C step's commit as it landed,
  `d6da134`, and the record as `9979187` gives it (§6.9, *Record — M18*, with its three
  *Decided* items), against §0, §2, §4, §5, §6.9, §7 and §8's K22, the brief, the prompt,
  JPLIB-SEC-PLAN.md §4 whole, Term's (`reviews/M2.md`), Immediate's (`reviews/M16.md`) and
  Medical's (`reviews/M10.md`) C-step reviews, WholeLife's and Cancer's C records, and
  CLAUDE.md's two rules, and injected 43 faults into copies of its own.
  - It re-derived *no number moved* on 325 rows, 28,844,564 values, the E model
    (`4b139b0`'s) and this one swept as C4 sweeps on the committed points, 198 rows of the
    full splice grid, the contract's extremes, 80 rows of its own on tables of its own
    (sets, paths and crediting bases out of order and interleaved, a four-fund set written
    out of its ids' order, every rate and charge its own) and 11 rows opened by hand at
    the edges of the opening state `Data` accepts: all identical but
    `annuity_ann_pp_init()` and `pols_annuitised_init()` on the 263 rows where they are
    blank, NaN at E and 0.0 here (R8), as the record says; and E's engine cell's 4,002
    cached values are this model's at E's arguments. Every size of `spec_sec.py` is its
    derivation's; the export's need is 2,567, under the sample's 11,000; the stack needs
    295 KiB on a thread at the deepest, the count's, touching 296, nothing within 16 KiB of
    K22's 320; `CHAIN_OVERHEAD` 24 holds, 21 at most measured; every table is read where
    the record says. No number the model projects on the tables the step swept is wrong;
    two of the record's claims are (finding 4), and one sentence each of the page and the
    sample (findings 8 and 6). VA's module passes under pandas 3.1.2, here and on CI.
  - Its ten findings: two defects (1, a fund table `Data` accepts, holding a set no point
    holds whose fund has no column, raising an unnamed `KeyError` on every point in force
    where the in-force model projected; 2, the ladder's refusal printing its floor as set,
    the engines' messages parting at a rung written as an int), seven gaps in what the
    tests hold (3, 4, 5, 6, 7, 9 and 10) and one in the record, the page and the
    compiled-only list (8). 23 of its 43 faults were caught; 20, U1 to U6, U8, D1, D2, D4,
    R1, R3, M1 to M4, N2, F1, F2 and O2, passed the tests meant for them, the default
    module, the full grid and the conventions' VA cases (U6 recorded, no row found where
    its order shows). All ten were accepted; finding 1 was decided as its second form, a
    missing column read as blank, as the in-force model read it.
- *How each was closed*, in three commits on `e07ed25`, the branch's tip, in the form of
  §6.10's *Review and rework* after *Record — M16*: the model and the sample, the tests, the
  prose. The C step having landed by fast-forward, the clean worktree was brought to
  `39d3dc3` (`git merge --ff-only`), and to `4a886d8` when CI's E-step rework and its record
  landed before any edit was made; since the C step the tip held Child's E step, the C
  steps of WholeLife, Cancer, LTC and Pension, the reworks of Immediate, Medical, LTC,
  Pension and Child, and the first CI run's fixes, `b14b942` giving VA's `_run_sec` its
  UTF-8 and `39d3dc3` writing krlib's C2 at 1e-10 into VA's C2 docstring and page. The
  three commits made there were rebased, without a conflict, onto `2439522`, Child's C
  step (`8cbddab`) and its record, and then onto `e07ed25`, CI's C step (`9eae588`) and its
  record: each added its own pins and their comment to `test_compiled_conventions_kr.py`
  beside VA's, its shard to `cython_kr`'s matrix and its node ids to the 3.11 step, and its
  block to the harness's specs, none touching a line of VA's; the merged pins hold all
  three products' (`HELD_BEFORE_THE_GUARD`: VA's sums test 5, Child's 5 and 5, CI's 7 and
  12). VA's files are byte for byte the same in the three trees. The checks the incoming
  changes could reach ran again on each rebased tree, and the gate's runs queued at a
  rebase ran on the rebased tree (*Gate*). Every child of the rework's scripts ran isolated
  (`python -I`), one at a time, none named after a standard-library module; the
  repository's tools ran as the gate runs them, their sibling modules on their path. The
  gate ran on `git archive` of each tree's commits (`m18rw/gate/tree`, `tree2`), and the
  faults on copies of their own, so that no file of the worktree was edited while a run of
  its module was under way.

  | Finding | Commit |
  |---|---|
  | 1, `Data.fund_pp_init()` reads a fund with no column as blank; 2, the ladder's floor printed as a float; 6, the sample's sentence | `52970a2` |
  | 1 to 10, the tests, the module's docstring and comments, and the compiled conventions' pin | `9b040ce` |
  | 1, 4 to 8 and 10, the page | `6c21130` |
  | 1, 3, 4 and 8, the record's sentences | this record |

  - *Finding 1* (`52970a2`, `9b040ce`, `6c21130`). Decided as the review's second form:
    `Data.fund_pp_init()` reads a fund whose `fund_pp_init_<j>` column the table lacks as
    blank, a list of NaN, as the in-force model's `fund_values_init()` read it; only a
    fund of a set no point holds may lack its column (rule 20), so the 0.0 the blank
    becomes stands at the positions of no point's row, read by no formula. The docstring
    and the `Data` table say so, and the page's input table: one column for each fund a
    point's set holds. `test_a_set_no_point_holds_needs_no_column_for_its_funds` reads the
    committed table, which has no `fund_pp_init_3`, beside a fund table holding a set no
    point holds (`UNUSED_SET`, funds 1 and 3): the table is read, `Data.fund_pp_init()` is
    the shipped model's array, and the anchor in force 84 months, the anchor in payment at
    300 and the 중도인출 point at 133 project the shipped model's `result_cf()` exactly
    (the first's `net_cf(0)` 35,575.60, the review's E figure); a compiled C4 case reads
    the same three points beside the set. K1, the fix undone, fails it (*The rework's
    faults*).
  - *Finding 2* (`52970a2`, `9b040ce`). The ladder's refusal prints `float(bond_floor())`,
    as every other refusal prints a Reference. `NOT_ISSUED` gains "a fund set below a
    floor raised to 1, written as an int": `bond_floor_long` 1, the anchor refused with
    "point_id 1: its fund set puts 0.5 of the premium in the chaegwonhyeong, below the
    ladder's floor of 1.0 for a 20-year deferral", whole, which the compiled refusal test
    compares with modelx's, every `NOT_ISSUED` case being one of its cases. K2, the
    message printing the rung as set, fails it: modelx's "1".
  - *Finding 3* (`9b040ce`). `NOT_ISSUED` gains the 추가납입's cap at the int 0 (point 8,
    "... is above addl_prem_cap_ratio, 0.0, the chuga napip cap"), the 중도인출's 50% cap
    at the int 2 and its residual floor at the int −1 (point 9, "... not 2.0" and "...
    not -1.0"), `issue_age_max` at 69.0 (point 10, "15 to 69") and `annuity_age_min` at
    61.0 (point 1, "61 to 80"); `NONFINITE_DOMAINS` gains each share written as an int
    past its domain, `derisk_bond_target` 2, `bond_floor_short` −1, `bond_floor_mid` 2 and
    `bond_floor_long` −1, refused on every point of the extract, each in the default run's
    core (`NONFINITE_CORE`); every message whole, and each compared compiled. With the
    cases already there, each Reference a refusal prints has a refused case written as an
    int where it is held as a float and as a float where it is held as an int. M1 to M4
    fail them.
  - *Finding 4* (`9b040ce`). Rows opened by hand at the edges of the state `Data`
    accepts, which no row the generator writes reaches (`OPENING_ROWS`, the review's
    opening rows its model): the anchor paid up, `PAID_UP`, reopened on sets of the
    module's own written out of their ids' order, `ORDER_SET` (funds 4, 2, 3, 1, three
    채권형), `THREE_SET` (3, 1, 2, two) and `FIVE_SET` (2, 5, 4, 3, 1, four), beside the
    shipped sets (`OPENING_EDITS`). The sums test reads, before its guard, `ORDER_ROW`,
    its funds 2²⁵, 2⁻²⁸, 2⁻⁸¹ and 2⁻⁸¹ in the set's order; `DERISK_ORDER_ROW`, on the same
    set at the de-risking at `T − 36`, its funds 2⁻⁸¹, 2²⁵, 2⁻⁸¹ and 2²⁵; `PLAIN_ROW`, on
    `THREE_SET`, its funds 2⁻²⁸, 2²⁵ and 2⁻²⁸; and `DERISK_SUM_ROW`, the 미보증형 on
    `FIVE_SET` at the de-risking, its 주식형 at 2²⁵ and its four 채권형 at 2²⁵, 2⁻²⁸, 2⁻⁸¹
    and 2⁻⁸¹, on tables whose 월공제액 is nil (`NIL_DEDUCTION_EDITS`: the GMDB charge, the
    maintenance charge after 납입완료 and the risk rates at 0). On each, the opening
    account, `av_pp_init()`, and every sum of `SUM_CELLS` in every month it sums must be
    the row's own terms added as `sum` adds them from 3.12, in the set's order, written out
    (`_compensated`), by `float.hex`; and the same terms added in the reverse order must
    part from it in `ORDER_ROW`'s opening account and its account at `BEF_PREM` and
    `BEF_DEDUCT` in month 0 (2²⁵ against `0x1.0000000000001p+25`), somewhere in
    `DERISK_ORDER_ROW`'s deferral (16 sums, the first `av_pp(1)`) and in the amount
    `DERISK_SUM_ROW` de-risks in month 0 (`0x1.3333333333334p+24` against
    `...332p+24`); and added plainly, in `PLAIN_ROW`'s opening account (2²⁵ against S's
    2²⁵ + 2⁻²⁷). Two assertions before the guard, five in all, which
    `test_compiled_conventions_kr.py`'s `HELD_BEFORE_THE_GUARD` pins, its comment saying
    what they hold; the node ids the 3.11 step runs are unchanged. U1 and U5 fail it.
    U6, the de-risking's 채권형 total in reverse, which the review recorded with no row
    found where its order shows, is no equivalent mutant: the month's deduction scales the
    채권형 off the powers of two an order needs before the de-risking totals them, and
    three 채권형 are too few for a compensated total's order to show on the patterns
    tried; four, on tables whose 월공제액 is nil, enter the de-risking as they opened, and
    their total's order moves the amount de-risked by two ulps. U6 fails the sums test.
    The moved tables' test holds each row's 부가보험료 rate, `loading_rate()`, to S's
    chain by `float.hex`, and asserts that the charges chained other first part from it
    on the splice's charge lines (0.0967 against 0.09670000000000001), as U8 does: U8
    fails it. A compiled C4 case reads every opening row, the nil-deduction row on its own
    tables. The record's two false sentences are corrected below.
  - *Finding 5* (`9b040ce`). The infinite-total test compares, on the soaring row, the
    month's investment income and its 운용보수 with S's by `float.hex` and `repr` to the
    account's infinite month, 121, beside the account, and asserts there each of the
    three an infinity and its terms with the carried error put back NaN (`_unguarded`);
    and on `INFINITE_ROW` (in the deferral at 120) and `INFINITE_PAYOUT_ROW` (in its
    연금개시 month, 240), each opening with two funds of 1e308, which rule 20 accepts, the
    opening account is its terms' `sum`, an infinity, by `repr`, where they give NaN with
    the carried error put back, and on the second the account struck, the 연금 연액 struck
    from it and the transfer, `av_transfer(0)`, are infinities (the first's account past
    month 0 is NaN, infinity over infinity, which the test does not read). The compiled
    opening rows' C4 case reads both rows. U2, U3 and U4 fail it.
  - *Finding 6* (`52970a2`, `9b040ce`). The moved tables' crediting table writes its bases
    out of their sorted order and interleaved, `min_guar`, `a_basis` (sorted first,
    written second), `decl_2026`, each basis's bands rising and every band declaring and
    flooring apart, `decl_2026`'s declared rate 0.0253, 0.0247 and 0.0251 by band and
    `a_basis`'s floor above its declared rate from its seventh year (`BANDS_APART`, the
    review's `my_crediting` its model); a fourth twin, S point 6 on `a_basis`
    (`APART_TWINS`), and the anchor restated in force at 84 on the 50/50 set written
    주식형 first (`APART_DERIVED`), compared from month 84 as T2 compares; each row's
    `basis_code()` its basis's place among the sorted bases; and the compiled C4 case on
    the moved tables reads them. D1, D2, R1 and R3 fail it. The rows opened by hand each
    read each fund from its own column, and `NIL_BOND_ROW` and `NIL_BONDS_ROW`, at the
    de-risking with their 채권형 at nil and the 주식형 at 30,000,000 won, on a set of one
    채권형 and of two, split the amount de-risked over the 채권형 by their count, each
    fund after the de-risking S's split written out, by `float.hex`, every check True
    (`test_a_row_opened_by_hand_reads_its_own_funds_and_de_risks_into_a_nil_
    chaegwonhyeong`), the compiled opening rows' case reading both. D4 and R3 fail it.
    `sample_sec.py`'s docstring says the 채권형 at nil at a de-risking is reached by rows
    the tests open by hand, which no generated row reaches, and the compile tests reach it
    on the opening state's edges.
  - *Finding 7* (`9b040ce`). `test_the_quantities_struck_at_the_yeongeum_gaesi_are_nan_on_a_
    point_valued_after_it` asserts the four of `STRUCK` the float NaN on each committed
    point valued after its 연금개시 (points 16, 17, 18, 21 and 25) and a finite float on
    every other, and `test_the_compiled_model_leaves_the_quantities_struck_at_the_yeongeum_
    gaesi_nan` the same of the compiled model, in a child (`run_compiled`). N2 fails the
    first.
  - *Finding 8* (`9b040ce`, `6c21130`). `COMPILED_ONLY` gains `ann_surv(61)`, modelx's
    0.0, which reads the 연금사망률 at 120 past the `x` cache, beside `ann_surv(62)`; and a
    second compiled-only case, on the far extract's first row, the anchor's twin on
    `FAR_SET` (funds 1 and 8), which `proj_len()` refuses in both engines
    (`COMPILED_ONLY_FAR`): `fund_alloc(8)`, modelx's 0.5, and `av_pp_at(0, BEF_DEDUCT)`,
    modelx's 273,990.0, as the fix names, and `fund_growth(8)`, `av_pp_init()`,
    `av_pp(0)`, `inv_income_pp(0)` and `mth_deduct_pp(0)`, each a number modelx computes,
    each `IndexError` compiled. The comment above the list, the refusal test's docstring
    and the page's *What it refuses* say which year's survival returns and which refuses,
    and that on a point refused for a fund past `fund_id_max` each cell of the fund, called
    on its own, raises compiled where modelx computes.
  - *Finding 9* (`9b040ce`).
    `test_each_residual_floor_sits_ten_times_inside_its_checks_tolerance` reads the
    comment above `ABSOLUTE_RESIDUALS` (`_comment_above`): the absolute floor it states,
    1e-11, is `ABSOLUTE_FLOOR`, a tenth of `roll_fwd_tol` and at most a tenth of `val_tol`,
    and at least ten times the largest parting it states, 2.8e-17; the money partings it
    states, 1.3e-6 and 3.9e-7 of their floors, are each a tenth or less; and on the anchor
    in force 84 months, in month 0, where each money check's scale is above 1, each money
    residual, replaced by a Reference in that month and 0 in every other
    (`_stub_residual_in_one_month`), passes its check at 0.99 of ten times
    `_money_floor`'s floor and fails at 1.01 of it. F1 and F2 fail it.
  - *Finding 10* (`9b040ce`). The checks' NaN test, for the three checks whose residual
    is 0 in every month of the deferral its own guard bounds, the GMDB floor's, the 채권형
    floor's and the surrender cap's (`REPLACED_FOR`), also replaces `db_pp`, `bond_weight`
    and `surr_chg_pp` by their own formulas but NaN at the deferral's first month,
    `t_entry()`, and its last, the month before the 연금개시: on every point of the grid
    whose frame holds a deferral (three of the core's five, by default), the residual is
    NaN at those two months and no other, every other month of the cell the shipped value
    bit for bit, and the check False. O2 fails it, and the rework's K3, K4 and K5, the GMDB
    floor's guard a month late and the 채권형 floor's and the surrender cap's a month
    short, the two the review did not run.
  - *The module's text*: the module docstring's account of the representation and compiled
    sections; its first paragraph rewrapped (a line of 113 characters the C step left);
    the 기본보험료 case's comment true under either parser (pandas 3.0.5 read
    1000000.0000000001 as 1,000,000, 3.1.2 reads it as written), the review's note.
  - *No number moved.* No formula changed but `Data.fund_pp_init()`'s read of a missing
    column, which changes nothing on any table that has every column, and the ladder's
    message. `gen_sec_points.py --check VA_KR_SEC`: "the generated files are current";
    `gen_sec_fingerprint.py --check VA_KR_SEC`: "reproduces its fingerprint".
- *The record corrected* (§6.9, *Record — M18*, for the coordinator's edit):
  - *Departures*, *No number moved* (finding 1): after "The fingerprint is reproduced; T1,
    T2 and T3 hold as at E." add: "On one accepted input outside those tables a number did
    move: on a fund table holding a set no point holds, whose fund the model point table
    has no column for, which rule 20 accepts, `Data.fund_pp_init()` raised an unnamed
    `KeyError` on every point in force where the in-force model projected; it reads the
    missing column as blank since the review (*Review and rework*, finding 1)."
  - *Departures*, *Five sums*, *The order* (finding 4): for "no accepted row was found on
    which a fund sum's order shows, as Immediate's record found for its sums: on twelve
    random paths of either sign on variant 15's set, 8,640 sums, and on sixteen four-fund
    sets whose two large funds' monthly growths nearly cancel, 3,840 incomes against their
    reverse and the ids' order, none parted. So a sum over the set in reverse passes every
    test (*Faults*), the order no fault a test here can see, and the bit tests hold the
    compensation itself." read: "no path or set searched showed a fund sum's order (on
    twelve random paths of either sign on variant 15's set, 8,640 sums, and on sixteen
    four-fund sets whose two large funds' monthly growths nearly cancel, 3,840 incomes
    against their reverse and the ids' order, none parted), but the opening funds are
    inputs too: on the anchor paid up on a set of four funds opening at 2²⁵, 2⁻²⁸, 2⁻⁸¹ and
    2⁻⁸¹, the opening account and the account at `BEF_PREM` and `BEF_DEDUCT` in month 0
    are 2²⁵ in the set's order and the float after it in the reverse, and on a set whose
    four 채권형 open so at a de-risking, on tables whose 월공제액 is nil, the amount
    de-risked parts by two ulps. The bits test holds those rows to their own terms added
    as `sum` adds them, the reverse order parting, and a sum over the set in reverse fails
    it; and the opening account's compensation, which no twin shows, every twin opening at
    0, is held on a row of three funds opening at 2⁻²⁸, 2²⁵ and 2⁻²⁸, where a plain sum
    parts (*Review and rework*, finding 4)."; and for "the sums, 3." read "the sums, 5."
  - *Term's review, read against this step*, 4 (finding 4): for "and no accepted row was
    found on which a fund sum's order shows (*Departures*). The two faults that sum in
    another order pass every test, as recorded (*Faults*)." read: "and a fund sum's order
    shows on rows opened by hand, which the bits test holds (*Departures*): the account
    summed in reverse fails it, and the claims total in another order passes every test,
    as recorded (*Faults*)."
  - *Term's review, read against this step*, 6 (finding 3): for "each Reference a refusal
    prints has a refused case written as an int where it is held as a float, and as a
    float where it is held as an int (`NOT_ISSUED`): the premium bound at 999,999,
    `omega_age` at 80 (beside 80.0), the age bounds and `omega_age_max` at 36.0, 79.0 and
    119.0, and `fund_id_max` at 1 and 1.0; the counts of years at −1." read: "the premium
    bound at 999,999, `omega_age` at 80 (beside 80.0), `issue_age_min`, `annuity_age_max`
    and `omega_age_max` at 36.0, 79.0 and 119.0, and `fund_id_max` at 1 and 1.0, and the
    counts of years at −1, have a refused case written as an int where they are held as a
    float and as a float where they are held as an int (`NOT_ISSUED`); the 추가납입's cap,
    the 중도인출's two limits, the de-risking's target and the ladder's three rungs were
    written as floats alone, and `issue_age_max` and `annuity_age_min` as ints alone, and
    the ladder's refusal printed its rung as set, so that at the int 1 modelx printed 1
    where the compiled model prints 1.0. Each has a case written the other way since, and
    the ladder prints its rung as a float (*Review and rework*, findings 2 and 3)."
  - *Term's review, read against this step*, 7 (finding 8): for "and the survival past the
    payout's 61st year on a 연금개시 at 60, inside the `k` cache, which reads the 연금사망률
    at 121, past the `x` cache, modelx refusing the age the table lacks (`COMPILED_ONLY`,
    24 calls)." read: "and the survival over the payout's first 61 and 62 years on a
    연금개시 at 60, `ann_surv(61)` and `ann_surv(62)`, inside the `k` cache, which read the
    연금사망률 at 120 and 121, past the `x` cache, modelx returning 0.0 at the first, the
    table holding 120, and refusing the second (`COMPILED_ONLY`, 25 calls); and on a point
    refused for a fund past `fund_id_max`, each cell of the fund called on its own, which
    raises compiled where modelx computes (`COMPILED_ONLY_FAR`, 7 calls; *Review and
    rework*, finding 8)."
  - *Faults* (finding 4): for "*The account summed over the set in reverse,* and *the
    claims total in another order,* `MATURITY` first: missed, each test passing, the order
    showing on no row (*Departures*)." read: "*The account summed over the set in reverse:*
    missed then, the order showing on no row the step's tests read; the bits test catches
    it since on a row opened by hand (*Review and rework*). *The claims total in another
    order,* `MATURITY` first: missed, two kinds at most paying in a month, so that the
    order cannot show."; and in its opening paragraph, for "35 were injected; 33 were
    caught, and the two that sum in another order were missed, the order being no fault a
    test here can see" read "35 were injected; 33 were caught, and the two that sum in
    another order were missed, the claims total's order no fault a test can see; the
    account's showing since on a row opened by hand".
  - *Measured*, *The module's time* and *Decisions* 2: the rework's default run (*Measured*,
    below).
- *The rework's faults*, 25: the review's twenty missed, as its `faults/inject.py` wrote
  them, and five of the rework's own, each injected into a copy of the rework's tree
  (`git archive` of its commits, `m18rw/fault/base`; hard links but for the files a fault
  edits), never into the worktree, one at a time, each run capped at 6 GB of address space
  (`m18rw/fault/rework_faults.py`, `results.json`, `results_slot.json`,
  `results_final.json`, `run1.log` to `run3.log`). The eight whose tests read the
  module's committed model, swept whole, ran each in a `heavy.sh` call of its own; the
  others, whose tests read models of their own rows, under 2 GB, each without a slot
  (peaks 149 MiB to 1,081 MiB). All 25 fail a test meant for each:
  - *The review's twenty*:
    - U1, the account at each instant summed over the set in reverse: the sums test, "a
      sum of a row opened by hand is not its terms added as sum() adds them",
      `av_pp_at(0, BEF_PREM)` of `ORDER_ROW` 33554432.00000001 where its terms give
      33554432.0, 20.3 s;
    - U2, `av_pp_init` adding back a carried error that is not finite: the infinite-total
      test, `INFINITE_ROW`'s opening account NaN where its terms' `sum` is an infinity,
      4.5 s;
    - U3 and U4, the month's income and its 운용보수 the same: the infinite-total test,
      `inv_income_pp(121)` and `mgmt_fee_pp(121)` NaN where S's are infinities, 3.1 s and
      3.6 s;
    - U5, the opening account added plainly: the sums test, `PLAIN_ROW`'s `av_pp_init()`
      33554432.0 where its terms give 33554432.00000001, 21.2 s;
    - U6, the de-risking's 채권형 total in reverse: the sums test,
      `derisk_amount_pp(0)` of `DERISK_SUM_ROW` 20132659.199999996 where its terms give
      20132659.200000003, 21.9 s;
    - U8, the 부가보험료 rate's three charges, the other charge first: the moved tables'
      test, `loading_rate()` 0.09670000000000001 where S's is 0.0967 on every row,
      19.3 s;
    - D1, the crediting bands' bases numbered by their first appearance: the moved
      tables' test, the band vectors naming `a_basis` on the file's first line,
      `min_guar`'s, 4.2 s;
    - D2, a point's basis numbered so: the moved tables' test, the anchor's `basis_code`
      2, `min_guar`'s place among the sorted bases, and its crediting rates `min_guar`'s,
      18.3 s;
    - D4, every fund of a set counted a 채권형: the opened rows' test, `NIL_BOND_ROW`'s
      채권형 given 11,995,192.60 where S's split gives 23,990,385.20, 2.1 s;
    - R1, the crediting scan stopped at another basis's line once it has found its own:
      it passed the moved tables' test in its first form, which compared the twins in
      every cell S caches and so the crediting rate at the 연금개시 alone, no formula
      reading a later payout year (19.7 s); the test now holds each row's three crediting
      readers at every payout year by `float.hex`, and R1 fails it, `decl_rate(4)` of the
      anchor's twin 0.0253 where S's is 0.0247, 33.1 s (*Finding 6*);
    - R3, the opening funds held by each set's ids in ascending order: the opened rows'
      test, `DERISK_SUM_ROW`'s funds each another's, and the moved tables' test, its row
      in force on the 50/50 set written 주식형 first, 18.4 s;
    - M1 to M4, a refusal printing `issue_age_max`, `annuity_age_min`,
      `addl_prem_cap_ratio` and `wd_min_residual_pp` as set: the refusals of what the
      contract does not issue, "15 to 69.0", "61.0 to 80", "addl_prem_cap_ratio, 0," and
      "not -1", 15.9 s to 18.2 s;
    - N2, `struck_unknown()` 0.0: the struck quantities' test, the four 0.0 on points 16,
      17, 18, 21 and 25, 41.9 s;
    - F1, `ABSOLUTE_FLOOR` at 9e-11: the floors' test, the comment's 1e-11 not the floor,
      38.8 s;
    - F2, each money residual floored at nine tenths of its check's tolerance: the floors'
      test, each money check False at 0.99 of ten times its floor, 39.0 s;
    - O2, the GMDB floor's residual 0.0 in the deferral's last month: the checks' NaN test,
      the anchor in force 84 months, its residual NaN at month 0 alone where `db_pp` is NaN
      at 0 and 155, 39.5 s.
  - *The rework's own*: K2, the ladder's rung printed as set again: the refusals of what
    the contract does not issue, "below the ladder's floor of 1", 20.8 s; K1, finding 1
    undone, a fund with no column read by name: the unused set's test, modelx's
    `FormulaError` from `KeyError: 'fund_pp_init_3'`, 39.9 s; K3, the GMDB floor's guard a
    month late (`t == t_entry()` answered 0.0), and K4 and K5, the 채권형 floor's and the
    surrender cap's guards a month short (`in_deferral(t + 1)`), which the review did not
    run: the checks' NaN test, each residual 0.0 at one end of the deferral where its cell
    is NaN, 40.9 s, 43.0 s and 39.6 s. The eight runs in slots each peaked at 2,520 to
    2,530 MiB.
**Measured.** On the shared 4-CPU machine, Python 3.13, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, pandas 3.0.5, other agents' heavy runs beside every run; each figure
`scratchpad/bin/timed.py`'s or `timed_cpu.py`'s:
- *The default module*, `-m "not cython"`: 369 passed, 420 skipped and 15 deselected (the
  C step's 355, 420 and 12, the rework's fourteen tests and cases by default and its three
  compiled tests), 361.4 s wall and 359.9 s CPU at a load of 3.4 to 3.3 on the rebased
  tree, and 499.1 s wall and 389.3 s CPU at 3.9 to 5.5 on `ff554cb`, before the rebase;
  each peaked at 4,218 MiB. It stands past KR6's five minutes as the C step left it (its
  *Decided* 2, 369 to 438 s wall), the rework adding about 20 s of the run's durations:
  the sums test's rows opened by hand within the run's spread (16.0 s, the review's run of
  the C step's 16.2 s), the moved tables' test about 6 s for its fourth twin, its row in
  force and the crediting readers at every year (15.4 s, against the review's 8.9 s), the
  opened rows' test 2.5 s, the unused set's 1.7 s, the three replaced cells' NaN cases
  about 1.4 s each, the floors', the struck quantities' and the infinite rows' about 1 s
  each, and the nine refusal cases about 0.5 s each.
- *The full grid*, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on `ff554cb`: 789 passed and
  15 deselected, 1,554.1 s wall, 1,536.6 s CPU, peak 4,423 MiB, load 3.1 to 3.7.
- *The compiled shard*: by default on `ff554cb`, 18 passed, 701.6 s, peak 4,029 MiB, load
  5.5 to 3.2: C3's call with the build 192.9 s, the splice grid's C4 116.7 s, the refusals
  75.4 s, the opening state's edges 18.0 s, the set no point holds 8.5 s, the struck
  quantities 0.5 s; on the full grid, on the rebased tree, 18 passed, 1,279.7 s, peak
  4,024 MiB, load 3.2 to 2.9, the splice grid's C4 755.1 s. The stack test's warning in
  each, the C step's bracket: ran on 320 KiB and up and not on 288, and on the main
  thread.
**Gate**, each heavy command in its own `heavy.sh` call, other agents' runs beside every
one, on three trees, each `git archive` of the rework's commits: `ff554cb`, the three
commits as first made on `4a886d8`, before the moved tables' test held the crediting readers
at every payout year (finding 6, R1), whose files of VA's differ from the final tree's in
that test alone; the same on `2439522`; and the final commits on `e07ed25`, `6c21130`, the
runs queued at each rebase run on the rebased tree (a run's tree refilled with the rebased
commit before it began, none of its files read yet):
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=variable_annuity python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: by default, on `ff554cb`, 18 passed, the C step's 15
  and the rework's three, 701.6 s, peak 4,029 MiB; with `KRLIB_SEC_FULL=1`, on
  `2439522`'s rebased tree, 18 passed, 1,279.7 s, peak 4,024 MiB, its eighteen tests the
  default run's, the splice grid's C4 on every row where the default reads the core, so
  every compiled test passed on the rebased tree as well (*Measured*); the stack's
  warning the C step's bracket.
- The module by default, `-m "not cython"`: 369 passed, 420 skipped and 15 deselected, on
  `2439522`'s rebased tree, 361.4 s, and on `ff554cb`, 499.1 s; on the full grid,
  `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on `ff554cb`, 789 passed and 15 deselected,
  1,554.1 s, peak 4,423 MiB (*Measured*). The moved tables' test in its final form ran
  alone on the final tree's files, 1 passed, 20.1 s, 507 MiB.
- The module by default under pandas 3.1.2 (`ci/venv_pd31`), on `2439522`'s rebased tree:
  368 passed, 421 skipped (the docstrings' rst test, docutils absent, the one more) and
  15 deselected, 328.0 s wall and CPU, peak 4,212 MiB, load 2.1 to 3.4.
- The conventions' VA cases, `-m "not cython" -k "VA_KR or variable_annuity"` over both
  conventions modules, on `2439522`'s rebased tree: 75 passed and 2 skipped (the
  notes-orientation companion cells, as at M17), 108.6 s, peak 2,480 MiB. On `e07ed25`'s:
  `test_compiled_conventions_kr.py` without a compiler, whole, with `--big`, 99 passed and
  30 deselected, 535.3 s wall, 309.0 s CPU, peak 4,548 MiB, load 6.5 to 8.4, the 3.11
  step's node ids and every product's pins among it; and the model conventions' VA cases,
  `-k VA_KR`, 66 passed and 2 skipped (the companion cells), 123.6 s, peak 2,387 MiB.
- Python 3.11 (`m2/venv311`, 3.11.18), on `e07ed25`'s rebased tree: the two guarded tests
  by node id and the four tests of the totals and the opened rows beside them, 5 passed and
  1 skipped, the sums test at its guard, naming 3.11 ("Python 3.11's sum() adds floats left
  to right, ... the rest was held"), having held its five assertions, the rows opened by
  hand among them, 77.3 s, peak 2,851 MiB; the model conventions' `VA_KR_SEC` cases, 37
  passed and 1 skipped (no notes-orientation companion cells), 58.0 s, 2,319 MiB, T1's
  twins agreeing with no floor, as VA takes none.
- krlib's suite without the SEC modules, `-m "not cython"`,
  `--ignore-glob='*test_*_kr_sec.py'`, with `--big`, the rework changing a shared file
  beyond a comment, the compiled conventions' pin, on `2439522`'s rebased tree: 2,486
  passed, 21 skipped and 28 deselected, 1,910.9 s wall and CPU, peak 7,418 MiB, load 3.1
  to 2.8. The SEC modules read none of the rework's shared change: VA's own ran above, and
  no other module reads the pins.
- On each tree: `gen_sec_points.py --check VA_KR_SEC`, "the generated files are current";
  `gen_sec_fingerprint.py --check VA_KR_SEC`, "reproduces its fingerprint", 18.0 s to 27.1
  s, 1,406 MiB; `check_sec_harness.py`, exit 0, krlib's copy 149 statements compared, 77
  and 93 set aside on `ff554cb` and 77 and 96 on the rebased trees (the specs added
  since); `gen_scaffolding.py lifelib/libraries/krlib --dry-run`, 0 files; `md_lint.py
  lifelib/libraries/krlib`, 0; `gen_citation_links.py --dry-run`, no change.
  `doccheck.py`: 625 pages, 0 warnings or errors, on `ff554cb` 371.5 s, on the final tree
  before the rebases 272.2 s, on `2439522`'s 240.8 s and on `e07ed25`'s 247.4 s, peak
  1,797 to 1,821 MiB, each run without a slot, under 2 GB.
- No CSV changed (`git diff --stat 4a886d8 HEAD -- '*.csv'`: none), so no names search on
  the inputs was due. The tests write their tables, the sets `zz3`, `zz4`, `zz5` and
  `unused` and the basis `a_basis` among them, into temporary directories alone.

**Carried.** For later products, beyond what the findings state and §4's rules already hold:
- *An order an accepted input shows may need a table that lets it through:* the month's
  deduction scales every fund by the same share before the de-risking totals the 채권형,
  rounding them off the powers of two a compensated total's order needs, so that no row on
  the shipped charge tables showed the de-risking's order, and three 채권형 were too few
  on the patterns tried; on tables whose 월공제액 is nil, four did. A search for a row
  where an order shows varies the tables that act between the opening and the sum, as
  well as the opening state, the paths and the sets.
- *A cell a fund's id keys reads past its cache on a point the frame refuses:* a refusal by
  `proj_len()` does not stop a cell called on its own, and a compiled cache sized to the
  bound raises `IndexError` where modelx computes; the compiled-only list names such a
  point's cells beside the arguments past a cache.
