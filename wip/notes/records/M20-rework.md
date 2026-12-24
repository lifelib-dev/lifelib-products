# M20's rework (Pension savings' C step, the review's findings 1 to 11)

**Review and rework.**
- *The review* (`reviews/M20.md`). A second agent reviewed the C step as it landed by
  fast-forward on `ba5a69b`, `ba551cb` (the default run's cut), `031bcf9` and `7a5bd31`
  (CI's first run's two fixes) and `39723dc` (the C step), and the plan's record of them,
  `72412eb` (§6.8, *Record — M20*, its five *Decided* items), with `39d3dc3`, against the
  brief and prompt, §4's rules (*Decided at the first CI run* among them), §6.8's *C* list,
  *Record — M19* with its *Carried* list and its *Review and rework*, JPLIB-SEC-PLAN.md §4
  whole, the C-step reviews before it and CLAUDE.md's two rules.
  - It re-derived *no number moved* on 420 rows, 20,753,699 values, the E model and this
    one swept as C4 sweeps: every value identical but the record's 1,444 blanks, NaN at E
    and 0.0 here. Every size of `spec_sec.py` is the largest argument the shipped contract
    asks plus one; the sample's limit four times the export's need rounded up; every code
    read by its own cells; every `**` an accepted input overflows in M22's form; rule 25 and
    the law's check refuse alike in both engines; the `parsed` edge holds under both pandas;
    the claims total's two equivalent faults stay equivalent; no chain within 44 KiB of
    K22's 320. Of the five *Decided* items, 1, 2, 4 and 5 stand; 3's instalments' figure was
    the record's error (finding 8).
  - Its eleven findings: one defect, from the E step, the pricing table's
    `holiday_max_years` bounded by nothing, which lengthens the 확정기간연금형's frame past
    every cache, the compiled model raising `IndexError` where modelx projected (1); six
    gaps in what the tests hold: the 주6 deduction's order, which shows on an accepted row
    against the record's search (2), the loading's and the instalments' finite guards at an
    infinite total (3), the 해지 basis decoded by first appearance (4), rule 25's place after
    rule 24 (5), the law's domain at its edge (6) and the residual floors (7); and four in
    the record, the page and the tests' prose: the instalments' figure, 249 of 379 for a
    plain sum, the record's 9 the residual's (8), the deepest cold call a ratchet point's,
    2,940 in the export and 276 KiB compiled (9), the claims total's premise, the annuity
    never −0.0, false on an accepted row (10), and the default run's comparison with E's and
    its next cut (11). 31 of its 42 faults were caught, two equivalent, nine missed (U1, U2,
    U3, D4, G2, G8, F1, F2, F3). All eleven were accepted, each as the review recommends,
    with the coordinator's decisions (the rework's prompt): finding 1 by a Reference,
    `holiday_max_years_max`, 3; finding 2 by an `ORDER_ROW` of the deduction's; and no cut
    at this rework.
- *How each was closed*, in three commits on `1692de8`, the branch's tip, in the form of
  §6.1's *Review and rework* after *Record — M2*: the model and the sample, the tests, the
  prose. The C step having landed by fast-forward, the clean worktree was brought to the
  tip (`git merge --ff-only`), whose Pension files are `39723dc`'s but `39d3dc3`'s two
  lines; the rework was made there; the tip had not moved when the gate ended
  (`1692de8`), so no rebase was needed, and `_committed_chunks` is as the tip has it.
  Every child of the rework's scripts ran isolated (`python -I`), none named after a
  standard-library module, each pytest run with a `--basetemp` of its own, and no test
  file was edited while a run of its module was under way: the gate's runs read a
  snapshot of the tree (`m20r/snap`, `diff -rq` against the worktree, removed after),
  synced only while none ran there.

  | Finding | Commit |
  |---|---|
  | 1 and 9: `Data.holiday_max_years_max` and its refusals, `proj_len()`'s and `Data`'s docstrings, the spec's derivation; the sample's need (4 files, +82 −32) | `291f407` |
  | 1 to 7, 9 and 10: the tests, the guard's pin, the conventions' scope test, the harness's comment (4 files, +557 −116) | `746fe59` |
  | 1, 2, 3, 8, 9 and 10: the page (1 file, +133 −93) | `2cb5190` |
  | 8 and 11, and the rest: the record | this record, *The record corrected* below |

  - *Finding 1* (`291f407`, `746fe59`, `2cb5190`). A `Data` Reference,
    `holiday_max_years_max`, 3, the pricing item's own provenance, "up to three spells of
    one year during the premium term" [S8]. `Data.pricing_values` refuses, first, before
    the file is read, the Reference itself where it is not a finite number of years
    ("holiday_max_years_max must be a finite number of years, not nan"), not a whole one,
    which the compiled int would cut, or below 0, as `model_point_table` refuses
    `future_horizon_mth`; and then, after each item's domain, a `holiday_max_years` past it,
    by file and line: "pricing_table.csv: holiday_max_years must be at most
    holiday_max_years_max, 3, the longest napip yuye the caches are sized for
    (spec_sec.py); it is not on line [24]", the bound printed as `int()`, as the compiled
    model holds it. `spec_sec.py`'s comment derives the certain form's bound from the
    References, `annuity_start_age_max + holiday_max_years_max - issue_age_min + 20` years
    from issue, the longest certain period on `Data`'s menu 20, 80 + 3 − 0 + 20 = 103 years,
    1,236 months, inside the life form's 121 and inside it at every bound up to 21; the
    contract "four References of Projection's and two of Data's". `proj_len()`'s
    docstring, `Data`'s (a paragraph of its own, *The longest 납입유예 is a Reference*, and
    `pricing_values`' rules) and the page's *Caches* paragraph and refusals name the bound,
    and the page says §6.8's "`h` ≤ 3" is now held. The tests:
    - `UNREADABLE` refuses the pricing table's 4, its message whole (*a holiday maximum past
      its bound*), in the default run; the compiled refusal test runs it compiled, as it
      runs every `UNREADABLE` case.
    - `test_the_longest_napip_yuye_is_a_reference_the_pricing_table_is_held_to`
      (`HOLIDAY_BOUNDS`): the shipped table read at 3 and at 3.0, a whole float read as its
      int; the bound at 2 and at 2.0 refusing the shipped 3, and at 3.0 refusing a table's
      4, each message printing the bound as an int, so that the refusal is held in the
      Reference's other form, as the coordinator's rule asks; and the bound itself refused
      at −1 and −1.0, at NaN and either infinity, and at 2.5 and −0.5.
    - The compiled refusal test runs each refused case it can hold compiled, by the anchor's
      `result_cf()` and by `Data.pricing_values`; `UNHELD` gains the bound at NaN and either
      infinity, which the compiled int raises on as each is set, and at 2.5 and −0.5, which
      it truncates to 2 and 0; `INT_REFERENCES` gains it; and the bound written as 3.0 is an
      accepted case, the anchor's twin projecting alike (*Departures* below).
    - The spec test asserts the certain form's formula in the comment and its bound,
      `12 × 103 ≤ 1,452`, from the References read from the source, the new one an int.
    - H1 (the refusal dropped) fails the Reference's test and the `UNREADABLE` case in
      modelx, and H1c, on a build of its own, the compiled refusal test (*The rework's
      faults*).
  - *Finding 2* (`746fe59`, `2cb5190`). The sums test reads the review's row,
    `ORDER_ROW` (26): S point 1's twin at a 기본보험료 of ₩2,808,280 a year, on a pricing
    table whose `avg_decl_rate` is 3,859,670,642,563,481.5 and `surr_chg_cap_rate` 0.0025
    (`ORDER_EDITS`). Before the guard, on any Python: the row is accepted, every check
    closing; its deduction's seven terms are S's; the compensated deduction in S's order,
    `0x1.4918666666667p+15`, parts from the same terms reversed, `…668p+15`; and the cap is
    the terms added as `sum` adds them, `0x1.1ab1602752545p+15`, where the deduction
    reversed gives `…544p+15`, so that the row keeps its power. Past the guard, the cap is
    S's by `float.hex`. `HELD_BEFORE_THE_GUARD`'s pin for the test rises from 3 to 7, the
    pins' comment saying what the four hold; the 3.11 step's node id is unchanged. The
    compiled compensation case takes the row on its own pricing table, C4 holding the
    compiled loop's order. `SUM_TWINS`' comment withdraws "No order of a sum's terms shows
    on a row the contract accepts" and gives the row and why the draws missed it; the
    page says the order shows and a test holds it. U1 fails the sums test, before the
    guard: the cap `…544p+15` where `…545p+15` is due.
  - *Finding 3* (`746fe59`, `2cb5190`). A test of its own,
    `test_the_loading_and_the_instalments_are_s_at_an_infinite_total`, on the review's two
    rows: S point 1's twin at a 기본보험료 of 1e308 on a tax table whose
    `contribution_ceiling` is the largest float and a pricing table whose two charges take
    0.5 each (`LOADING_PAST`), the loading's compensated sum an infinity and its unguarded
    loop NaN, the cap with it NaN, and the cap, the 해약공제액 and the cap's residual in the
    first month S's by `float.hex` and `repr`, the cap 0.0; and the committed point
    `C421`, the 20-year certain form in payment at 421, paying the largest float a year on a
    평가액 of an 11.9th of it (`_instalments_past`), at each anniversary of its payment in
    the frame the twelve instalments' compensated sum an infinity and the unguarded loop
    NaN, the residual the limit less the terms added as `sum` adds them on this
    interpreter, `-inf`. The compiled past-the-largest-float case takes both rows, each
    with its tables. U2 and U3 fail the new test (the cap NaN where S's 0.0; the residual
    NaN where `-inf`).
  - *Finding 4* (`746fe59`). `DECODED`'s first point is S point 5 on the `savings` basis,
    so that the decode test's table is read with a savings point first; its comment and the
    test's docstring say why. D4 fails it: `lapse_basis_code()` 0 where S's text gives 1,
    and each point's lapse rate read from the other basis.
  - *Finding 5* (`746fe59`). `ZERO_DIVISORS` gains the review's row, in the default run:
    *the life factor's powers beside the deduction's discount*, the anchor's twin made a
    25-year 전기납, the pricing table's `acq_charge_years` 25 and `avg_decl_rate` one float
    past the deduction's edge, every path and the ladder one float above −1, named by rule
    24 (`_LIFE_TO_0`, the life form's deferred points), compiled too, as the refusal test
    runs every case of `ZERO_DIVISORS`. G2 fails it, naming rule 25.
  - *Finding 6* (`746fe59`). The law's edge found as the parser at hand holds it
    (`_held_edge`, moved beside `_held_at_most`): `_LAW_EDGE`, 389.38190095728663, the
    largest `law_c` a table holds as itself at which the male issue table's `c ** 119` is
    finite, and `_LAW_PAST`, 389.3819009572867, one float on. `UNREADABLE` refuses the law
    one float past its edge, naming age 119, in the default run, compiled too;
    `TABLE_EDGES` reads the edge and projects the anchor on it, every number finite and
    `check_mort_law` alone False, the law off the file's rates, in the default run; and
    the compiled refusal test runs the edge as an accepted case, `proj_len()`,
    `check_mort_law()`, `net_cf(0)` and `mort_rate_law(0, 119)` and `(0, 118)` returning
    alike in both engines (*Departures*). G8 fails the edge's case.
  - *Finding 7* (`746fe59`). `test_each_residual_floor_sits_inside_its_check_s_tolerance`,
    as Medical's: each floor ten times inside `roll_fwd_tol`, read from the model's source,
    and at least ten times the parting the comment above `RESIDUALS` records, read from it,
    the comment's floor equal to the module's. And in the conventions,
    `test_pension_s_twins_take_no_floor_on_any_python`, beside Term's, Immediate's, Cancer's,
    Child's, CI's and WholeLife's scope tests, holding Pension absent from `TWIN_FLOORS`
    on every Python, the comment on Pension's twins naming it. F1 and F2 fail the floors'
    test, F3 the scope test.
  - *Finding 8* (this record). The record's *Departures* 7 and *Decisions* 3, and the
    landed *Decided* 3, corrected below: a plain sum of the instalments parts at 249 of 379
    anniversaries, §6.8's figure, and the residual the cell returns at 9, where the bit test
    sees it. The page's sums say both (`2cb5190`).
  - *Finding 9* (`291f407`, `746fe59`, `2cb5190`). The sample's comment, the page and this
    record name the ratchet point's 2,940 in the export and 276 KiB compiled; the limit,
    12,000, stands (4 × 2,940 = 11,760). `_stack_rows` copies each head onto the longest
    cover's two rows on each vintage of `STACK_VINTAGES`, the issue table's and the
    ratchet's, 48 heads where the C step's 24, and the stack test asserts each head's
    vintage and that both are there; `STACK_HEADS`' comment and the test's docstring say
    why. S9 (the ratchet copy dropped) fails it on a build of its own.
  - *Finding 10* (`746fe59`, `2cb5190`). The all-total test asserts the death claim never
    −0.0, the premise the start's equivalence rests on, where it asserted the annuity's;
    and reads the committed table with the anchor at 301 and the 20-year certain form at
    659 paying an annuity of −0.0 (`NEGATIVE_ANNUITIES`), the instalment −0.0 in every month
    of their frames, the death claim never, and the total 0.0 from either start. The
    docstring, the page and this record say so. N10 (the death claim −0.0 where it is 0)
    fails it.
  - *Finding 11* (this record, *Measured* and *Decisions*): E's module and this one
    measured back to back, and the next cut named.
- *Departures and precisions.*
  - *The Reference refuses itself first,* where it is not a finite whole number of years, 0
    or more, as `Data.model_point_table` refuses `future_horizon_mth`: the coordinator's
    rule asked for the bound's refusal and its other form. Set in modelx without it, a NaN
    or −∞ would fail every line and raise in the message's `int()`, naming nothing; +∞
    would hold no bound; and 2.5 would be printed as 2, the compiled int's. The compiled
    model raises on NaN and the infinities as each is set and truncates the fractions, as
    for the other int References, `UNHELD` holding each.
  - *Accepted cases in the compiled refusal test* (`_accepted_cases`). The prompt asked
    for the law's two cases "both run compiled by the refusal test"; `UNREADABLE`'s is a
    refusal and runs as every refusal does, and `TABLE_EDGES`' edge is accepted, which the
    refusal test had no form for. The test now takes cases both engines must accept,
    each call returning alike, and counts them apart from the refusals: the law at its
    edge, `proj_len()`, `check_mort_law()` (False), `net_cf(0)` and the law's rate at 119
    and 118; and the holiday bound written as 3.0, the shipped tables read. `refused`'s
    count still sums the plain cases alone.
  - *The instalment's −0.0 held, not only the death claim's premise* (finding 10). Beside
    the premise the coordinator named, the all-total test reads the committed table with
    the anchor at 301 and the 20-year certain form at 659 paying −0.0 a year, which `Data`
    accepts (`annuity_amount_pp_init`, 0 or more), and asserts the instalment −0.0 in every
    month of both frames (671 and 1), the death claim never, and the total `0x0.0p+0` from
    either start: the row that breaks the old premise is read, and the start still cannot
    show on it.
  - *The stack test's heads on both vintages* (finding 9): every head on both rows on both
    vintages, 48 cold calls where the C step's 24, the test 36.6 s compiled where the C
    step's took 26.1 s (*Gate*); the issue vintage's rows are the C step's, and the
    ratchet's the deepest.
  - *The certain form's bound in the spec test* reads the four References from the
    sources and asserts the comment's figures, `80 + 3 - 0 + 20 = 103` and 1,236 months,
    and `12 × 103 ≤ 1,452`, the `m` cache's months; the comment adds that the sizes hold
    at every `holiday_max_years_max` up to 21, the frame at 22 years and more passing the
    `t` cache's 1,574 (12 × (80 + 22 + 20) + 120 = 1,584).
  - *`HELD_BEFORE_THE_GUARD`'s pin for the sums is 7,* the C step's 3 and the order row's
    four assertions before the guard (the row accepted, its terms S's, the deduction's
    order, the cap's order), so that on 3.11 the order is held though the bits are not;
    the 3.11 step's node ids are unchanged.
  - *The harness's comment on Pension's spec* (`kr_sec_support.py`) names the bound beside
    the other refusals `Data` makes; `check_sec_harness.py` reads no comment, exit 0.
- *The record corrected* (§6.8, *Record — M20*, for the coordinator's edit):
  - *What exists now*, `sample_sec.py`: for "four times the export's measured 2,934, the
    survival at the longest frame's closing time" read "four times the export's measured
    2,940, the survival and the dividends at the longest frame's closing time on a
    `ratchet` point (M20's review, finding 9)". And for the stack test's "(`STACK_HEADS`,
    twelve heads on rows issued now and 120 months on)" read "twelve heads on rows issued
    now and 120 months on, each on the issue vintage and the ratchet". And add to the
    model: "a `Data` Reference, `holiday_max_years_max`, 3, bounding the pricing table's
    `holiday_max_years` (M20's review, finding 1)", and to `spec_sec.py`'s line "the
    certain form's bound, `annuity_start_age_max + holiday_max_years_max - issue_age_min +
    20` years, 103".
  - *Departures* 2: for "the dividends at the closing time 270 KiB, the deepest" read "the
    dividends at the closing time 270 KiB on the issue vintage and 276 on the ratchet, the
    deepest, each chain's first month on a ratchet point comparing the two vintages' annuity
    factors at its foot (M20's review, finding 9)"; for "the same on both rows" read "the
    same on both rows of each vintage"; for "under K22's 320 by 16%, and 1 MiB is 3.79 times
    it" read "under K22's 320 by 14%, and 1 MiB is 3.71 times it".
  - *Departures* 6: for "and neither can show either, the instalment, the first term,
    never being −0.0. The test asserts both premises ..., and they hold on every row read:
    ... and no claim of any kind is −0.0 there" read "and neither can show either, the
    death claim, the second term, never being −0.0, a floor at 0.0 times the deaths, which
    turns any −0.0 before it to 0.0. The instalment is −0.0 on an accepted row, an annuity
    in payment written −0.0, which `Data` reads as a number, 0 or more, though on none of
    the rows read (M20's review, finding 10). The test asserts both premises, the annuity
    never beside another kind and the death claim never −0.0, and reads the instalment
    −0.0 on the anchor at 301 and the certain form at 659, the total 0.0 from either
    start."
  - *Departures* 7: for "the instalments at 9 of the 379 anniversaries in payment. §6.8's
    *Sums* wrote 249 of 379 for the instalments; the twins here part at 9 (on Python 3.11,
    where `sum` is plain, as measured with S itself), so the figure is corrected here"
    read "the instalments at 249 of the 379 anniversaries in payment, §6.8's figure, and
    the residual the cell returns, the limit less them, at 9, where the bit test sees it,
    the subtraction rounding the drawn total's last bit away at the others (M20's review,
    finding 8)". For the sub-item "The order: no accepted row was found on which a
    compensated sum's order shows ... So no row holds an order, and the bit tests hold the
    compensation" read "The order: the deduction's shows on an accepted row, `ORDER_ROW`,
    S point 1's twin at a 기본보험료 of ₩2,808,280 on a pricing table whose 평균공시이율 is
    3,859,670,642,563,481.5 and whose 별표 14 coefficient is 0.0025, where the second and
    third of its seven terms add to an odd multiple of half an ulp of the first, beside a
    rounding tie, so that the terms reversed give another deduction and another cap
    (`0x1.1ab1602752544p+15` against S's `…545p+15`): the 60,000 random draws, the rate up
    to 2, met neither that rate, which `Data` accepts as a number above −1, nor that
    structure (M20's review, finding 2). The sums
    test holds the row before the guard and its cap's bits after it, and the compiled
    compensation case takes it. The loading's order, over two runs of equal terms, showed
    on none of 200,000 draws, and a payment year's instalments are equal." For "the
    sums, 3" read "the sums, 7".
  - *Departures* 8: add "and, since M20's review (finding 3), the loading at a 기본보험료 of
    1e308 on a tax table whose contribution ceiling is the largest float and charges of
    0.5 (`LOADING_PAST`), the cap S's 0.0, and the certain form in payment at 421 paying the
    largest float a year (`_instalments_past`), the residual S's `-inf` at each payment
    year whose instalments pass the largest float, where each loop with its carried error
    put back gives NaN; each compiled too".
  - *Measured*, *The default run against E's*: replaced by the pair measured back to back
    (*Gate*, below; finding 11), the record's 377.5 s against 312.8 s having been taken
    apart, not back to back.
  - *The gate*, the module by default, *The slowest*: read with the rework's (*Gate*).
  - *Term's review, read against this step*, 2: for "the survival at the closing time
    2,934, the dividends 2,930, the premiums paid 2,910" read "on the issue vintage the
    survival at the closing time 2,934, the dividends 2,930, the premiums paid 2,910; on
    the ratchet the survival and the dividends 2,940, the deepest (M20's review, finding
    9)", the profile having read the issue vintage alone. Item 3: for "no accepted row
    shows a sum's order (*Departures* 7), and the claims total, two kinds at most, can
    show none" read "the deduction's order shows on `ORDER_ROW`, and the sums test holds
    it there, in modelx and compiled; the loading and the instalments at an infinite total
    too (M20's review, findings 2 and 3); and the claims total, two kinds at most, its
    death claim never −0.0, can show neither its order nor its start". Item 7: "and on the
    ratchet, 276 KiB, the deepest".
  - *Faults*, *The claims total*: for "the first term, the instalment, is never −0.0, a
    literal 0.0 off payment and an amount of 0 or more times a count of 0 or more in it (no
    claim of any kind is −0.0 on those rows), so `−0.0 + annuity` is `annuity`. The
    all-total test asserts both premises, the annuity never beside another kind and never
    −0.0" read "the second term, the death claim, is never −0.0, so `(−0.0 + annuity) +
    death` is `(0.0 + annuity) + death` whatever the annuity's sign, the annuity −0.0 on an
    accepted row (M20's review, finding 10). The all-total test asserts both premises, the
    annuity never beside another kind and the death claim never −0.0".
  - *Faults*, *The sums*: add "and, since M20's review, the deduction summed in reverse
    (U1), by the sums test's order row, and the loading's and the instalments' finite
    guards dropped (U2, U3), by the loading's and the instalments' infinite totals".
  - *Carried into later products*, for "*An equivalent fault is held by its premise.* ... a
    total whose first term is never −0.0 no start's sign" read "a total one of whose later
    terms is never −0.0 no start's sign, read against every value `Data` accepts and not
    only the rows read: an annuity written −0.0 is accepted, and the first term's −0.0
    with it (M20's review, finding 10)". And add: "*A compensated sum's order is searched
    for where its terms can lie beside a rounding tie,* as §4's lesson has it
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*; §6.2, WholeLife's C-step rework,
    *A three-kind compensated total shows its order*): Pension's deduction showed its
    order on none of 60,000 random draws and on a row of the review's making, its second
    and third terms adding to an odd multiple of half an ulp of the first at a rate near
    2**52; the draws must reach the structure, at the values `Data` accepts, not only the
    shipped range (M20's review, finding 2)." And add: "*A bound a
    Reference does not hold is not held.* §6.8's "`h` ≤ 3" was a pricing table's value
    the E step bounded by nothing, and the compiled caches read it: a size derived from a
    value of an input file needs that value bounded by a Reference `Data` refuses past
    (M20's review, finding 1)."
  - *Decisions for the orchestrator* 3: for "the instalments' sum parts plainly at 9 of
    379 anniversaries, not 249 (*Departures* 7)" read "the instalments' sum parts plainly
    at 249 of 379 anniversaries, §6.8's figure, and the residual the cell returns at 9
    (*Departures* 7)"; for "the dividends' 270" read "the dividends' 276 on the ratchet".
    And *Decided* 3, as the coordinator corrects it at landing: "the instalments part at
    249 of 379 anniversaries, the residual at 9".
  - *Decisions for the orchestrator* 4: for "The C step does not lengthen it: E's module
    with the cut took 377.5 s at the same hour as the first, its cold sweep ... the C
    model's 30.6, the vectors and codes reading faster in modelx too, which pays for the
    representation section's 29 items and the label test" read the pair measured back to
    back and the next cut (*Gate*, *Decisions* below).
  - *Remains*: unchanged; the bench driver builds from the tree it times, the rework's
    model files among them.
- *The rework's faults*, each injected into a tree of its own made from a copy of the
  rework's snapshot (`m20r/snap`, hard links but for the files each edits, written afresh;
  `scratchpad/m20r/fault/rework_faults.py`), never committed, each run against the tests
  meant to catch it, one at a time, the light ones outside the slots, the three that read
  a build or the swept committed model each in a `heavy.sh` slot of its own; the review's
  nine as its `review/M20/faults/inject.py` writes them. The light ones ran on the
  snapshot as first synced, the rework's tests before four later edits (the
  all-total's −0.0 part asserted in every month, two comments and a docstring), which
  none of them reaches, and H1c with them; S9 and N10 on the snapshot at `c63dd87`, the
  first runner having stopped at its two hours' limit while S9 waited for a slot, N10
  still to come. All 16 were caught.
  - *U1*, the 주6 deduction summed from its last year down: the sums test, before the guard,
    on the order row, `('0x1.1ab1602752544p+15', '0x1.1ab1602752545p+15',
    '0x1.1ab1602752544p+15')`, the cap the reversed terms' where S's order's is due (1
    failed, 13.9 s).
  - *U2*, the loading's finite guard dropped: the loading's and the instalments' infinite
    totals, `['surr_chg_cap_pp(): nan, S 0.0', 'surr_chg_pp(0,): nan, S 0.0',
    'check_surr_chg_cap_resid(0,): nan, S 0.0']`; the sums test passed beside it, as its
    rows are finite (1 failed, 1 passed).
  - *U3*, the instalments' finite guard dropped: the same test, the residual NaN where S's
    `-inf` at every payment anniversary in the frame, `t = 11: nan, its terms -inf`, ...
    (1 failed, 1 passed).
  - *D4*, the points' 해지 basis numbered by first appearance: the decode test,
    `S point 5 with {'lapse_basis': 'savings'}: lapse_basis_code() is 0, S's text gives
    1`, and each lapse rate the other basis's, `lapse_rate(3) is 0.04, S 0.08` (1 failed,
    38.2 s).
  - *G2*, rule 25 checked before rule 24: the zero divisors' test by default, its new row
    refused by rule 25 where rule 24 is named (1 failed, 5 passed, 5 skipped).
  - *G8*, the law's check refusing a power past 1.7e308: the edges test's law at its edge,
    refused, "yields no rate at age 119" (1 failed, 48 passed, 66 skipped).
  - *F1*, `MONEY_FLOOR` at 1e-10, and *F2*, `ABSOLUTE_FLOOR` at 9e-11: the floors' test,
    the floor off its comment's (`('MONEY_FLOOR', 1e-10, 1e-11)`, `('ABSOLUTE_FLOOR', 9e-11,
    1e-11)`). And the same two with the comment changed beside them, *F1b* and *F2b*, so
    that the rule's own assertion is the one met: `assert (1e-10 * 10.0) <= (1e-10 * (1.0 +
    1e-12))`, `assert (9e-11 * 10.0) <= ...`; and *F4*, `MONEY_FLOOR` and its comment at
    1e-16, below ten times the parting the comment records: `assert 1e-16 >= (10.0 *
    1.7e-17)`. Each 1 failed, under 3 s.
  - *F3*, Pension's limit residual and roll-forward floored in `TWIN_FLOORS` on every
    Python: the conventions' new scope test, `assert 'Pension_KR_SEC' not in {...}` (1
    failed, 6 passed, `-k floor`).
  - *H1*, the holiday bound's refusal dropped, in modelx: the Reference's test and
    `UNREADABLE`'s case, each "DID NOT RAISE" (2 failed, 2 skipped).
  - *H1c*, the same on a build of its own (item 1), `KRLIB_REQUIRE_CYTHON=1`: the compiled
    refusal test, "a holiday maximum past its bound: idx 0: result_cf(): modelx returned,
    where a refusal was meant", and so for `Data.pricing_values` and for each bound of
    `HOLIDAY_BOUNDS` refusing the table, at 2, 2.0 and 3.0 (1 failed, 326.6 s, the build
    included); the tree made from the snapshot as first synced.
  - *S9*, the stack heads without their ratchet copy, `STACK_VINTAGES = ("issue",)`, on a
    build of its own (item 9), `KRLIB_REQUIRE_CYTHON=1`: the stack test, `assert {'issue'}
    == {'issue', 'ratchet'}`, the heads' vintages held to both (1 failed, 241.0 s, the
    build included). The test asserts besides each head's vintage as its row projects
    it, `proj.mort_vintage() == vintage`; no fault was injected there.
  - *N10*, the death claim −0.0 where it is 0, `db_pp_net(t + 1) * pols_death(t) or -0.0`
    (item 10): the all-total test on the swept committed model, `point 1, t = 300: the
    death claim -0.0, a negative zero`, at every month of the anchor's frame where it
    pays no death (1 failed, 61.4 s, peak 2,581 MiB, in a slot).
- *Gate*, each heavy run in a `heavy.sh` slot of its own through `timed_cpu.py` (elapsed,
  CPU, the children's peak resident memory, the 1-minute load at start and end), one
  command a call, each pytest run with a `--basetemp` of its own, removed after; logs in
  `scratchpad/m20r/runs/`. The heavy runs read the snapshot (`m20r/snap`), synced last at
  12:48, before the first of them began, at `c63dd87`'s tree (a commit since amended, its
  tree kept in the snapshot); the final tree, `2cb5190`,
  differs from it in comments, docstrings and the page alone (`git diff c63dd87 --stat`:
  the module +18 −15, `UNHELD`'s comment, the order row's comment and a sentence of the
  sums test's docstring; the conventions +2 −1, a comment's wrapping; the page +4 −4, two
  sentences of the sums). On the final tree's files: the three test modules collected,
  1,506 tests; the module's sums test, the floors', the Reference's and the infinite
  loading's and instalments', 4 passed in 16.7 s, and the conventions' floor tests, 7
  passed; and `doccheck.py`, `md_lint.py`, the scaffolding's dry run and the harness
  check (*The checks*). The machine: Python 3.13.18,
  modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, gcc 13.3.0, numpy 2.5.3, pandas 3.0.5,
  other agents' runs beside each.
  - *The `pension_savings` shard by default* (`KRLIB_REQUIRE_CYTHON=1
    KRLIB_CYTHON_SHARD=pension_savings pytest -m cython lifelib/libraries/krlib/tests`), its
    build included: 16 passed and 11,729 deselected, 1 warning, the stack test's record
    (the cold chains ran on a thread of 288 KiB and not of 256, and on the main thread), in
    793.2 s, CPU 802.9 s, peak 3,459 MiB, load 1.96 to 2.06. The slowest: the build, in the
    compile test, 226.4 s; the refusals 115.7 s (the C step's 99.9 s, the new cases among
    them); C4 on the splice grid's core 110.2 s; the float keys 64.2 s; the extremes 52.1
    s; the stack 36.6 s (the C step's 26.1 s, its heads doubled); the compensation 24.2 s,
    the order row among it; past the largest float 7.9 s.
  - *The shard on the full grid* (`KRLIB_SEC_FULL=1`), its build included: 16 passed, the
    same warning, in 1,126.2 s, CPU 1,132.7 s, peak 3,441 MiB, load 1.92 to 3.18, C4 on the
    full splice grid's 251 rows 445.0 s.
  - *The module by default* (`pytest test_pension_savings_kr_sec.py -m "not cython"`): 382
    passed, 293 skipped and 13 deselected (the C step's 375, 293 and 13), in 362.1 s, CPU
    362.3 s, peak 3,274 MiB, load 2.06 to 2.00; and again, back to back with E's (below),
    the same counts in 343.4 s, CPU 343.4 s, peak 3,275 MiB, load 2.03 to 2.08. The
    slowest, on the second: the committed model's cold sweep 39.2 s; the splice's models
    23.7 s; the decodes 15.4 s; the moved tables 13.6 s; T6's regeneration 13.4 s; the
    label test 6.1 s and the module's teardown after it 7.3 s; the all-total 11.4 s; the
    C4 codes 10.8 s; the sums 10.6 s; the rework's new tests, the infinite loading and
    instalments 1.9 s, the Reference's and the floors' each below the 40th listed, 1.75 s.
  - *The module on the full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, `-m "not
    cython"`): 675 passed and 13 deselected (the C step's 668), in 1,108.8 s, CPU 1,108.3 s,
    peak 4,027 MiB, within the 4.5 GiB, load 3.09 to 2.10; `df -h /` 39 GB free before it.
  - *The module by default under pandas 3.1.2* (`ci/venv_pd31`: Python 3.13.18, pandas
    3.1.2, the exact parser): 381 passed, 294 skipped and 13 deselected, the one more skip
    the page test's, the venv holding no docutils, as at the C step, in 331.2 s, CPU 330.6
    s, peak 3,267 MiB, load 2.10 to 3.03: the law's edge and the float past it found by
    `_held_edge` with the parser at hand, each read as written, as §4's *Decided at the
    first CI run* asks.
  - *E's and the rework's modules by default, back to back* (finding 11):
    one slot each, queued together, the rework's taking the
    slot as E's left it: E's module with M19's cut (`7a5bd31`, the tree before the C
    step, `git archive` into `m20r/e_tree`), 343 passed and 292 skipped, in 315.1 s, CPU
    315.4 s, peak 3,255 MiB, load 2.28 to 2.12; and the rework's, 382 passed, 293 skipped
    and 13 deselected, in 343.4 s, CPU 343.4 s, peak 3,275 MiB, load 2.03 to 2.08, 28 s
    (9%) longer. The C step as landed (`1692de8`, `m20r/c_tree`), queued an hour after
    and run beside another agent's big run, took 398.5 s, CPU 398.9 s, peak 3,275 MiB,
    load 1.96 to 2.07, 375 passed, 293 skipped and 13 deselected, its tests the rework's
    own slower by up to half (the decodes 21.0 s against 15.4, the label test 19.8
    against 13.4, the moved tables 19.0 against 13.6): the hour moved it more than the
    step did, so it is no comparison, and the review's pair stands for the C step, E's
    328.1 s and the C step's 333.4 s back to back. The committed model's cold sweep halves, E's 60.2 s and the
    rework's 39.2 s, the vectors and codes reading faster in modelx, as the record says;
    the representation section spends it and more: the decodes 15.4 s, the moved tables
    13.6 s, the all-total 11.4 s, the sums 10.6 s with the order row, the C4 codes 10.8 s
    and the label test 6.1 s; E's slowest beside them, the every-state test 15.8 s
    (7.6 s here, its anniversaries the full grid's since the cut), the fingerprint 8.6 s,
    the core grid's reach 8.3 s. The module's own teardown, the committed model's release
    and the collector's unfreeze and collection, runs after its last test, 7.3 s here and
    8.6 s at E. So the C step leaves the run about as long as E's, 5 s longer in the
    review's pair, and the rework 28 s longer in this one, its new cases and the order
    row's twins among them, not 65 s shorter as the record's two runs, not back to
    back, read (E's 377.5 s and the C step's 312.8 s); and E's own is past KR6's five
    minutes at a load of 2.
  - *Python 3.11* (`m2/venv311`, 3.11.18, modelx 0.33.0), outside the slots, each under 2
    GB: the conventions' Pension cases with the floor scope tests,
    `test_model_conventions_kr.py -m "not cython" -k "Pension_KR or pension_s_twins or
    floor"`, 73 passed and 2 skipped (no notes-orientation companion cells), 60.8 s, peak
    1,880 MiB, the twins against S with no `TWIN_FLOORS` entry and the new scope test among
    them; `test_compiled_conventions_kr.py -m "not cython" -k "Pension_KR or pension or
    left_to_right"`, 10 passed, 23.0 s; the 3.11 step's two node ids, the guard's test
    passed and the sums' skipped after its seven assertions ("Python 3.11's sum() adds
    floats left to right, ...; the rest was held"), 15.1 s, peak 522 MiB; and the rework's
    light tests, the loading's and the instalments' infinite totals, the cap's, the floors'
    and the Reference's, 4 passed, 5.4 s.
  - *Python 3.13, the conventions*, outside the slots: `test_compiled_conventions_kr.py -m
    "not cython"` on the Pension cases and the 3.11 step's test, 10 passed, 22.6 s, peak
    1,325 MiB, and the step's test alone, 1 passed, its pin of 7 against the sums test's
    seven assertions before the guard; `test_model_conventions_kr.py -k floor`, 7 passed.
  - *The checks*, on the final tree, `2cb5190`: `gen_sec_points.py --check
    Pension_KR_SEC`, "the generated files are current", 5.6 s; `gen_sec_fingerprint.py
    --check Pension_KR_SEC`, "Pension_KR_SEC reproduces its fingerprint", 25.5 s of CPU,
    peak 1,508 MiB (each also passing on the earlier trees of the rework);
    `check_sec_harness.py`, exit 0, krlib's copy 149 statements compared, 77 and 96 set
    aside, its one allowed divergence `FINGERPRINT_RTOL`; `doccheck.py`, 625 pages, 0
    warnings or errors, 347.4 s, peak 1,803 MiB, load 2.0 to 3.0 (and on two trees before
    the page's last sentences, the same, 371.8 s and 317.8 s); `md_lint.py
    lifelib/libraries/krlib`, 0; the scaffolding's dry run, 0 files.
  - *Names*: no CSV changes (`git diff --stat 1692de8 -- '*.csv'`: none);
    `names_search.py` on the product's CSVs, no hits; and in the 761 lines the three
    commits add, the 94 terms of `sources.md` and §6.8 *Names*' 21, NFKC-folded and
    case-insensitive, short Latin tokens as whole words: no hit.
  - *Light runs*, outside the slots: the rework's tests by `-k` as each was written (the
    Reference's, the law's and the holiday's `UNREADABLE` and `TABLE_EDGES` cases, 7 passed
    and 2 skipped on the full grid; the spec and the sample, 2; the sums with the order
    row, 15.8 s; the loading's and the instalments' infinite totals, 2.0 s; the decodes,
    25.7 s; the zero divisors by default, 6; the all-total, 54.9 s alone; the floors', 0.9
    s), and the 80 cases the rework touches together, 80 passed and 72 skipped, the full
    grid's, 97.6 s, peak 722 MiB.

**Decisions asked, with recommendations.**
1. *The default run and the next cut* (finding 11; KR6: "a module past either records
   why, and what a cut would cost"). Back to back at a load of 2, E's module with M19's cut
   takes 315.4 s of CPU and the rework's 343.4 s (*Gate*), each past the five minutes. The
   next cut that keeps every kind of case is small: the label test by default on the first
   group of each source its cases come from, `NOT_ISSUED`'s 8 groups, `OVERFLOWS`' 3, the
   frame's own 6 and the shared extract that 9 cases of `NONFINITE_DOMAINS`, `NOT_ISSUED`
   and the frame's own read, 4 of its 18 model reads, about 4.5 s of its 6.1 s call (its
   7.3 s teardown being the module's, which the last test pays whatever it is), dropping
   by default the label check on 16 of its 28 cases, the full grid running them; and the
   decode test's month cells on the first decoded point of each S point, 8 of 14, about
   3.7 s of the 5.6 s they take, the other six repeating an earlier point's readings
   exactly, as measured, each one's change being to a column no month cell reads or to the
   point's own value (`m20r/cut/label_split.py`, `decode_months.py`, each timed outside pytest).
   Together about 8 s, which leaves the run past five minutes. No other cut keeps every kind: the rest is
   the fixtures every kind reads, the committed model's cold sweep 39.2 s, the splice's
   models 23.7 s, S's sweep and T6's regeneration, the module's teardown, and one case of
   each kind, the representation section's twins each its own. Recommended: take no cut,
   and record the run as KR6's departure, measured against E's back to back, the `sec_kr`
   job's comment giving both times; the two cuts named here are the next if a later step
   lengthens the module.
2. *The Reference refuses itself* (*Departures*): where it is not a finite whole number of
   years, 0 or more, as `future_horizon_mth` is, beyond the bound's refusal the
   coordinator asked for. Recommended: keep it; without it, in modelx, a NaN or −∞
   raises unnamed in the message's `int()` and +∞ holds no bound.
3. *Accepted cases in the compiled refusal test* (*Departures*): the law's edge and the
   bound written as 3.0, each call alike in both engines. Recommended: keep the form for
   any edge the refusals' neighbours must accept compiled.
4. *The plan's record* (*The record corrected*): the passages of §6.8's *Record — M20*
   listed above, the coordinator's edit, with the landed *Decided* 3 corrected at landing,
   and the three carried items added.
5. *The gate's runs on the snapshot*: every heavy run read `c63dd87`'s tree, the final
   `2cb5190` differing from it in comments, a docstring sentence and the page (*Gate*);
   `UNHELD`'s comment had named `read_last_mth`'s NaN, which no case sets compiled, and now
   names the holiday bound's values it holds. Recommended: take them as the gate.
6. *C6 still not made*: the load stayed at 2 or above through the rework too. Recommended:
   the bench driver at a quiet hour, as *Remains* has it, after the rework lands, since
   the rework's model files are those it times.
