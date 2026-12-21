### 6.4 Indemnity medical (실손의료보험) — `Medical_KR_SEC` (E: M, C: M)

*Today:* `t` is the policy month from issue, 0-based; `policy_year(t) = t // 12 + 1` and
`age(t) = x + t // 12` on 만나이; the frame runs `0 .. proj_len() − 1`, `proj_len() = 12 ×
min(reentry_cycles × reentry_period, max_cover_age − x)`: two five-year 재가입 cycles, 120 months,
on every shipped point (the age ceiling of 100 binds only from issue age 91). All ten points
are new business, projected from issue (first row `t = 0`, 120 rows each). S has no in-force
mechanism: no duration column, no `proj_start()`, `pols_if_init()` returns the literal 1.0
(line 632), and the table has neither a `pols_if_init` nor a `policy_id` column: it has
`label`. The contract is annual, and S computes every benefit and premium quantity once per
policy year `y` and spreads it evenly over the year's twelve months. Every limit resets at the
계약해당일 and is applied to the year's expected claim, so S carries **no benefit ledger**: all
of its memory is in the premium (technical notes, *State variables*) — the inverse of jplib's
Medical, whose 通算 ledgers carry benefit use across life under a level premium.

The only restatement S offers is a new point at the attained age on an anniversary, the
premium of the year as `P₀`. Restated at month 60, the anchor's remaining net cash flow per
policy in force is 289,714 against S's 104,187 from month 60. Its frame restarts at 120 months
where S has 60 left; its lapse table restarts at year 1, so the count 12 months on is 7.6% low;
the experience rating restarts, two years with no 무사고 share and the relativity deferred to
year 4 again; and the cost trend restarts at 1. At months 24 and 96 the same restatement gives
233,709 against 131,599 and 230,361 against 83,705.

A scratch E prototype (S read from a copy and rewritten in memory: 17 cells added, 27 of S's
120 rewritten) restated S's ten points at 28 months each, eleven column variants at eleven
months, and S's points under four sets of References at up to twelve months. Carrying the nine
columns below, it reproduced S from the restated month on 821 derived rows and 57 twins,
3,644,958 values, to 2.0e-13, every difference pandas' default parser on the opening columns:
read round-trip, all 878 rows match bit for bit. The 80 future rows match bit for bit, with
zeros before issue. Each column dropped still passes all ten of
S's checks. Dropped to its new-business value, the premium bases put the year under way's
premiums 8.7 to 57% low; the band mix takes the next year's 무사고 share from 0.5315 to 0;
the 무사고 share puts the year's premium 5.6% high; the prior claim, read on an anniversary
alone, moves the renewed premium 2.2 to 13.9%. And S rebuilds every one of the nine from the
issue premium and today's tables and References, so no splice can see any of them (K14).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: the start of month 0, after month `d − 1`'s renewal decline, so the year in
force entering month `d` is `policy_year(d − 1)`. Two cases follow from uklib's decided instant.
In case M, `d mod 12 ≠ 0`, the year under way began before the valuation month and the columns
hold it. In case A, `d mod 12 = 0` with `d > 0`, the renewal into `y₀ = d/12 + 1` is the
projection's first event, made at today's References, and the columns hold the year just ended.
- `prem_ge_base_init` and `prem_np_base_init`, a state S carries (a) and history (b): S's
  `prem_ge_base(y)` and `prem_np_base(y)` at `y = policy_year(d − 1)`, the two priced units'
  기준보험료 a month, KRW, 0 for the rider without it. The premium is a recursion in `y`,
  `base(y) = base(y − 1)(1 + a)(1 + b(y))`, the corridor applying to the age-adjusted prior
  premium, based at issue on `premium × (1 − np_share)` and `premium × np_share`. S rebuilds
  it from the issue premium at today's `age_load`, `med_trend_*`, `trend_mult` and
  `renewal_corridor`. Read on every in-force row: in case M as the year under way's bases and
  the next renewal's prior premium, in case A as the prior premium the renewal at `t = 0`
  re-rates, and by `check_renewal_corridor_resid` there.
- `band_share_1_init` to `band_share_5_init`, history (b): S's `band_share(y, b)` at the same
  `y`, the 요율 상대도 band mix in force, summing to 1. S derives it from the prior year's rated
  claim against today's `claim_shape_table.csv`, thresholds and `reld_exempt_share`. Case M
  reads all five, for the year under way's relativity, `result_prem()` and that year's
  checks; both cases read band 1, through the next 무사고 share,
  `noclaim_share(y) = band_share(y − 1, 1) × band_share(y, 1)`. The mix is 0/1/0/0/0 in the
  first policy year, where S has no prior year.
- `noclaim_share_init`, history (b): S's `noclaim_share(y)`, the share on the 10% 무사고
  discount, read in case M by the year under way's office premium; 0 before year 3 and without
  `noclaim_on`.
- `claims_np_rated_init`, history (b): S's `claims_np_rated_pp(y)`, the rated 비급여 claim per
  policy of the year in force entering month 0. Case A reads it, and case A alone: it is the
  year just ended, and the band mix of the renewal at `t = 0` is drawn from it, where S reads
  `claims_np_rated_pp(y₀ − 1)`, a year closed before the valuation date. In case M the year
  under way's claim is S's expectation from the tables (d).
- Not in the prototype, and recommended: `prem_gross_mth_init`, the office premium a month of
  the year under way, read in case M for its months. The prototype recomputes it from the
  carried bases, mix and 무사고 share at today's References, which reproduces S at S's
  References but reprices a year already fixed at its renewal when one moves at the valuation
  date: `noclaim_disc` 0.05 puts it 2.8% high on three rows; `reld_disc_cap` 0.10 or `reld_r5`
  3.0, 0.17% low on the anchor at 66 and 0.75% on point 10 at 66; a threshold, 0.
- No companion (c). The five bands are the contract's, so the mix is five columns. There is no
  cohort vector and no ledger. The brief's expected "limits used within the current year" are
  not S's state: S spreads each year's limited claim evenly, so a mid-year row where the limits
  bind reproduces S without them. The heavy variant 103, restated at 6, 47, 61 and 100, binds
  the top-up, the visit count, both act counters, the 10-act gate and the three sub-limits, and
  matches S bit for bit. An extract's year-to-date usage could enter only through a formula S
  lacks: on S's own states, `min(remaining expectation, L − used)` with `used` the months gone
  times the limited annual claim over 12 gives S's claim exactly.
- No share of the issued cohort: S has no selective lapse. The band and 무사고 shares are per
  policy in force, and T4 leaves them alone.
- Derivable (d): the policy year, the attained age and its utilisation band; the cost trend on
  S's clock (but see D7 below); `reld_active(y)`; the claim of the year under way; every limit;
  the 재가입, a no-op at 60 that only fixes the horizon from issue; `premium` and `np_share`,
  which S reads in year 1 alone; and commission, a level rate on every premium, with no
  acquisition charge at `t = 0` and nothing to claw back.

Over 2,499 states S reaches (the ten points and the eleven variants, every month 1 to 119), the
band shares sum to exactly 1.0, the 무사고 share never exceeds band 1, it is 0 before year 3,
the year-1 mix is 0/1/0/0/0, the rider's base is 0 exactly without the rider, and band 1 is
0.729012 from year 2 on every point with the rider (0.0 in year 1).

The K14 test reads the columns from S run at a 15% 비급여 trend, a 3% 급여 trend and a 6% age
loading, and projects them at the shipped References, where a model rebuilding them would give
S. On the anchor at 66 the bases are 21.3% and 49.9% above, bands 4 and 5 hold 0.008 and 0.010
against 0.015 and 0.003, and the year's premium is 25,537.61 against 18,059.36. The remaining
premiums are 41.8% higher, and the remaining net cash flow 362,871 against 74,541. At 30 the
year's premium is 14.1% high, and on the anniversary at 48 the premium renewed at `t = 0`
22.96% high (20,198.41 against 16,426.46). Every check passes on each.

*E — rebase* (R1a): 25 sites in 20 cells.
- *The clock:* `t // 12` in `policy_year(t)` and `age(t)`; and `renewal_decline(t)`'s
  `(t + 1) % 12`, which in S fires at `t = −1` (0.01 on point 1).
- *The frame:* `proj_len()`, `12 × int(years)` from issue, which becomes `end_mth() −
  duration_mth_init()`; `pols_if`'s `t < 0 or t >= proj_len()`; `pols_if_at(t, "AFT_DECR")`'s
  `t >= proj_len() − 1`; and `pols_maturity`'s `t != proj_len() − 1`.
- *The count's base:* `pols_if`'s `t == 0`, and its chain through `AFT_DECR`, `BEF_RENEWAL`,
  `BEF_SUSPEND` and `BEF_LAPSE`, five cells a month, which becomes `BEF_NB`, one cell a month.
- *The counts:* `check_pols_roll_fwd_resid` reads `pols_if(t + 1)`, which would hold month
  `t + 1`'s new business; it reads `pols_if_at(t + 1, BEF_NB)` instead.
- *The year-keyed bases and look-backs* (8 sites in 5 cells): `y <= 1` in `prem_ge_base` and
  `prem_np_base`, based at the year on the books from the column instead, and re-rated there in
  case A. In `band_share`, `y <= 1` and `claims_np_rated_pp(y − 1)`; `noclaim_share`'s
  `band_share(y − 1, 1)`; and in `check_renewal_corridor_resid`, `y <= 1` and its two
  `prem_*_base(y − 1)`, which in case M is a renewal made before the books, residual 0.
- *The ranges from policy year 1* (7 cells): the six per-year checks and `result_prem()`, from
  `policy_year(t_entry())`.
- If D7 moves the cost trend (below): `y − 1` in `trend_ge` and `trend_np`, 2 more.

The four `range(proj_len())` loops stand, and so do `util_band(y)`'s `x + y − 1`,
`reld_active(y)`'s `y >= reld_start_year` and `noclaim_share`'s `y < 3`, all contractual, on
the policy clock. There is no acquisition charge, no initial commission and no expense
inflation, so nothing is charged on `t == 0`.

Before issue, `is_active(t)` guards four cells: `mort_rate`, `lapse_rate`, `premiums` and
`claims`. At policy months −1 and −13, six of S's cells raise on point 1 (`lapse_rate`'s
`KeyError` at policy year 0 and its readers), and four return non-zero at −1 (`age`,
`mort_rate` at 39, `mort_rate_mth`, `renewal_decline`), five at −13 (`policy_year` too). On
point 3, issued at age 0, fourteen raise, among them `mort_rate` at age −1. `premiums(t)` and
`claims(t)` read the year-0 premium and utilisation band, silently at issue age 40 and by
`KeyError` at 0.

*E — inputs, counts and caps.*
- *D7.* There is no expense inflation (expenses and commission are rates on premium, claim
  handling a rate on claims) and no interest, FX or index path. The one economic input is the
  medical cost trend, `trend_ge(y) = (1 + med_trend_ge × trend_mult)^(y − 1)` and `trend_np(y)`.
  S reads it on the policy clock from each contract's first year, its tables being "the anchor
  cell's first-year level", so a block of mixed vintages sits at different cost levels on one
  date. On the valuation clock, with the step kept at the policy anniversary and the exponent
  counting anniversaries from the valuation date, `y − policy_year(t_entry())`, a restated row
  departs from S by design. The anchor's remaining claims fall 4.7% at `d = 13` and 21.4% at
  66; point 8's 5.0 to 34.8%; and point 10's (trend × 4.5) 20.4 to 82.9%. Premiums move by
  0.02 to 5.5% through the band migration alone, and every check passes. With both trends at 0
  in both models, the valuation clock reproduces S on 120 rows, 522,726 values, to 4.4e-14.
  Future rows match S at the shipped trend on either clock (80 rows, bit for bit), each one's
  first year being at the tables' level. The trend also sets each renewal's re-rate,
  `b = clip(g k, ±corridor)`: a rate, on the policy clock, that neutralising `g` in T2 sets to 0
  (§ *For the orchestrator*).
- `reld_start_year`, 4, is a calendar date that S writes as a policy year: the relativity
  commenced 2024-07-01, year 4 of a 2021 issue. It stays a Reference on the policy clock, and
  the page says to set it to 1 for a valuation after 2024-07-01 (year 1's mix is all 2단계, so
  1 and 2 agree).
- The 본인부담상한제 table is the 2026 scale, held flat in every year, on either clock.
- On the policy clock: mortality (attained 만나이, flat from 110), lapse (policy year, flat from
  10), utilisation (sex, five-year band, flat from 85), severity and the claim shape (static,
  the shape rescaled each year), the corridor and age loading (at each renewal), the horizon
  from issue, and the 무사고 two-year lookback.
- *Counts.* S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE`, `BEF_SUSPEND`, `BEF_RENEWAL` and
  `AFT_DECR` (mortality, lapse, 중지, then the renewal decline at the end of the twelfth month),
  plus `BEF_NB`. Nothing but the count reads `pols_new_biz`. At 10⁶ policies the roll-forward
  residual reaches 1.49e-10 against `roll_fwd_tol` 1e-10, failing on all 15 rows tried (1.6e-8
  at 10⁸, 2.6e-6 at 10¹⁰), so SEC scales it by `max(policy_count(), 1)`. `check_net_cf`'s
  residual is exactly 0 at every count, since it recomputes `net_cf`'s own expression.
- *Caps.* S writes no `min(1.0, q)` anywhere, and mortality, lapse and 중지 are uncapped: `q` =
  1.2 at M 41, a lapse rate of 1.2 in year 2, or `suspend_rate` 1.5 make the counts complex,
  with all ten checks True. `renewal_decline_rate` 1.5 takes the count below 0, and −0.5 above
  1, with every check True. SEC refuses each rate outside [0, 1]. The terminal `q` of 1 (age
  110) lies past `max_cover_age`.
- *Bound first in projection cells,* floors and clamps that keep S's order (§4's M0 note), SEC
  refusing their non-finite inputs:
  - `claims_ge_in_pp`'s `max(0.0, retained − cap_inpatient_retain)` (line 1066); NaN loses the
    top-up, 9.4% on the heavy variant;
  - `paid_out_per_visit`'s `max(floor, retain × cost)` and `max(0.0, cost − ded)` (1084–1085);
    a NaN `ded_clinic` pays nothing at the clinic tier, net 18.5% better, and `ded_np_out`,
    16.7%;
  - `paid_per_act`'s two (1223), and `acts_physio_eff`'s `max(0.0, a − physio_gate_acts)` (1245);
  - the corridor clamp `max(−c, min(c, g k))` in `basis_incr_ge` and `basis_incr_np`
    (1607–1608, 1620–1621): a blank `trend_mult` reads as `b = 0.25` while the claims go NaN.
- *Value first already,* a NaN bound read as no bound, with every check passing:
  - the per-visit cap (1085): a blank `visit_cap`, net 74.3% worse;
  - the two aggregates' split (1119–1120, 1196–1197): a blank `annual_limit`, no limit;
  - the room cap (1144): a blank `los_days`, no cap;
  - the visit count (1155), the act counters (1180, 1243, 1257) and the gate's `min` (1244);
  - the three sub-limits (1275, 1287, 1299): NaN, net 6.9 to 18.7% worse on the heavy
    variant;
  - `reld_one`'s floor (1543): a NaN `reld_disc_cap` loses the cap.
- *Residuals:* 18 `max(0.0, …)` terms in 7 residual cells, bound first (1838, 1855, 1879, 1903,
  1907, 1932–1947, 1969, 1989). A NaN term reads 0, and four checks compare `resid <= tol` with
  no `abs`. SEC writes them value first.
- *Flags.* Five `bool(int(model_point()[…]))` (`np_rider`, `three_np`, `nhi_covered`, `reld_on`,
  `noclaim_on`). A blank raises an unnamed `ValueError`, not jplib's True, and text "0" reads
  False. But 0.5 reads False (`reld_on` 0.5 moves net 3.9%), 2 and −1 read True, and "yes"
  raises. `three_np` and `reld_on` already require the rider. `int()` truncates an issue age of
  40.9 to 40, and an `oop_decile` of 0 or 11 raises an unnamed `KeyError`.

*Splice months:*
- 1 and 6, year 1: the mix all 2단계, the bases the issue split.
- 11 to 13, the first renewal: the decline at `t = 0`, the renewal at `t = 0` (case A, the
  prior claim read), and the mix as a column.
- 23 to 25: the renewal into year 3, the first 무사고 year, read at 24 from band 1 of year 2.
- 35 to 37: the relativity's commencement in year 4, live at `t = 0` at 36.
- 47 to 49: the discount cap first binds on the anchor in year 5 (`reld_one` 0.95 against
  0.9465).
- 59 to 61: the first 재가입, a no-op, and the utilisation band's step at age +5 on every
  shipped point.
- 66 and 71/72: mid-year and the year-7 renewal, bands 4 and 5 occupied.
- 84, 95/96, 107/108, 113 and 118.
- 119: a frame of one month, maturity at `t = 0`.

Measured on all ten points: 280 rows, bit for bit read round-trip.

Variants, changing S's columns only: 101 `annual_limit` 30,000 (both aggregates); 102
`visit_cap` 20,000; 103 point 10 at `util_mult` 1,000 (outside NHI: the top-up, the 100-visit
cap, both 50-act counters, the gate, the three sub-limits, `reld_solved` below 0); 104 the same
at 2,000 with a ₩10,000,000 limit; 105 `trend_mult` −4 (the corridor's lower clip); 106 the
anchor with `suspend_rate` 0.03 (중지 with the loop on); 107 and 108 the relativity without the
무사고 discount and the reverse; 109 and 110 the truncation deep (point 8 at 40, point 3 at
300); 111 a female issued at 65 with the rider. 121 rows, to 4.0e-14, and bit for bit read
round-trip.

Reference variants, in both models: `reld_start_year` 2, a decline of 0.05 and an age loading
of 0.10; the discount cap at 0, the corridor at 0.05 and the 비급여 trend at 0.15 (the clip from
year 2 on every point); `max_cover_age` 45 (the frame ending at the age ceiling, the six points
under 45); and the 급여 trend at 0.30 and the 비급여 at −0.30, both clips, with
`reld_exempt_share` 0.5. 420 rows, to 2.0e-13, and bit for bit read round-trip. The shipped points alone reach neither the
aggregates, the top-up, the counters, the gate nor the sub-limits, nor the corridor's lower or
급여 clip, nor the age ceiling. On the shipped tables nothing reaches `shape_rel`'s `m <= 0` (it
needs a claim-shape table of zero amounts) or `reld_solved`'s `w1 <= 0` (bucket 0's amount is
0, so band 1 is never empty), and no cell calls `band_relativity(1)`, whose raise stands
unreached. `oop_trunc`'s `c <= 0` needs `util_mult` 0.

*C:*
- *Arrays.*
  - The mortality table as `[sex, age]`, padded from age 0, its terminal age per sex an int
    vector (S reads `index.max()` on every call).
  - The lapse rates as `[policy_year]`, padded at 0, the last year an int cell.
  - The seven utilisation columns as `[sex, band]` with `band = age_start / 5` (18 bands), the
    top band an int cell.
  - Severity as `[stream, point]` costs and probabilities, eight streams of three to five points,
    NaN-padded, with a point count per stream.
  - The claim shape as `[bucket]`, ten amounts and shares; the 본인부담상한액 as `[decile]`,
    padded at 0.
  - The model point columns as vectors by `idx`, the nine (or ten) opening columns among them.
- *Decodes:* `sex` to a code; the five flags to int64 0/1, a blank or another value refused
  where S raises or reads it otherwise; `issue_age` and `oop_decile` to int64, refused when not
  whole. `label` stays a label that no formula reads.
- *Codes:* timings `BEF_NB` 0 to `AFT_DECR` 5; kinds `GE_IN` 0, `GE_OUT` 1, `NP_IN` 2, `NP_OUT` 3,
  `NP_THREE` 4 and `ALL` 5, the total; bands 1 to 5. One inner width, 6, serves `(t, timing)`,
  `(t, kind)`, `(y, kind)` and `(y, b)`. The severity streams take codes 0 to 7 inside `Data`'s
  arrays.
- *Sums.*
  - The claims total: five kinds non-zero in 960 of the 1,200 committed months (four in 120,
    on point 6; two in 120, on point 5). A left-to-right total differs from S's `sum` in 329,
    and 674 of 2,520 with the variants, so it is a Neumaier loop, which matches `sum` in every
    month. `claims_ann_pp(y)`'s total differs left to right in 29 of 100 point-years.
  - `reld_surcharge(y)`: up to four non-zero terms (four in 13 point-years, three in 46);
    left to right differs in 10.
  - `sev_mean`: three to five terms, equal left to right on all eight shipped streams, but S's
    `sum` compensates.
  - The band shares, equal left to right on all 310 point-years.
  - `shape_mean()` is pandas' `(share × amount).sum()`, numpy's pairwise order over ten terms.
    It equals left to right on the shipped table, and differs on 658 of 2,000 random ten-term
    tables, so it is computed in `Data` in pandas' order and held by `float.hex` where the
    orders part.
  - On Python 3.11, S's `sum` adds left to right: the 329 months are where its twins part.
  - `ge_limit_factor` and `np_limit_factor` divide `min(s × raw, L) + min((1 − s) × raw, L)` by
    `raw`, and round to 1 − 2⁻⁵³ (or 2⁻⁵²) in 24 of the 100 shipped point-years where nothing
    binds (14 on the 급여 factor, 10 on the 비급여). That is S's arithmetic, which C keeps in
    order.
- *Python left in projection cells:*
  - pandas on every call: `model_point()` and its 16 accessors, `mort_rate` (two reads),
    `lapse_rate` (two), `util_band`, `util_value`, `sev_points`, `oop_ceiling`, `shape_buckets`,
    `shape_share`, `shape_rel` and `shape_mean`;
  - generators in `sev_mean`, `claims_ann_pp(y, None)`, `claims(t, None)` and `reld_surcharge`,
    and in two compiled residuals, `check_claim_shape_resid` (three sums) and
    `check_band_shares_resid` (two);
  - lists returned by `sev_points` and `shape_buckets`, and the text returned by `sex()`;
  - text parameters: `util_value(y, column)`, `sev_points`, `sev_mean`, `paid_out_per_visit` and
    `paid_per_act` (the stream), `claims` and `claims_ann_pp` (the kind, its `kind=None`
    default a keyword), and `pols_if_at` (the timing);
  - float parameters (R14): `paid_out_per_visit(stream, floor, retain, trend)`,
    `paid_per_act(stream, trend)` and `band_of(amount)`. They become y-keyed cells (the clinic,
    hospital and 비급여 per-visit payments and the three per-act payments, which
    `check_annual_limits_resid` reads at the same arguments) and a loop inside `band_share`;
    `util_value` is inlined into its seven readers;
  - `float("inf")` in `oop_ceiling()`, text in a formula: the branch moves into `oop_trunc` on
    `nhi_covered()`.

  There is no `math` and no `round`. `proj_len()` takes `int()` of the horizon in years,
  which truncates 2.5 cycles to 144 months. Four int References are classed by M2's rule:
  `reentry_cycles`, `reentry_period` and `max_cover_age` set the frame, and `reld_start_year`
  is compared with `y`; each is refused unless whole. Powers: `**(1/12)` three times, and the
  trend's integer exponent, which M22's form guards.
- *Caches and bounds.*
  - The contract issues at 0 to 65 (`product-spec.md` [std] (3)) and covers to 보험나이 100.
    S's stated horizon is two cycles from issue.
  - At that horizon, `t` is 120 + 120 + 2 = 242 (the roll-forward's `t + 1` at C4's month
    after), `y` 1 to 10 (size 11), and every 2-D cache 6 wide.
  - If `reentry_cycles` and `reentry_period` stay parameters bounded only by the cover,
    `max_cover_age` held to the contract's 100: 1,200 months from issue at 0, `t` 1,322, `y`
    101. S lengthens the frame without a word (`reentry_cycles` 20: 720 months on the anchor,
    every check True) and truncates 2.5 cycles to 144 months, so SEC refuses either Reference
    unless whole and at least 1, and the product past the bound.
  - S enforces nothing:
    - issue age (95 projects 60 months; 100 and 101 an empty frame with every check True);
    - the menu ceilings, `annual_limit` and `visit_cap` (0 or −1 accepted: net 795% better at
      −1);
    - `oop_decile` 1 to 10, `np_share` (1.5 accepted, +325%; 0 with the rider, the rider's
      premium 0, −217%; 0.6 without it, 60% of the premium vanishing, −154%);
    - `premium` at or below 0, `clinic_share` outside [0, 1], `max_cover_age` below an issue
      age (empty frames), and the thresholds' order.
  - `proj_len()` refuses each through lower-case References (`issue_age_min` 0,
    `issue_age_max` 65, `max_cover_age_max` 100), and `Data` holds the menu ceilings and the
    shares to their domains.
- *The stack.*
  - S's count runs five cells a month: cold `net_cf(119)` runs 600 deep on every point, and
    6,000 at a 1,200-month cover.
  - The prototype runs one cell a month: 126 at the stated horizon, now or 120 months on, and
    1,206 at 1,200 months, `T − t_entry + 7`. At about 240 bytes a level that is 30 KiB, or
    283 KiB, under 1 MiB by 3.6×, so nothing is blocked by policy year.
  - The premium chain runs one cell a year, ten deep.
- *Never reached* on the shipped points: the branches the variants above add. `max_cover_age`
  binds only on the variant.

*S's own defects met:* each on S alone, on point 1 or on the heavy variant (point 10 at
`util_mult` 1,000), against its shipped net cash flow.
- `Data` validates nothing, and no bound of the product is enforced (*Caches and bounds*).
- A blank or NaN bound reads as no bound, every check passing:
  - `visit_cap` (−74.3%), `annual_limit`, `room_cap_day`, `los_days`, the three sub-limits,
    `act_limit_three`, `visit_limit_np`, `physio_gate_acts` and `max_cover_age`;
  - a NaN `cap_inpatient_retain` drops the top-up, and a NaN deductible pays nothing
    (`ded_clinic` −18.5%, `ded_np_out` −16.7%);
  - a NaN `band_thr_3` puts every claimant in band 5 (+147.9%), and a NaN `reld_start_year`
    keeps the relativity off.
- Rates past 1 give complex counts (`q`, lapse, 중지) or negative ones (the renewal decline),
  with every check True.
- Severity probabilities summing to 0.95 (+16.3%), a negative severity cost (+32.6%) and a
  negative 본인부담상한액 (−33.7% on point 8) pass every check. A lapse table with a gap, or a
  decile off the table, raises an unnamed `KeyError`.
- Four checks cannot see a NaN residual (bound-first `max(0.0, …)` and `<= tol` with no `abs`).
  Several of `check_annual_limits_resid`'s terms compare a `min` with its own bound and cannot
  fail on finite inputs; nor can `check_net_cf`, which recomputes `net_cf`'s expression. Each
  "proves wiring", as its docstring says.
- `check_pols_roll_fwd`'s absolute 1e-10 fails at 10⁶ policies, a count S never sets.
- `reld_solved` falls below 0 on heavy users (−0.045 on variant 103), the pool exceeding 1; the
  5% cap absorbs it.
- The limit factors round 1 − 2⁻⁵³ where nothing binds.

Two are S's arithmetic on inputs it accepts, kept in both models and recorded: the limit
factors' rounding, which T1 holds to S's bits on the twins, and `reld_solved` below 0, which
the cap absorbs. `check_net_cf` and the wiring terms stay as S writes them, and SEC scales
the roll-forward's tolerance. Every other is a state S should never reach, refused in SEC alone.

*Names:* none. Seven CSVs, 1,740 cells and headers, NFKC-normalised and casefolded, against 60
terms. These are the carriers, brands, products, document codes, file stems and URL host labels
`sources.md` cites, in Hangul and Latin: 삼성화재(해상보험주식회사) and Samsung Fire & Marine,
다이렉트 and 애니카/anycar, DB손해보험(주식회사) and 동부, 메리츠화재, 프로미라이프, the product
titles 실손의료비보험(2605.1), (1307.1) and 2101, `realloss`, `samsungfire`, `anycardirect`,
`idbins` and `bizxpress`, and romanisations. A probe file with ＳＡＭＳＵＮＧ in full-width and
`realloss_sum` was caught. The `provenance` cells cite [R#], [S#], [REG-R#] and [std] alone,
and name no company or product.

*S tests:* the module pins no CSV set, and its 144 tests pass with `model_point_table_sec.csv`
beside the model. But its `_swapped` helper writes six temporary CSVs beside the shipped model
in five tests (lines 1261, 1269, 1379, 1577, 1993, 2097), which a concurrent or interrupted run
leaves for the conventions to find: they move to a temporary copy. Two of krlib's conventions
fail once the SEC table is there, and a third concerns it:
- `test_every_csv_beside_the_model_is_actually_read`;
- `test_every_assumption_csv_carries_provenance`, which exempts `model_point_table.csv` alone.
  The SEC table has no `provenance` column, since the S table has none for the generator to
  extend;
- `test_provenance_cells_carry_a_citation_tag`, which would apply to any `provenance` column
  given to it.

Two failed measured, the third skips a file without the column. A generated `*_sec.csv` needs
either the exemption by name (the SEC table is a model point table, configuration) or a
`provenance` column whose every cell begins with a tag, such as `[std]`. At registration, the
`_S`-suffix test and, at EC, the `point_id`-parameter test assume S alone, as jplib's did before
J5's port, and `INPUT_FILES` needs an SEC entry.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx 0.33.0,
pandas 3.0.5, numpy 2.5.3, beside other analysts' runs: the 1-minute load was 1.0 to 1.2 for
S's timing and 3 to 9.3 later.

- *S's run.*
  - The read takes 0.236 s.
  - The ten points through `result_cf`, `result_pols`, `result_prem` and the ten checks take
    0.789 s: 1,200 rows, no NaN, every check True. Each point has 120 rows from `t = 0`, ten
    `result_prem()` rows and 4,388 to 4,589 cache entries (45,620 in all). Script 1.6 s wall,
    peak 147 MiB.
  - The S module: 144 passed in 2.26 s (peak 164 MiB). krlib's conventions for Medical: 29
    passed and 1 skipped in 1.39 s.
- *Cold depths,* by modelx's stack trace, each call on a model just read.
  - S's cold `net_cf(119)` runs 600 deep on all ten points, `5T + 5`: the count's chain runs
    five cells a month (`pols_if`, then `pols_if_at` at `AFT_DECR`, `BEF_RENEWAL`,
    `BEF_SUSPEND` and `BEF_LAPSE`).
  - S's other heads: `pols_if(119)` 598; `check_pols_roll_fwd_resid(119)` 599; `prem_ge_base(10)`
    and `prem_np_base(10)` 11, one cell a year; `prem_gross_mth(10)` 12; `noclaim_share(10)` 9;
    `claims_ann_pp(10)` 7; an ascending `result_cf()` 12; `check_renewal_corridor()` 5.
  - At a 1,200-month cover (`reentry_cycles` 20, issue age 0), S's cold `net_cf` runs 6,000.
  - The prototype's `BEF_NB` forms the count from its own value a month back plus that month's
    new business: one cell a month. A cold `net_cf(T)` runs `T − t_entry + 7`: 126 on the twins
    and on future rows issued 1 or 120 months on, 125 in force at 1, 67 at 59, and 1,206 at the
    1,200-month cover issued now or 120 months on. The roll-forward residual runs one more, and
    `pols_if` one less. As first written, with `BEF_NB` reading `BEF_DECR`, it ran two cells a
    month, 244.
- *Restatement,* read with pandas' default parser, as `Data` reads; the bit-for-bit figures
  read the opening columns round-trip:

  | Set | Rows | Values | Largest relative difference | Time, peak |
  |---|---|---|---|---|
  | shipped, 28 months each | 280 + 10 twins | 1,111,520 | 6.5e-14 (`net_cf` near 0, parser); 0 read round-trip | 29 s, 1.29 GiB |
  | column variants 101 to 111, 11 months each | 121 + 11 | 591,311 | 4.0e-14; 0 read round-trip | 22 s, 0.76 GiB |
  | `reld_start_year` 2, decline 0.05, age load 0.10 | 120 + 10 | 572,457 | 1.9e-14; 0 | 18 s |
  | discount cap 0, corridor 0.05, 비급여 trend 0.15 | 120 + 10 | 572,457 | 2.0e-13; 0 | 28 s |
  | `max_cover_age` 45, six points | 60 + 6 | 224,798 | 4.0e-14; 0 | 11 s |
  | 급여 trend 0.30, 비급여 −0.30, exempt share 0.5 | 120 + 10 | 572,415 | 2.1e-14; 0 | 21 s |
  | future rows, `k` in 1, 11, 12, 13, 24, 60, 119, 120 | 80 | 557,424 | 0 | 34 s, 0.83 GiB |
  | trends 0, valuation clock | 110 + 10 | 522,726 | 4.4e-14 | 38 s |

  Every check is True on every row. With `max_cover_age` 45, S gives points 4, 7, 8 and 9
  frames of −240, −60, 0 and −120 months, empty, every check True; the prototype refuses
  them.
- *Each column dropped,* to its new-business value. Remaining frame against the full state,
  and the year under way's premium:

  | Dropped | Rows | Effect |
  |---|---|---|
  | premium bases, to the issue split | 12 | the year's premium 8.7% (anchor at 13) to 53.0% (at 100) low, 57.2% on point 10 at 60; net 96 to 801% lower; point 8's loss 2.8 to 4.1% larger |
  | band mix, to all 2단계 | 12 | case M: next year's 무사고 share 0.5315 → 0, premiums +0.41 to +3.2%; at 66 and 100 the year's premium 0.17 and 0.68% low; case A: the year's premium +5.6% |
  | 무사고 share, to 0 | 12 | case M from year 3: the year's premium +5.6%; case A: not read |
  | prior claim, to 0 | 12 | case A: the renewed premium 2.2 to 13.9% low (point 8 at 48), next year's 무사고 share 0.5315 → 0.729; case M: not read |

  Every check passes on every row, as it does with the K14 history above and the D7 clock.
- *K14:* as in the opening state. The history was read from S at a 15% 비급여 trend, a 3% 급여
  trend and a 6% age loading, on seven rows (the anchor at 30, 48, 66 and 100; points 8, 10 and
  2 at 66, 66 and 61). The bases ran 8.0 to 91.1% above, and the year's premium 14.1 to 77.0%.
- *D7:* the shipped trend on the valuation clock (exponent `y − policy_year(t_entry())`),
  against S, on the remaining frame:
  - the anchor's claims −4.66% (`d` 13), −17.51% (48), −21.44% (66) and −31.89% (100), its
    premiums −0.02 to −0.43%;
  - point 8's claims −5.02 to −34.80%, its premiums −0.70 to −5.48%;
  - point 10's claims −20.43 to −82.88%.
- *T4:* `policy_count` times 2.5 changes no check. At 10⁶, 10⁸ and 10¹⁰ the roll-forward
  residual reaches 1.49e-10, 1.64e-8 and 2.61e-6 against 1e-10, failing on all 15 rows; the
  net residual stays 0.
- *Sums,* as under *C*.
- *S's defects:* 86 faulted runs (blank and out-of-range cells, NaN References, faulted
  tables), on point 1 and on variant 103, about two minutes in all.
- *Names:* 0 hits; the probe's three hits found.
- *Conventions with the SEC table beside the model:* the S module 144 passed; the conventions
  two failed, 27 passed and 1 skipped.

#### For the orchestrator (not for the plan)

- **The analogue.** Copy jplib's `Medical_JP_SEC` for its shape: the scalar opening state with
  no companion, the recipe and the tests in the settled forms. But the state is Term_JP_SEC's
  and CI_UK_SEC's: a premium fixed at a renewal (Term_JP's `premium_mth_pp_init`) and a review
  made at the valuation date (CI_UK's *anniversary at the valuation date*). There is no ledger
  to copy: every limit resets annually and S applies it to the year's expectation. Departures
  from jplib's Medical:
  - no selective lapse, so no `lapse_cum` and no `cohort_frac`;
  - the claims total over five kinds, a Neumaier loop;
  - float- and text-keyed engines to inline at C (`paid_out_per_visit`, `paid_per_act`,
    `band_of`, `util_value`);
  - the D7 question on the medical trend, which jplib never had;
  - a two-case instant: mid-year, the year under way's columns; on an anniversary, the year
    just ended's, the renewal at `t = 0`.
- **A proposed SecSpec** (`kr_sec_support.py`), `twin="Medical_KR_S"`.
  - Default `column_map` once M0 adds `pols_if_init`; `duration_of` the default.
  - Derived, each with its reason:
    - `(1, 6)`, year 1 mid-year: mix 2단계, issue bases;
    - `(1, 12)`, the first renewal at `t = 0`, reading the year-1 bases and `C(1)`;
    - `(1, 30)`, the first 무사고 year mid-year, `nc` a column;
    - `(1, 36)`, the relativity live at `t = 0`, `nc(4)` from band 1 of year 3;
    - `(1, 47)`, the decline at `t = 0`, the discount cap binding from `t = 1`;
    - `(1, 60)`, the 재가입 and the band step at `t = 0`;
    - `(1, 66)`, mid-year 6: bands 4 and 5 held, the cap binding in the year under way;
    - `(1, 119)`, a one-month frame, maturity at `t = 0`;
    - `(8, 30)`, the truncation binding;
    - `(10, 61)`, the rider's corridor clip at every renewal;
    - `(9, 13)`, 중지 with the loop off;
    - `(5, 24)`, 급여-only on an anniversary: rider base 0, mix all 1단계;
    - `(6, 48)`, 3대비급여 not held, on an anniversary;
    - `(7, 72)`, the lower limit rung on an anniversary;
    - `(3, 60)`, issue age 0 at the band step;
    - `(4, 100)`, issue age 65, late.
  - Future: `(1, 13)`, more than a year on and off an anniversary; `(10, 120)`, the longest
    frame, 240 months.
  - `derived_refs`: `(1, 66)` and `(1, 48)` under `{"med_trend_np": 0.15, "med_trend_ge": 0.03,
    "age_load": 0.06}`. These are the K14 rows, whose bases and mix no shipped-References row
    holds, so C2 freezes the carried premium path, case M and case A.
  - State columns: `prem_ge_base_init`, `prem_np_base_init`, `band_share_1_init` to
    `band_share_5_init`, `noclaim_share_init`, `claims_np_rated_init`, and (recommended)
    `prem_gross_mth_init`, each from S at `policy_year(d − 1)`.
  - `twin_state`: the issue values, read by no twin. No companions.
  - `exempt`: `result_pols` if SEC adds `pols_new_biz` there. At EC, with their reasons:
    `sev_points` and `shape_buckets` (lists), `util_value` (text column, inlined), and
    `paid_out_per_visit`, `paid_per_act` and `band_of` (float parameters, inlined or kept as
    engine cells).
  - `twin_arg_map` at EC: `claims(t, None)` and `claims_ann_pp(y, None)` to `ALL`.
  - `c4_also`: every timing and kind at every month `0 .. proj_len()`.
  - T2 neutralises the trends if D7 moves them (below), and the variant tables of
    *Splice months* stay temporary.
- **M0 item 0, this product.**
  - The count: a `pols_if_init` column, 1.0 on every point, read by `pols_if_init()` (line 632
    returns the literal).
  - A `policy_id` column: the only krlib table without one. The harness's `build_sec_table`
    refuses an S table without it. A generic key such as `MED-KR-0001` names no company.
  - Caps: none to move. S has no `min(1.0, q)`; its floors and clamps keep S's order, SEC
    refusing their non-finite inputs; its residual `max`es are SEC's to write value first.
  - Tests: the five `_swapped` tests move to a temporary copy, and the conventions take the SEC
    table's exemption or provenance (above).
  - Names: nothing to rename.
- **Decisions,** each with a recommendation.
  1. *The medical cost trend's clock (D7).* Recommended: the valuation clock, the step kept at
     the policy anniversary, counting anniversaries from the valuation date, the tables read as
     the valuation date's cost level. T2 sets both trends to 0 in both models, as the precedent
     sets inflation, and a two-clocks test holds the clock at the shipped trend: the bases are
     clock-free, and the claims are S's with the level rebased. T2 then sees the re-rate at
     `b = 0`; T1 (point 10's twin) and T3, exact at the shipped trend, hold the clip.
     Alternatives:
     - S's policy clock: T2 exact at the shipped trend, but the vintages inconsistent, a
       departure from D7, and up to 83% of a row's claims at stake;
     - a per-point cost-level column, 1 in a block calibrated at the valuation date, which lets
       T2 run at the shipped trend.
  2. *The year under way's office premium as a column* (`prem_gross_mth_init`, case M):
     recommended, as K14 asks of a premium fixed at a renewal. Without it, a Reference moved at
     the valuation date reprices the year, by 2.8% for `noclaim_disc`.
  3. *Year-to-date limit usage:* recommended none. S has no such state, and the page records
     the within-year spread as a limitation.
  4. *The frame's bound:* recommended jplib's form. `reentry_cycles` and `reentry_period` stay
     parameters, refused unless whole and at least 1, with every frame ending by
     `max_cover_age`, held to 100: `t` 1,322, `y` 101, the stack 3.6× under 1 MiB. The
     alternative holds them to S's ten years: `t` 242, `y` 11.
  5. *`reld_start_year`:* recommended kept on the policy clock, the page giving 1 for
     valuations after 2024-07-01.
  6. *The SEC table under the provenance rule:* recommended exempt by name, as the S table is.
  7. *The mix's representation:* the five shares, the 무사고 share and the prior claim
     (recommended) against the two prior claims alone. Two columns instead of seven would
     rebuild the year under way's mix from today's claim-shape table, which is K14 again.
- **What I could not explain in S.** Nothing in the projection. Two choices are S's and
  documented as such:
  - the renewal decline is taken in the horizon's last month before the maturity count, so 1%
    of the survivors at month 119 leave as declines;
  - the re-rate is the claim trend itself, clipped (a [std] rule), which ties D7's clock
    question to the premium path.
