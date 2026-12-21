### 6.10 Immediate annuity (즉시연금) — `Immediate_KR_SEC` (E: M, C: M)

*Today:* the policy clock from inception, `t = 0` the first policy month, `age(t) = x + t // 12`
(보험나이 steps on the 계약해당일). `proj_len() = 12 × proj_years()`: `12 max(g, ω − x + 1)` on
the 종신연금형 (life shape), `12 n` on the 상속연금형 만기형 (inheritance) and the 확정기간연금형
(certain), ω the `Projection` Reference `omega_age`, 110. Frames of 612, 612, 612, 792, 372, 120,
120, 240, 120 and 360 months; 792 at the longest cover the contract issues (life, issue age 45).
All ten points are new business: no `duration_inforce`, no `proj_start()`, and no `*_init` column
but the count, `pols_if_init`, 1.0 on every point and read by a `pols_if_init()` cell. The payout
starts at inception, so there is no deferral and no premium term: the premium, the commission and
the acquisition expense fall at `t == 0` and nothing else is a premium event. S's chains already
run one cell a month (`lives_if`, `surr_if`, `av_pp`, `disc_factor`). Its count is not
decremented: every flow is the count times probabilities, `lives_if` and `surr_if` each opening at
`pols_if_init()`, so the count enters squared wherever the two meet (*S's own defects*). `pols_if`
is the notes' `IF(t)`, the obligation open at the **start** of month `t`:
`max(l(t), 1{t < 12g})` on the life shape, `σ(t)` on the certain shape, `l(t) σ(t)` on the
inheritance shape. It equals `pols_if_init()` at `t = 0` on every point: it is an opening measure,
not `SPIA_US_S`'s or `PA_UK_S`'s closing `max(C, l(t + 1))`. A scratch E prototype (S's folder
copied, `Projection` rewritten on the valuation clock) carrying the four states below reproduced S
bit for bit from every restated month: 462 rows (twins, restated and future) of S's ten points and
ten variants, 101,470 rows of output and 3.72 million values, 0 apart (*Measurements*). Each state
dropped still passes all eleven of S's checks.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state at the
start of month `d`, before the month's crediting, annuity and decrements. `policy_count` is S's
`pols_if_init`, the contracts the point stands for, as `SPIA_US_SEC`'s is, never decremented; the
two probabilities are per contract.
- `lives_if_init` (a): the annuitant's survival, S's `lives_if(d)` on its one policy; 1 at issue;
  on a record 1, or 0 inside the 보증지급기간 (guarantee period) on the life shape and at any time on
  the certain shape, where the instalments outlive the annuitant. Dropped (read as 1), the life
  anchor's Σ `net_cf` over the remaining frame moves +1.56 % valued at 60 and +65.0 % at 330, every
  flow after the guarantee by `1/l(d) − 1`; the inheritance shape's flows +0.35 % at 12 and +1.99 %
  at 60; the certain shape's death claims alone, by the same factors.
- `surr_if_init` (a): the persistency, S's `surr_if(d)`; 1 at issue and on every record (a
  surrendered contract has left the books), below 1 only on a splice; 1.0 on the life shape, where
  S never decrements it. Dropped, every inheritance and certain flow moves by `1/σ(d) − 1`: +2.04 %
  at 12, +10.63 % at 60, +22.59 % at 121 at the shipped 2 %.
- `av_pp_init` (a, with a K14 test): the 계약자적립액 (account value), S's `av_pp(d)`. On the
  inheritance and certain shapes the annuity is re-struck every month from it, so it is the whole
  of the history those shapes carry. Replaced by the issue value V(0), the certain point's annuity
  moves +9.80 % valued at 12 and +88.4 % at 60, the inheritance anchor's −2.88 % and −25.98 %, and
  point 8's −52.2 % at 121. On the life shape it moves no cash flow (the fund has no contractual
  role there), only the published `av_pp` (+15.6 % at 60) and `check_av_roll_fwd`; it is negative
  in force by design from about month 330 (`V(330) = −₩44,645.38` on the anchor), so `Data` takes
  any finite value there and holds it to 0 or more, within a cent, on the other two shapes. S
  rebuilds it from inception at today's crediting basis, so a model rebuilding it so passes T2: its
  K14 test reads S under another declared rate (*K14* below).
- `annuity_pp_init` (b, K14), the life shape alone: the 연금월액 (monthly annuity) struck at
  commencement, `V(0) / ä(x, g, j(0))`, on the mortality table and the declared rate then in force
  (「연금개시시의 계약자적립액」; in-force contracts keep it through a table revision, [R14]). S
  recomputes it from today's `mort_table.csv` and `crediting_table.csv`, so dropping the column
  moves nothing T2 sees. Read from S run under a 3.00 % declared rate, the anchor's is ₩429,607.73
  against today's ₩403,369.60, +6.505 % on every remaining instalment; struck on a table 15 %
  lighter, −2.694 % (point 5, female 80: +3.466 % and −3.536 %). DIA's frozen-weight shape: present
  exactly where the point is in force on the life shape; blank on new business, whose strike is the
  issue month's event at today's References, and on the other two shapes.
- (c) none: no pipeline, cohort or ladder.
- (d) derivable: the guarantee's months left, `12g − duration_mth(t)`, and the remaining term,
  `12n − duration_mth(t)` (SPIA's certain months, no column); the 만기보험금 (maturity benefit),
  the gross premium, from `prem_pp`; the retention `R(t) = (M − V(t)) / s(12n − t, j(t))` and the
  inheritance and certain annuities, re-struck monthly from `V(t)`; the floor band and the attained
  age from the policy clock; the issue value V(0) = `P(1 − c − b)` and the pricing survival from
  issue, which on a point in force only the inception identities read (*Splice months*, the
  inception checks). No column for the payments to date (nothing reads them) or the 선지급
  (commutation), which S records and does not exercise.

S's `av_pp_init()` is the issue value V(0), which D6's name now means the fund at the valuation
date. As `PA_UK_SEC` renamed S's `annual_income_init` to `annual_income_first`, SEC gives the issue
rule a name of its own (`av_pp_issue()`, say) and makes `av_pp_init()` the accessor, which on new
business returns the issue value: T1 compares the two on every twin. `pols_if_init()` takes D5's
meaning (T1's default exemption).

*E — rebase* (R1a): 43 sites in 30 cells.
- *The clock and the frame:* `age`'s and `policy_year`'s `t // 12`; `min_guar_rate`'s band test
  on `t // 12`; `mort_rate_mth`'s spread `1 / (12 − t % 12)` at q = 1; `lapse_rate`'s final policy
  year `t >= proj_len() − 12`; `proj_len()`, `12 × proj_years()` from inception, which becomes
  `end_mth() − duration_mth_init()`; `claims(MATURITY)`'s `t == proj_len() − 1`.
- *The guarantee and the term* on the policy month: `pols_if`'s `t < 12g`, `payment_factor`'s,
  `pricing_factor`'s and `check_payment_factor_resid`'s `t + 1 <= 12g`, `pols_exit`'s
  `t < g − 1`, `t == g − 1` and its read `lives_if(g)` (the cohort that died inside the guarantee
  exits at `12g − 1`), `check_guarantee_certain`'s `range(0, 12g)`, the remaining months
  `12n − t` in `retention_pp` and the certain `annuity_pp`, and `12n − (t − 1)` twice in
  `check_av_roll_fwd_resid`.
- *Bases at `t == 0`:* `lives_if`, `surr_if`, `av_pp`, `disc_factor` (`t <= 0`), and
  `check_lives_roll_fwd_resid`'s product from 0 (base and range), rebuilt from the opening state as
  SPIA's is; `check_av_roll_fwd_resid`'s base and its life branch, `V(0)(1 + j0)^t − A s(t, j0)`
  with `j0 = crediting_rate_mth(0)`, rebuilt from `t_entry` on the opening fund;
  `check_av_terminal`'s as-ordered target `av_pp_init()`, the opening fund in force.
- *Inception:* the life strike `av_pp_init() / annuity_factor()` in `annuity_pp`, which becomes
  the column in force; `annuity_factor`'s `crediting_rate_mth(0)` and its sum over the frame from
  issue through `pricing_factor(t)`, whose `lives_if(t + 1) / pols_if_init()` is survival from
  issue per contract issued; `retention_shortfall_pp`'s `disc_factor(12n)`;
  `check_annuity_basis_resid`'s sum from issue, its `disc_factor(12n)` and V(0);
  `check_rate_level`'s `crediting_rate(0)`. These are statements about the contract at
  inception: they keep the policy clock, keyed by policy month `k` (`pricing_factor(k)`, a pricing
  survival `lives_if_pm(k)`, `disc_factor(k)`, `crediting_rate_mth` at `k = 0`), DIA's pricing at
  issue, and the projection's `lives_if` no longer serves them.
- *The count at `t == 0`:* `premiums`, `commissions` and `expenses`' acquisition move onto
  `pols_new_biz(t)` (S charges all three on `pols_if_init()`, the count issued, so T1 holds at any
  count). `check_pols_roll_fwd_resid` and `claims(MATURITY)` read `pols_if(t + 1)`, which on the
  valuation clock must be the month's count times the closing probability: the count on the books
  is 0 at `t = proj_len()`, and a future row's `pols_if(t_entry)` holds its new business.

The ten frame loops of seven checks and the two reports, `range(proj_len())` and
`range(proj_len() + 1)`, stand.
`is_active(t)` guards what S gets wrong before issue, measured on future rows at `t = 0`:
`min_guar_rate` raises (no band for policy year −1 or −2), and with it `crediting_rate`, `_mth`,
the certain and inheritance `annuity_pp` and `retention_pp`; `mort_rate` reads a younger age
silently (0.00326 at 58 for 0.00353 at 60) and raises below the table's 40; `lapse_rate` returns the
column, 0.02, before issue; `policy_year` is −1.

*E — inputs, counts and caps.* No input moves onto the valuation clock (D7). S has no expense
inflation (its one recurring expense is 0.80 % of the 연금연액, carried at the payment's weight), no
mortality improvement and no market path. The 공시이율 (declared rate) is one level scalar per
crediting basis, the same on either clock; were it a path, as its monthly reset is in fact, it
would go on `t`, its history before the valuation date already in `av_pp_init` and the life strike.
The 최저보증이율 (floor) schedule is contractual, by completed policy year, and stays on the policy
clock, as do the mortality (attained age), the lapse rate's final-year suppression and the
guarantee. So T2 neutralises nothing, and no Reference ships at 0 or off: S's `Projection` holds
`omega_age` and the two tolerances alone, and its switches are model point columns, which the
splice's variants switch on.

The count is `SPIA_US_SEC`'s chassis: `pols_if_at(t, BEF_NB)` a closed form, `pols_if_init()` at
`t_entry` and `policy_count` after it, `BEF_DECR` adding `pols_new_biz`; S has no `pols_if_at`, so
these are the only timings. Mortality decrements `lives_if` and surrender `surr_if`, per contract,
and each flow is the count times S's probabilities in S's order, bit for bit at a count of 1.
`pols_if` stays S's opening obligation measure on that count, so it is not `BEF_DECR`: on the
twins they part in 2,876 of 3,960 months (all but point 10, w = 0, and the guarantee months). The
SEC conventions' `pols_if == BEF_DECR` test needs a registry key for it. `closing_pols_if` does
not fit (krlib's measure opens the month); a key of krlib's own is a decision (*For the
orchestrator*). No share of the issued cohort is read but `pricing_factor`'s ratio to the count,
which the count-free pricing survival replaces. T4 at 2.5 on the prototype scales every counted
value by 2.5 to 3.6e-16 and moves no per-contract value, every check True.

Caps: none. S writes no `min` at all, and no rate is scaled by a factor that a cap would bound. Its
`max`es put the value first: `cv_pp`'s floor at 0, the guarantee's `max(l, 1{…})` in `pols_if`,
`payment_factor`, `pricing_factor` and `check_payment_factor_resid`, and `crediting_rate`'s
`max(decl_rate(), min_guar_rate(t))`, which keeps a NaN declared rate and loses a NaN floor; no
order keeps both, so SEC refuses a non-finite rate in `Data`. Uncapped: mortality (q ≥ 1 is read as
certain death spread over the year, 1.2 included; q < 0 grows survival); the lapse rate (1.0
surrenders every contract in month 0; past 1, `(1 − w)^(1/12)` is complex; below 0 it reads as 0);
the crediting rate (below −100 %, `(1 + i)^(1/12)` is complex); the charges. No flag is read with
`bool(...)`: the switches are text, `shape`, `sex` and `retention_basis` validated against literal
sets where read, `crediting_basis` a key whose absence raises in `decl_rate`.

*Splice months*, as the prototype ran them (*Measurements*); on every shape 1 and the first
anniversary, 11 to 13, and the frame's last month, `N − 1`, a one-row frame.
- Life: `12g − 1`, `12g`, `12g + 1` (119 to 121, 239 to 241 on point 3): the cohort that died
  inside the guarantee exits at `12g − 1`, and the payment weight turns to `l(t + 1)` at `12g`;
  324 and 330, the anchor's fund crossing 0 (a negative fund in force); the q = 1 year, `12(ω − x)`
  and five months into it (600, 605; 360 and 365 on point 5; 780 on point 4); 60 (the floor's
  first step, inert on `decl_2017`).
- Inheritance: 59 to 61 and 119 to 121 (point 8's floor steps, the retention re-struck from
  month 0); `N − 13` to `N − 11` (the surrender suppressed from the final policy year,
  `N − 12`); `N − 1`, the 만기보험금 paid in month 0 at `IF(N)`.
- Certain: 59 to 61 (variant 11's floor step re-striking the annuity), `N − 12` and `N − 1` (the
  last instalment in month 0).
- Future rows 1, 12, 13 and 120 months on, the last the longest cover issued at the horizon.

Variants, changing S's columns only (S's table plus ten rows): 11, certain 30 years on `min_guar`
with surrender; 12, as ordered on `min_guar`; 13, female life with a 20-year guarantee; 14, female
life at 45 (the longest female cover); 15, inheritance 30 years at 45; 16, certain 5 years (the
shortest menu term, suppression from 48); 17, life at 75 with `g = ω − x + 1 = 36`, the guarantee
ending in the frame's last month; 18, life with the 100세 option at 60, `g = 41`; 19, inheritance
30 years at female 80, as ordered, ₩1.5bn, to age 109; 20, certain 30 years at 80, no surrender.
Two branches no row reaches: `annuity_factor_certain`'s and `accum_factor`'s `i == 0.0`, which needs
a 0 % floor under a 0 % declared rate, a crediting table of the variant's own; and the overflow of
`(1 + i)^m` (M22). T2 and T3 compare with no absolute floor but on the residuals: survival falls to
2.8e-8 on the anchor's last row, where a 1e-9 floor would hide any error.

*C:*
- *Arrays:* `mort_table` to `[sex, age]` padded from 0, its last age per sex an int `Data` cell,
  q = 1 at 110 kept as S's spread; the charge table to one vector per rate by a shape code
  (`charge_basis()` returns a Series); the crediting table to `decl_rate` per basis (S's uniformity
  check, `set(round(float(v), 12) …)`, moves into `Data`) and the floor as `[basis, policy year]`,
  sized by the last policy year a frame reads, 66, not by the file's `dur_to` sentinel 999 (jplib's
  rule of the review of M8); S scans every row with `iterrows()` for each `t`.
- *Decodes:* `shape`, read in 22 cells, to flags or a code; `sex` to the mortality row;
  `retention_basis` (4 cells) to a flag; `crediting_basis` (2) to a basis number; the blank
  `annuity_pp_init` to a value and a flag (R8). S's four text accessors stay labels for T1 and the
  reports: `shape`, `sex` and `retention_basis` validate their text, `crediting_basis` is a raw key.
- *Codes:* `BEF_NB` 0, `BEF_DECR` 1; kinds `DEATH` 0, `LAPSE` 1, `MATURITY` 2; one inner width, 3.
  S has no `kind=None` total: `net_cf` calls the three kinds and subtracts left to right, and at
  most two kinds are non-zero in any month (8,148 months of the twenty points: none in 5,448, one in
  822, two in 1,878). SEC keeps S's expression: Python's `sum` of the same seven terms parts from it
  in 782 of those months.
- *Sums:* `annuity_factor`'s `sum(...)`, which strikes every life annuity, is compensated from
  Python 3.12; a plain loop parts from it on all nine life points (the anchor's annuity then parts
  from S's in its last bit), and a Neumaier loop equals it on all nine. So C writes it as R12's
  Neumaier loop, held to S by `float.hex`, as `check_annuity_basis_resid`'s sum (a plain loop
  parts on 15 of 20 points); T1 on 3.11, where `sum` is plain, takes the guards §0 names.
- *Python in projection cells:* the pandas reads in `model_point`, `charge_basis`, `decl_rate`,
  `min_guar_rate` (`iterrows`) and `mort_rate`; the generators in `annuity_factor` and
  `check_annuity_basis_resid`; `round`, `set` and `len` in `decl_rate`; four text accessors; string
  kinds in `claims`; `%`-formatted raises in `shape`, `sex`, `retention_basis`, `decl_rate`,
  `claims` and `min_guar_rate`, the last on the fund's chain, so its refusal moves to a cell of its
  own; and two float-parameter cells, `annuity_factor_certain(m, i)` and `accum_factor(m, i)`, which
  S's tests call with floats (`accum_factor(120, j)`, `annuity_factor_certain(10, 0.025)`), so they
  stay as `"engine"` cells (R14) and are inlined into `annuity_pp`, `retention_pp` and
  `check_av_roll_fwd_resid`. `check_net_cf_resid` reads the report `result_cf()` (R17) and is
  rewritten on cells. Powers M22's form must guard where an accepted input overflows:
  `(1 + i)^m` in `accum_factor`, `(1 + j0)^t` in the residual. No `math`, no keyword call to a cell,
  no uncached cell. Never reached by a report or check: `annuity_pp_annual`, `claims_death`,
  `claims_lapse`, `claims_maturity`, `policy_year` (S's tests call each).
- *Caches,* sized from the contract: `t` 914, 792 months at issue age 45 plus 120 plus 2 (the
  states are read at `t = proj_len()`, 912); policy months `k` 793 (`pricing_factor(k)` 0..791,
  the pricing survival and the discount path 0..792); policy years `y` 1..66; ages `x` 0..110;
  inner width 3.
- *Bounds S does not enforce* (measured under *S's own defects*): the issue age, 45 to 80 by
  `product-spec.md` (S projects 40 to 44 and 81 to 110, and raises a bare `KeyError` below 40); a
  guarantee or term reaching past the table's last age (S raises `KeyError ('M', 111)`); the
  premium, ₩10,000,000 to ₩5,000,000,000; the lapse rate in [0, 1), and 0 on the life shape; q in
  [0, 1]; finite crediting rates, bands without gap or overlap; `omega_age` the table's last age;
  whole ages and terms (S's `int()` truncates). Each is a lower-case Reference refused in
  `proj_len()` or a `Data` rule, naming the point.
- *The stack.* The prototype's deepest chain is the life shape's `lives_if`, a cold `net_cf` at the
  last month running the months on the books plus 8: 800 at the longest cover, issued now or 120
  months on, 799 in force at 1. S's cold `net_cf` on the life shape runs 9, because `annuity_factor`
  builds the survival chain ascending; the prototype separates the pricing survival from the
  projection's, so the chain is the frame. Estimated, not compiled: at the precedent's 240 bytes a
  level, about 190 KiB, 5.4 times inside 1 MiB; at SPIA's 440 to 540 bytes under gcc in CI, 344 to
  422 KiB, 2.4 times. Below jplib's 320 KiB rule, so nothing need be blocked by policy year; the C
  step measures it first.

*S's own defects met* (each on one point, a scratch copy):
- *The count enters twice.* `lives_if` and `surr_if` each open at `pols_if_init()`, and
  `pols_death`, the inheritance shape's `pols_if`, `pols_lapse` and `payment_factor`, and the
  maturity weight multiply them. At a count of 2.5 the inheritance shape's annuity, claims and
  `pols_if` scale by 6.25 against the premium's 2.5, the certain shape's death claims by 6.25, the
  life shape's `pols_death` by 6.25, and `check_pols_roll_fwd` fails on all five life points. A
  count of 0 raises `ZeroDivisionError` in `pricing_factor`, naming nothing. The docstring promises
  a point "standing for a cohort can be scaled without touching a formula". No golden moves (every
  point counts 1); SEC is linear by design.
- *A check that cannot fail on what it claims.* `check_surr_value` says a life point carrying a
  surrender rate "is where it fails"; `lapse_rate` returns 0.0 on that shape before reading the
  column, so a life point with 0.02, or text, projects unchanged with every check True.
- *A rate past its range, every check True:* a lapse rate of 1.5 makes the frame complex (Σ
  `net_cf` 1,212,927.70 − 725,192.26j on point 6); −0.05 reads as 0 (−₩22,711,356 against
  −₩20,456,393); q of 1.2 at 100 reads as 1, q of −0.01 at 70 grows survival.
- *A NaN floor is lost:* a blank first-band floor on `min_guar` credits 0 % for five years on
  point 8 (Σ `net_cf` −₩9,556,565 against −₩15,207,634), every check True. A NaN declared rate
  raises "declared rate is not uniform within a basis".
- *Contract bounds:* issue age 85 projects 312 rows and 40 projects 852, every check True; 39
  raises `KeyError ('M', 39)`; a blank age raises `int()`'s `ValueError`; ages and terms truncate
  (60.7 runs as 60, a 10.5-year guarantee as 10). A 52-year guarantee at 60, or a 52-year certain
  term, raises `KeyError ('M', 111)`: `proj_years`' docstring says a guarantee past the limiting
  age sets the horizon, and none can project. `omega_age` 109 ends the anchor's frame with 3.4e-7
  of a life in force, every check True; 111 raises `KeyError`, 110.0 a `TypeError` in `range`.
- *The crediting table:* a gap in a basis's bands raises only at the month reached ("no
  최저보증이율 band for basis min_guar at t = 60"), naming no point; overlapping bands take the
  first row silently. `retention_basis` is validated only where read: garbage on a life point
  projects.
- Loud, and kept: a blank or zero premium fails six checks (each tolerance is `val_tol × prem_pp`);
  a blank lapse rate on the inheritance shape three; a NaN q six; a load the charge table splits
  wrongly `check_premium_split`.

None moves a number S's goldens pin. The count is fixed in SEC by design; every other state is one
S should never reach, refused in SEC's `Data` or `proj_len()` alone (jplib §9 item 7's form).

*Names:* none. Every column of the four CSVs, case-insensitively and NFKC-normalised, for 159
strings: the ten providers, the three banks that distribute or publish their documents, and the
news, content and bank sites `sources.md` cites, by Korean and Latin name, brand and URL host;
their products (행복knowhow, 바로받는 연금보험, Angel, 에이스, 알리안츠프리미어, e연금, MAX 연금보험
하이파이브, 우체국연금보험, The하나, IBK e-연금보험, 넘버원); the six carriers' option names
(집중보장형, 브릿지연금형 …); and every file, print and compliance code. Short Latin tokens were
matched as words: "NH", "SC" and "ABL" occur only inside ordinary words ("inheritance",
"table"). A bare "max" finds 3 `crediting_table.csv` cells, each the 약관's operator
`Max[gongsi iyul, choejeo bojeung iyul]`, not [S8]'s product.
`provenance` cites by key and says "the anchor carrier"; it names KIDI, a public body.

*S tests:* `test_immediate_annuity_kr.py` pins no CSV set and writes nothing beside the model (it
reads `mort_table.csv` and `crediting_table.csv` by name and asserts that `lapse_table.csv` is
absent): its 100 pass with an SEC table beside the model. In `test_model_conventions_kr.py`, with
`model_point_table_sec.csv` beside S, two fail: `test_every_csv_beside_the_model_is_actually_read`
(S's `Data` references four files) and `test_every_assumption_csv_carries_provenance` (the SEC
table has no `provenance` column, and `PROVENANCE_EXEMPT` names `model_point_table.csv` alone);
`test_provenance_cells_carry_a_citation_tag` skips a file without the column. Registered in
`MODELS`, `Immediate_KR_SEC` would fail the `_S` suffix test, at EC the `point_id` test and the
tests that index `Projection` by label, and the read-once test without an `INPUT_FILES` entry.
`test_round_trip_is_stable` copies every CSV, harmlessly;
`test_pols_if_is_the_start_of_period_count` skips this model by its docstring's "payment
obligation remains". `immediate_annuity` is uslib's
slug too.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3, on
copies under the scratch directory (nothing under the repository was written). Loads were 0.4 for
S's timing and 5 to 9 later, beside other analyses.

- *S's run.* The read takes 0.043 s; the ten points through `result_cf()`, `result_pols()` and the
  eleven checks 4.53 s, 3,960 rows, every check True, peak 527 MiB. Cache entries a point after
  that sweep: 22,076 (points 1 to 3), 28,556 (4), 13,436 (5), 4,489 (6), 4,369 (7), 8,929 (8),
  4,488 (9), 13,368 (10). S's `check_lives_roll_fwd` is quadratic in calls but caches nothing new
  per call: 1.16 s on point 4, +794 entries. The S module ran 100 passed in 3.0 s (277 MiB); the
  Immediate conventions 29 passed and 1 skipped in 4.9 s (543 MiB).
- *Cold depths,* modelx's stack trace, a model just read for each call. S's `net_cf(N − 1)`: 9 on
  the five life points; `N + 8` on the others (128 on points 6, 7, 9; 248 on 8; 368 on 10). Heads
  called cold alone on the anchor: `lives_if(612)` 615, `surr_if` 614, `av_pp` 619, `disc_factor`
  616, `pols_if`, `payment_factor`, `pols_exit` and `check_pols_roll_fwd_resid` 616,
  `annuity_factor()` 6; on point 4 (792 months) `lives_if` 795 and `av_pp` 799; at issue age 40,
  outside the contract, 852 months, 855 and 859. Each chain is one cell a month. The prototype's
  cold `net_cf(N − 1)` runs the months on the books plus 8 or 9 on every shape: 800 at 792 months
  issued now and 120 months on, 799 in force at 1, 606 and 320 on the anchor in force at 14 and
  300, 129 on point 6 issued now or 13 months on.
- *Restatement.* S as shipped, on S's ten points and the ten variants; the prototype read its
  table with `float_precision="round_trip"` (with the default parser, `%.17g` texts of the opening
  state come back an ulp off, which the harness's writer handles):
  - core: 166 rows (20 twins, 140 restated, 6 future), 38,337 rows, 1,384,453 values compared
    (every `result_cf` and `result_pols` column, 11 more cells by month, the five states at
    `t = 0 .. proj_len()`, five residuals): largest relative difference 0, no value non-zero where S
    is 0; the residuals within 4.0e-14 of the premium (the life fund's closed form, rebuilt from the
    opening state against S's from inception, both rounding about 0); every check True; 228 s at a
    load of 8, peak 1,150 MiB (150 s at 5.5 to 6.8 on the first run);
  - wide: 296 more restated rows spread over every frame (2, 7, then every thirteenth of the
    frame, `N − 2` and `N − 1`, less the core's months), 63,133 rows, 2,337,401 values, 0 apart;
    299 s at a load of 8, peak 1,358 MiB.
- *Each state dropped,* Σ over the remaining frame against S:

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | `lives_if_init` (1) | 1, life | 60 / 119 / 200 / 330 | Σ `net_cf` +1.56 / +4.80 / +12.36 / +65.0 % |
  | | 5, life F 80 | 120 | +36.6 % |
  | | 6, inheritance | 12 / 60 | every flow +0.354 / +1.987 % |
  | | 9, certain | 12 / 60 | death claims +0.354 / +1.987 %; Σ `net_cf` +0.001 / +0.009 % |
  | `surr_if_init` (1) | 6 / 9 | 12 / 60 | every flow +2.04 / +10.63 % |
  | | 8 | 61 / 121 | +10.82 / +22.59 % |
  | `av_pp_init` (V(0)) | 6 | 12 / 60 | annuity −2.88 / −25.98 %; Σ `net_cf` −0.43 / −2.28 % |
  | | 8 | 61 / 121 | annuity −11.5 to −17.2 / −52.2 %; Σ `net_cf` −1.13 / −2.32 % |
  | | 9 | 12 / 60 | annuity +9.80 / +88.4 %; Σ `net_cf` +9.76 / +88.0 % |
  | | 10 | 120 | Σ `net_cf` +33.7 % |
  | | life | any | no flow; the published fund (+15.6 % at 60) |
  | `annuity_pp_init` (struck at today's References) | 1, 3, 5 | 60 to 330 | nothing (K14) |

  Every row with a state dropped passed all eleven checks.
- *K14,* S read under another basis, a row restated from it, the prototype run at today's
  References against S at today's: a 3.00 % declared rate gives the anchor's annuity +6.505 % (at
  60 and 200), point 5's +3.466 %, the certain fund and annuity at 60 +1.141 %, the inheritance
  fund −0.031 % and annuity −0.335 %, point 8 (`min_guar`) 0 as a control; a table 15 % lighter
  gives −2.694 % (anchor) and −3.536 % (point 5). Every check True. Held instead to the inception
  identity at today's References, the 3.00 % row's `check_annuity_basis` residual would be
  +₩6,277,071 (+6.50 % of V(0)), the lighter table's −₩2,599,695, by the identity's own
  arithmetic (`A ä − V(0)`, ä = 239.234685591176).
- *Counts.* S at `pols_if_init` 2.5: the factors above; the prototype at `policy_count` × 2.5 on 11
  rows: counted values ×2.5 to 3.6e-16, per-contract values unmoved, every check True.
- *Defects:* 37 malformed cases on one point each and a baseline, each on a fresh scratch copy
  (the first 34 in 38.5 s).

#### For the orchestrator (not for the plan)

- *The analogue:* `SPIA_US_SEC`'s count chassis (closed-form `BEF_NB`, the count never
  decremented, survival per contract, the opening state per contract), with `PA_UK_SEC`'s rename of
  S's issue-value cell and DIA's pricing at issue on the policy clock. Departures: a single life;
  a surrender decrement, so a persistency state SPIA lacks; an opening, not closing, `pols_if`; the
  life annuity computed from the premium (SPIA reads its income), hence the K14 strike column; no
  valuation-clock input at all; and three shapes, one of which is the only one with a negative fund.
- *Proposed SecSpec.* `twin="Immediate_KR_S"`; default `column_map` (`pols_if_init` →
  `policy_count`). `derived`: (1, 14) in payment inside the guarantee, off an anniversary; (1, 119)
  the guarantee's last month, its cohort exiting at `t = 0`; (1, 120) valued at its end; (1, 330)
  a negative life fund in force; (1, 611) a one-row frame in the q = 1 year, `mort_rate_mth(0) = 1`;
  (3, 240) the 20-year guarantee's end; (5, 360) female 80 entering the q = 1 year; (6, 13) as
  designed, a month past an anniversary; (6, 108) the first month of the final policy year, no
  surrender; (6, 119) the maturity in month 0; (7, 60) as ordered, the standing fund; (8, 60) and
  (8, 121) the floor's steps; (9, 60) certain mid-term; (9, 119) the last instalment in month 0;
  (10, 120) certain without surrender. `future`: (4, 120), the longest cover issued at the
  horizon, a 912-month frame; (6, 13) and (9, 13), more than a year on and off an anniversary.
  `state`: `policy_count` S's `pols_if_init()`; `lives_if_init` S's `lives_if(d)`; `surr_if_init`
  S's `surr_if(d)`; `av_pp_init` S's `av_pp(d)`; `annuity_pp_init` S's `annuity_pp(d)` on the life
  shape, blank otherwise. `twin_state`: `lives_if_init` and `surr_if_init` 1.0, the annuity date's
  state, as SPIA writes them; the two amounts blank (their issue rule). No companion. `exempt`:
  `result_pols` (SEC's gains `pols_new_biz`); at EC `twin_arg_map` none (S passes a kind on every
  `claims` call). T2: `check_annuity_basis_resid` (0.0 on a point in force, below), the residuals at
  the 1e-9 floor, no floor elsewhere. No `derived_refs` row is possible: S's `Projection` holds no
  assumption Reference, so the K14 rows are the module's own (`TestHistory`, S read on a scratch
  crediting or mortality table), as `Annuity_JP_SEC`'s are.
- *M0 item 0 for this product:* no cap to reorder (S has no `min`, and its `max`es put the value
  first; the floor's NaN is refused, not reordered); the count is already the column `pols_if_init`
  on all ten points, read by `pols_if_init()`; no test to move in
  `test_immediate_annuity_kr.py`; the
  two conventions above belong to the krlib port (`PROVENANCE_EXEMPT` and the sibling references);
  no S name to rename (SEC renames the issue value itself).
- *Decisions,* each with a recommendation:
  1. *The `pols_if` key.* Recommend a krlib registry key of its own (say `obligation_pols_if`),
     confined to `Immediate_KR_SEC` by the registry test, with `pols_if` kept S's opening measure
     on SPIA's count; not `closing_pols_if`, whose meaning (the end of the month) this is not. The
     alternative, `BEF_DECR` as the obligation count (no key), makes every flow divide by the
     obligation probability to recover the contracts.
  2. *The inception identities on a point in force* (`check_annuity_basis`,
     `retention_shortfall_pp`, `annuity_factor`, `pricing_factor`, `check_premium_split`).
     Recommend they stay statements about inception on the policy clock, computed from the point's
     static data at today's References, with `check_annuity_basis_resid` 0.0 on a point in force,
     as `DIA_US_SEC`'s commutation residual is after its exchange: with the strike column it would
     fail by ₩6.28m on a 3.00 % history. The other way, V(0) and the factor at issue as columns,
     adds two columns that only a check reads.
  3. *The issue value's name:* recommend `av_pp_issue()` (or the owner's), D6's `av_pp_init()` the
     accessor returning it on new business, so T1 compares it with S's.
  4. *The persistency as a column* (SPIA's form, bit for bit), not folded into `policy_count`.
  5. *Contract bounds:* recommend jplib's rule, issue ages 45 to 80 as lower-case References
     refused in `proj_len()`, against uslib M23's "the youngest age S projects" (S projects from
     the table's 40); caches then size from 45.
  6. *The terms read after issue held by shape* (`db_rate`, `annuity_charge_rate`), H3's form.
     Recommend recording, not columns, at E: the loads reach only V(0), which `av_pp_init`
     carries, and the sources give no second vintage of the two terms to key a column by (the 10 %
     death benefit is the wording two carriers' documents were extracted for, the 0.80 % charge
     [S1] alone). A block holding contracts of other terms needs them per point, H3's case.
  7. *S's squared count:* recommend leaving S as it is and recording it (no golden moves), SEC
     linear; or fixing S at M0, the owner's call.
  8. *A surrender rate on a life point:* recommend `Data` refuses it (S ignores it, and its check
     cannot see it).
- *Not explained in S:* `check_rate_level`'s literal tolerance 1e-15 beside the two named ones;
  `decl_rate`'s rounding to 12 places in its uniformity test; why `lives_if` and `surr_if` open at
  the count rather than at 1, which squares it.
