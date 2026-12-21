"""The orchestrator's rulings on each analysis's recommendations, as each §6 note records
them, numbered as the analysis numbered its recommendations, so that a note's "(decision
N)" reads as its *Decided* N."""

DECIDED = {
"term_life": """\
*Decided,* each as the analysis recommended (§9's form; the numbers are the ones this note
cites):
1. `current_term` in a later cycle: the frame is `12 min(N_y, k0 n)`, and 전기납 resolves to
   it, S's own formula. It equals S with the ceiling lowered, and no S row is its twin, so it
   has a test of its own.
2. The 갱신형 만기환급형, which the contract does not write, is refused in `Data`; the
   premiums paid to date are derived from the premium column on a 비갱신형 point, and no
   column carries them.
3. The generated inputs take KR5's exemption from krlib's two provenance tests by their key,
   `point_id`: `model_point_table_sec.csv` and `lapse_pool_sec.csv`.
4. The premium column holds a whole number of won above 0, as jplib's does.
5. `reinstate_window` ships as 36.0 and `accel_prognosis_months` as 12.0, each refused unless
   whole, by §4's *Settled by Term's C step* rule, taken at E.
6. The acceleration's twelve months of premium deducted past 납입완료 and near expiry is kept
   in both models and recorded (§9 item 8).
7. The oldest attained age is the composite's: a 30년만기 from 65 reaches 94, so `x` is 95.
""",
"whole_life": """\
*Decided,* each as the analysis recommended:
1. `pol_val_init` is carried on every point in force; on a 금리확정형 point `proj_len()`
   holds it to the prospective form on the point's basis, at S's tolerance.
2. The basis fixed at issue is the point's (§9 item 11): `prem_int_rate`, `min_guar_rate`
   and `loan_spread` are columns. The 별표 14 parameters stay References, and the mortality
   table one file.
3. A 감액 with a loan outstanding, where S nets the loan twice, is refused.
4. The draw month's benefits un-netted of the draw are kept in both models (§9 item 8).
5. The 부활 pipeline takes IncomeTerm's form: measured before month `d`'s 부활, in counts,
   S's literal 12 its width.
6. `check_decrement_sum_resid` keeps S's sums, rebased, compensated at C and bit for bit from
   Python 3.12.
7. The EPV recursions become loops in one cell: required, for one cell a month.
8. The domain: a negative 금리연동형 account, which S reaches by design, is accepted; rates
   outside 0 to 1 and a mortality factor below 0 are refused; the issue age is bounded by
   `issue_age_min` 15 and `issue_age_max` 65; the term is the menu's, a 세납 form as `m` with
   `x + m` in {60, 65, 70}; `omega_age_max` is 115; the declared rate keeps S's column name,
   `decl_rate`.
""",
"ci_insurance": """\
*Decided,* each as the analysis recommended:
1. The companion is keyed by S's claim month-end with a reduced flag, populated cohorts
   alone.
2. The two bound cells are E's over the cohorts carried and formed since, a recorded
   departure in two cells T2 skips where the label sets differ.
3. The pricing recursions are blocked by policy year at E, so that the depth test bounds the
   E model as it will compile.
4. `prem_int_rate` is the point's (§9 item 11), and `i_loan` with it; the 표준해약공제액's
   parameters and `ci_cover_end_age` stay model-wide, named.
5. `mort_ci_factor` stays the one column S has, pricing basis and lever both, named.
6. S's cohort defect is refused in SEC by a bound on the References and the tables,
   `mort_adj × mort_ci_factor × q(a) < 1` at every attained age inside CI cover, and S is
   left as it is.
7. The labels are positive from the E step, with a flag (R1), mapped for T1 by
   `twin_arg_map`.

M0 item 0 rewords the `other` rows' "3대-to-17대" by design, as [S4]'s published step from
its three-disease to its widest menu, and corrects the stale cohort key in krlib's
`index.md`, the S module's docstring and `resid_db_total_pp`'s.
""",
"indemnity_medical": """\
*Decided,* each as the analysis recommended:
1. The medical cost trend moves to the valuation clock (D7, §9 item 4): its step stays at
   the policy anniversary and counts anniversaries from the valuation date, the tables read
   as the valuation date's cost level. T2 sets both trends to 0 in both models, as the
   precedent sets inflation, and a two-clocks test holds the clock at the shipped trend.
2. `prem_gross_mth_init`, the year under way's office premium, is a column (K14).
3. No year-to-date limit column: S has no such state.
4. The frame takes jplib's form: `reentry_cycles` and `reentry_period` stay parameters,
   refused unless whole and at least 1, every frame ending by `max_cover_age`, held to 100.
5. `reld_start_year` stays on the policy clock, the page saying to set it to 1 for a
   valuation after 2024-07-01.
6. The SEC table takes KR5's exemption by its key, `point_id`.
7. The band mix is five share columns, with the 무사고 share and the prior claim beside them.

M0 item 0 gives the S table a `policy_id` column, which the harness's generator requires.
""",
"cancer": """\
*Decided,* each as the analysis recommended:
1. One companion, two share columns, 60 lags, sparse to `min(60, d − W)`; the ultimates are
   two scalar columns.
2. A graduation at the valuation instant is in the opening state: SEC's graduation flows
   read 0 at `t = 0` on a point in force, and T2 compares them from `t = 1`, as jplib's
   `unlock`.
3. `treat_cum_pp` stays as S has it, keyed by months since a diagnosis, admitted by name in
   the rules test.
4. What S's own checks reject is refused by name in SEC: `hosp_day_cap_days` below the care
   table's longest stay, a non-zero `cv_floor_ratio`, a `cv_post_pay_ratio` past 1, a
   non-zero ultimate treatment hazard, tier shares breaking the subset or additive rule.
5. The account's floor is written value first in SEC, bit for bit, and a non-finite
   `prem_int_rate` or an allocation loading past 1 is refused.
6. `check_net_cf`'s tolerance scales by `max(policy_count(), 1)` as well.
7. The menus are literal sets in `Data`, and the ages lower-case References
   (`issue_age_min` 15, `issue_age_max` 65, `expiry_age_max` 100).
8. The mortality table is held to the contract's ages, 15 to 100 for each sex.
""",
"long_term_care": """\
*Decided,* each as the analysis recommended:
1. A point valued at `d = end_mth − 1` is a one-row frame, its survivors maturing with no
   flow; `d ≥ end_mth` is refused.
2. `annuity_guar_mths` not a multiple of 12 or past `n_A`, and `annuity_max_mths` not a
   multiple of 12 or outside 12 to 120, are refused, rather than a third companion column.
3. `ann_paid_init` is blank at a test month, `Data` holding it present exactly where it is
   read.
4. The basis fixed at issue is the point's (§9 item 11): `prem_int_rate`, `surr_chg_ratio`
   and `surr_chg_years` are columns, each with a K14 test; `av_table.csv` stays one file.
5. The rider's bound at the valuation date takes jplib's `AT_THE_BOUND`.
6. S's rider ledger on the dementia mortality alone is kept in both models and recorded (§9
   item 8).
7. The bounds are ranges, not menus.
8. (The sizes, E: M and C: M, and a default core cut to J6's five minutes.)
9. The frozen amount and the frozen 감액 are one column, `ann_amount_init`.

M0 item 0 rewords `incidence_table.csv`'s "1jong (ilban-gaip)" by design, and corrects the
technical notes', `model.md`'s and the S test's statement that `prog_rate_cap` binds on no
shipped point: it binds on points 4 and 9.
""",
"child": """\
*Decided,* each as the analysis recommended:
1. The pricing diagnostics (`pv_factor`, the two EPVs, `equiv_premium_mth_pp`,
   `check_equiv_premium`), an at-issue calculation no projection cell reads, are dropped at E
   with T1's exemption, as `ULSG_US_SEC` dropped its funding-premium solve; S's tests keep
   their goldens.
2. `surr_chg_cap_pp_init`, the cap fixed at issue, is required on every row in force.
3. The 2026 discount window stays S's, the first `prem_discount_mths` policy months, and
   `model-sec.md` says that a contract qualifying after issue needs a start month S does not
   have.
4. The account takes no column: it is S's closed form on today's published grid, and
   `model-sec.md` says an extract's 계약자적립액 is not read.
5. The once-only ledgers are four columns, not a `(point_id, cause)` companion.
6. A wholly waived point, `policy_count` 0, is accepted, as Endowment's is.
7. The void refund's overstatement under the discount and on the waived strand is kept in
   both models and recorded (§9 item 8).
8. SEC refuses points the contract does not issue: a 면책기간 below 보험나이 15 or on a 태아
   point, a birth month outside 1 to 6 on a 태아 point, and the issue-age, term and
   payment-term menus (§9 item 7).
9. The stack is measured at C before anything else, and blocked by policy year only past 320
   KiB.
10. The default core holds about 60 to 80 rows the core-reach test chooses; the full grid's
    722 rows take about an hour here.
""",
"pension_savings": """\
*Decided,* each as the analysis recommended:
1. The 공시이율 path moves to the valuation clock, re-based per row in
   `decl_rate_table_sec.csv`, as FXWholeLife's FX path is (D7, §9 item 4); its rows copy S's
   `provenance` (KR5).
2. The guarantee ladder and the issue vintage are the point's (§9 item 11); the charges, θ,
   the 100.1 % ratio and the loan rate stay model-wide.
3. The payout history is four columns: B, the 평가액, L(n) and the struck table.
4. `div_acc_pp` past the switch is blank on payout rows, T2 comparing it to the switch, and
   S's compounding past it is recorded (jplib's D8 form).
5. `issue_age_min` is 0, the composite's `0 ~ (Y − m)`.
6. The survival chain's compiled stack is measured at C before landing, and blocked by policy
   year if it lies over jplib's 320 KiB rule.
7. The holiday's start and the loan's draw year stay model-wide.
8. Premium and annuity frequencies other than 12 are refused.
9. The scenario key `hybrid` stays: it describes the design.
""",
"variable_annuity": """\
*Decided,* each as the analysis recommended:
1. No return companion: the return table has no month, and a re-based copy would be S's own.
   KR5's clause for an assumption companion has nothing to hold here.
2. D7 moves nothing on VA: there is no inflation and no path (§9 item 4).
3. The gross premiums paid are SPIA's loop in S's order, held bit for bit to S's running sum,
   and not a column.
4. A payout row carries `annuity_ann_pp_init` and `pols_annuitised_init`, both required on
   every row valued after `T`; the four scalars struck at `T` are NaN there and T2 skips them
   by name.
5. The money residuals take a floor scaled to the balance for the default parser's ulp on an
   opening float, rather than a round-trip reader in SEC's `Data`.
6. An `addl_prem_ratio` above `addl_prem_cap_ratio` is refused in `proj_len()`.
7. The fee stack, risk-premium scale, fund fees and the 최저보증이율 ladder stay model-wide
   (K17); the struck annuity is a column.
8. `check_bond_floor` stays as S has it, its limitation recorded.
9. No depletion threshold; `Data` holds each fund value to 0 or more within a cent.
10. The count chain's stack is measured at C before relying on the estimate.
""",
"immediate_annuity": """\
*Decided,* each as the analysis recommended:
1. `pols_if` is S's opening obligation measure on SPIA's count, and a registry key of
   krlib's own, `obligation_pols_if`, says so, confined to `Immediate_KR_SEC` by the
   registry test, as `closing_pols_if` is confined to `SPIA_US_SEC` in uslib.
2. The inception identities stay statements about inception, on the policy clock at today's
   References, `check_annuity_basis_resid` 0.0 on a point in force, as `DIA_US_SEC`'s
   commutation residual is after its exchange.
3. S's issue value is renamed `av_pp_issue()` in SEC, D6's `av_pp_init()` the accessor that
   returns it on new business, so that T1 compares it with S's.
4. The persistency is a column, SPIA's form.
5. The issue ages are 45 to 80, lower-case References refused in `proj_len()`.
6. The terms read after issue by shape are recorded, not columns.
7. S's squared count is left in S and recorded; SEC is linear (§9 item 7). M0 item 0's count
   test holds the cells it squares by name.
8. `Data` refuses a lapse rate on a life point.
""",
}

# Replacements inside a note, so that its references land on its *Decided* list.
REFS = {
    "term_life": [("no column is needed (§9).", "no column is needed (*Decided* 2)."),
                  ("where point 3 at the ceiling reads 1.72% (§9).",
                   "where point 3 at the ceiling reads 1.72% (*Decided* 1)."),
                  ('"restated from S" (§9).', '"restated from S" (*Decided* 3).')],
    "whole_life": [("(*For the orchestrator*, decision 1)", "(*Decided* 1)")],
    "indemnity_medical": [("(§ *For the orchestrator*)", "(*Decided* 1)")],
    "immediate_annuity": [("a key of krlib's own is a decision (*For the\norchestrator*).",
                           "a key of krlib's own is decided\n(*Decided* 1).")],
    "pension_savings": [("published schedule. They are left model-wide (decisions).",
                         "published schedule. They are left model-wide (*Decided* 2).")],
    "variable_annuity": [("rather than a column (decision below).",
                          "rather than a column (*Decided* 3)."),
                         ("`addl_prem_cap_ratio` (decision below);",
                          "`addl_prem_cap_ratio` (*Decided* 6);")],
}
