# Review — Backtest, Portfolio, and Execution Risk Standards for Phases 5-7

**Review date:** 2026-04-28  
**Target file:** `/Users/elias/Desktop/trading_bot_test/PLAN.md`  
**Reviewer stance:** quantitative research and trading-systems risk architecture review  
**Scope:** Phase 5 signal layer, Phase 6 backtest harness, Phase 7 paper execution, and supporting claim boundaries from earlier phases.

## 1. Executive verdict

The plan already recognizes the right high-level dangers: survivorship bias, look-ahead bias, corporate actions, factor exposure, transaction costs, concentration, and the danger of turning a scanner into an implied strategy. The largest remaining problem is that the plan describes these risks but does not yet make them mechanically binding. The strongest changes needed are:

1. **Add a hard claim boundary and fail-closed rule before any performance metric is emitted.** Phase 3 may claim only “meets today’s scanner criteria under recorded sources.” Phase 6 may claim historical strategy evidence only after point-in-time universe, point-in-time fundamentals, corporate actions, total-return prices, benchmark returns, and transaction costs are all available. Phase 7 may claim only operational readiness in a simulated account, not alpha or live-trading readiness.

2. **Turn Phase 5 into a preregistered research protocol, not a tunable indicator workbench.** RSI, MACD, moving-average crossovers, volume spikes, and 200-day trend filters are easy to overfit. The plan should lock indicator definitions, allowed parameter variants, combination rules, evaluation metrics, train/validation/test dates, walk-forward procedure, and trial inventory before signal work begins. Technical signals must rank or time names that already pass fundamentals unless a separate experimental variant is explicitly registered.

3. **Define Phase 6 as an evidence gate, not just a backtest module.** A Phase 6 run must produce a dataset eligibility manifest, ablation table, benchmark comparison, factor attribution, transaction-cost/capacity report, drawdown and turnover diagnostics, and robustness tests. It must not output headline Sharpe, CAGR, max drawdown, or active-return claims when bias controls fail.

4. **Add deterministic portfolio construction for small candidate sets.** The roadmap must explicitly prevent a 2-name pass list from becoming a 50/50 portfolio. The default should be capped equal weight with residual cash: `target_weight = min(1 / eligible_count, max_name_weight)`, then sector/correlation caps, then cash. If only two names pass under a 5% name cap, the portfolio is 10% gross and 90% cash, not 100% invested.

5. **Separate paper-broker fills from the project’s own execution-risk model.** Paper trading is useful for order plumbing, reconciliation, and risk controls, but broker paper fills can be optimistic or structurally different from live fills. Phase 7 should log both broker-reported simulated fills and the project’s independent slippage/spread/impact estimate, and paper success should require risk-system behavior, not merely positive simulated P&L.

## 2. Claim boundary

### 2.1 What the scanner may claim before Phase 6

Before Phase 6 bias controls are in place, the scanner may claim:

- A ticker met or failed the current rule set on a named scan date.
- The decision was based on specified source snapshots, source timestamps, and known missing-data behavior.
- The candidate list is suitable for manual review under the user’s stated value-growth thesis.
- The near-miss list is a watchlist, not a candidate list.
- A ranking score is a prioritization aid among true passes, not evidence of expected return.

The scanner must not claim:

- Expected outperformance.
- Sharpe, CAGR, max drawdown, hit rate, alpha, active return, or factor-adjusted residual return.
- Strategy validity.
- That the filter is “working” in an investment sense.
- That failed names are less attractive investments than passing names; they merely failed the current rule set.

### 2.2 What Phase 6 may claim only after bias controls

After point-in-time and corporate-action controls pass, Phase 6 may claim:

- Historical performance of a named, preregistered strategy variant over an explicit date range.
- Active return versus specified total-return benchmarks.
- Factor exposure and factor-adjusted residual return, with uncertainty and regression diagnostics.
- Transaction-cost-adjusted results under base and stressed cost assumptions.
- Capacity estimates under stated participation and liquidity limits.
- Robustness or fragility across regimes, rebalance cadences, candidate-count regimes, sectors, and cost assumptions.

Even after these controls, Phase 6 should describe results as historical evidence, not proof of future performance. If the test uses only forward snapshots accumulated from Phase 2 onward, the claim must be narrower: “observed forward-from-snapshot performance over this interval,” not a full historical backtest.

### 2.3 What Phase 7 may claim after paper testing

After paper testing, Phase 7 may claim:

- The system can generate candidate baskets, size orders, reject noncompliant trades, send orders to a paper broker, reconcile fills, and enforce risk controls in a simulated environment.
- The paper run produced observed simulated fills and independent modeled execution costs over a specified period.
- The operational controls did or did not behave correctly during stale data, low liquidity, drawdown, concentration, correlation, order rejection, and reconciliation events.

Phase 7 must not claim:

- Live-trading readiness.
- Real execution quality.
- Alpha solely from paper-account P&L.
- That positive paper P&L overrides a failed or biased Phase 6 evidence gate.

## 3. Validation protocol

### 3.1 Phase 5 anti-overfit protocol

Phase 5 needs a research registry before indicator implementation. Each experiment should have a durable `strategy_variant_id` and a record of:

- Fundamental base: Phase 1 base filter, Phase 4 sector-aware filter, or other explicitly named variant.
- Indicator definitions: exact RSI, MACD, moving-average, volume, and regime-filter formulas.
- Parameter set: locked values such as RSI(14), MACD(12,26,9), 20d/50d crossover, volume > 2x 20-day average, and 200-day regime filter.
- Combination rule: tie-breaker, rank score, entry filter, exit filter, or separate strategy variant.
- Eligible universe: point-in-time universe definition and exclusions.
- Rebalance cadence and holding rules.
- Primary metrics and acceptance gates.
- Train/validation/test date ranges.
- Trial count and all variants tested, including rejected variants.

Recommended rule: **Phase 5 signals rank and time fundamental passes only.** They do not rescue a name that failed the fundamental screen. Any “technical-only” or “technical-overrides-fundamental” design must be explicitly labeled as a separate experimental variant and must not be merged into the scanner’s candidate semantics.

Use a chronological validation design:

- **Research/training window:** choose and document the fixed signal definitions and combination candidates.
- **Validation window:** select among the preregistered candidates once.
- **Final holdout window:** report once, with no parameter changes afterward.
- **Walk-forward check:** for longer samples, tune only on data available before each walk-forward period, then freeze rules for the next period.
- **Embargo:** when comparing variants, embargo at least one holding period between model selection and evaluation windows to reduce leakage from overlapping holdings.

Multiple-testing control should be explicit. At minimum, the plan should record every trial and report the full trial inventory. For serious research, add deflated Sharpe, bootstrap confidence intervals, or White-style reality-check logic. The immediate plan need not implement those methods, but it should not permit quiet parameter mining.

### 3.2 Phase 6 dataset requirements

A Phase 6 run is eligible to emit headline performance only if it has:

- **Point-in-time universe:** securities available at each rebalance date, including delisted, merged, renamed, and inactive names.
- **Security identifier map:** durable identifier mapping across ticker changes, CIKs, exchanges, share classes, mergers, spinoffs, and delistings.
- **Point-in-time fundamentals:** each metric has `reported_period_end`, `filing_date` or vendor `available_ts`, `created_ts`, `source`, and `asof` semantics.
- **Forward P/E provenance:** analyst-estimate source and timestamp, because forward P/E is not sourced from SEC filings.
- **Price data:** adjusted total-return series with split, dividend, merger, spinoff, cash, and share-consideration adjustments.
- **Corporate events:** event file with sufficient fields to model returns or fail closed.
- **Liquidity data:** average dollar volume, volume, price, spread proxy or quote data if available, and tradability flags.
- **Benchmark returns:** total-return benchmark series aligned to the same calendar.
- **Factor returns:** Fama-French 5 factors plus momentum, or an explicitly named alternative.
- **Cost model:** commission, spread, market impact, and partial-fill/participation assumptions.
- **Run manifest:** strategy version, code version, dataset version, date range, rebalance schedule, costs, benchmark set, and all exclusions.

The free-data historical path should be narrowed. The only honest free path is **forward-from-snapshot replay** beginning after Phase 2/3 snapshots exist. It may not backfill old “as-of” fundamentals from yfinance, and it may not use today’s fundamentals to simulate old trades. If paid point-in-time data is unavailable, Phase 6 can still produce diagnostic replay reports, but those reports must be labeled experimental and must suppress headline evidence claims.

### 3.3 Benchmark set

Use more than one benchmark because the scanner can load unintentionally on market beta, value, quality, size, and sector tilts. Recommended benchmark set:

- **Primary broad market:** SPY or VTI total return, selected based on final universe breadth.
- **Equal-weight equity benchmark:** RSP or an internally constructed equal-weight eligible-universe benchmark, because a capped equal-weight strategy should not be compared only to cap-weight SPY.
- **Style benchmark:** Russell 1000 Value / IWD / IVE for large-cap value exposure, or a broader value benchmark if the dynamic universe includes smaller names.
- **Sector-neutral benchmark:** internally constructed sector-neutral basket using the same universe and sector caps, to reveal whether outperformance is sector allocation rather than security selection.
- **Cash/T-bill benchmark:** required because the proposed risk rules may leave large residual cash when few names pass.

Report absolute and active performance against each benchmark. If the portfolio is often 30% gross and 70% cash, the report must show both total portfolio return and return on invested sleeve. The total portfolio result is the tradable result; the invested-sleeve result is diagnostic only.

### 3.4 Factor attribution

Factor attribution should be part of the evidence standard, not an optional appendix. Use monthly returns unless the sample is long enough for daily factor regressions with robust standard errors. Report:

- Market beta.
- Size, value, profitability, investment, and momentum factor betas.
- Intercept/alpha, t-statistic, and confidence interval.
- R-squared and residual volatility.
- Newey-West or similar autocorrelation-robust standard errors when returns overlap or holdings persist.
- Sector contribution and single-name contribution.
- Leave-one-sector, leave-one-year, and leave-one-top-winner sensitivity.

Interpretation standard: if active return is mostly explained by known factors, call it factor exposure, not proprietary alpha. That can still be useful, but it changes the claim.

### 3.5 Acceptance criteria

Phase 6 should not use a single success criterion such as Sharpe > 1.0. A strategy variant is acceptable for Phase 7 paper simulation only if all gates below pass:

1. **Dataset gate:** all point-in-time, corporate-action, benchmark, factor, and cost-model requirements pass.
2. **Ablation gate:** Phase 1 base, Phase 4 sector-aware, and Phase 5 signal-scored variants are reported separately. The Phase 5 variant must improve risk-adjusted or drawdown-adjusted performance out-of-sample after costs, not merely in-sample.
3. **Benchmark gate:** after costs, the chosen variant has non-negative active return versus the primary broad-market benchmark and the relevant style benchmark over the final holdout. If it fails one benchmark, the report must explain why the benchmark is inappropriate; otherwise it fails.
4. **Risk gate:** max drawdown and drawdown duration are not materially worse than the benchmark set unless explicitly accepted as a user risk preference.
5. **Cost gate:** performance remains non-negative under conservative spread/impact assumptions and after two-sided turnover costs.
6. **Concentration gate:** no single name, sector, regime, or year explains the majority of active return. If it does, the result is fragile and cannot be the headline evidence.
7. **Candidate-count gate:** median eligible candidate count, average gross exposure, and cash drag are reported. If the strategy spends most of the backtest below the minimum candidate count, it can remain a scanner but not graduate as a portfolio strategy.
8. **Operational gate:** the resulting basket can be traded under liquidity, participation, and concentration limits at the planned paper account size.

## 4. Portfolio and execution rules

### 4.1 Candidate-count handling and cash

The plan should use a deterministic portfolio algorithm:

1. Start with true fundamental passes only.
2. Apply Phase 5 ranking or timing only within that set unless testing a separately registered variant.
3. Remove names that fail data-quality, tradability, liquidity, sector, and corporate-action checks.
4. Compute capped equal weights:
   - `raw_weight = 1 / eligible_count`
   - `name_weight = min(raw_weight, max_name_weight)`
   - default `max_name_weight = 5%`
5. Apply sector cap, default 25%.
6. Apply correlated-cluster cap, default 15% for any group with pairwise 60-day correlation > 0.80 unless a sector-bet variant is explicitly registered.
7. Leave residual capital in cash or T-bills.

Consequences should be explicit:

- 2 eligible names under a 5% cap => 10% gross, 90% cash.
- 10 eligible names under a 5% cap => 50% gross, 50% cash.
- 20 or more eligible names can reach 100% gross if sector and correlation caps allow it.
- Unknown sector or missing liquidity data => reject, not “best effort.”

This is the cleanest way to resolve the current tension. It preserves the scanner’s honesty and prevents small candidate counts from silently creating concentrated portfolios.

### 4.2 Rebalancing and turnover

Recommended baseline:

- **Fundamental rebalance:** quarterly, because most fundamental data updates quarterly and annual revenue CAGR should not trigger daily churn.
- **Signal refresh:** daily or weekly for ranking diagnostics, but trades occur only on scheduled rebalance dates unless a risk exit fires.
- **No-trade bands:** do not trade for tiny weight drift; use a threshold such as 1% absolute weight change or 20% relative change.
- **Minimum hold:** at least one rebalance interval unless the name fails a hard risk gate, corporate-action gate, or data-integrity gate.
- **Turnover cap:** log and cap expected turnover per rebalance. If the candidate list churns above the cap, the strategy should hold cash or rebalance partially rather than assuming unlimited low-cost turnover.
- **Cash return:** backtests should credit cash at a stated cash/T-bill proxy. Paper runs should separately report broker cash treatment.

### 4.3 Liquidity and capacity

The fixed `$25M` 20-day ADV threshold is a useful starter but incomplete. Add an account-size-dependent test:

- `planned_order_notional <= 1% of 20-day average dollar volume` for baseline.
- Stress check at `0.25% of ADV` for conservative capacity.
- Reject names whose minimum price, exchange, halt status, tradability, or volume history fails the policy.
- Report strategy capacity as the largest account size at which every rebalance can be executed without breaching participation, ADV, concentration, and cash constraints.

The liquidity threshold should therefore be:

`ADV20 >= max(25_000_000, planned_order_notional / participation_limit)`

where `participation_limit` defaults to `0.01` for the baseline.

### 4.4 Transaction costs and fill model

The current cost model direction is right but too optimistic if used alone. Improve it as follows:

- Apply costs on both entry and exit.
- Use side-aware spread: buys pay the ask side, sells hit the bid side.
- Use actual quoted spread if available; otherwise use liquidity/price tiers.
- Model market impact as a function of participation rate and ADV, not only shares/ADV.
- Stress costs at 2x and 4x the base spread/impact assumptions.
- Model next-open fills only if the signal timestamp is after the prior close and before the next open. Never use a close price that would not have been observable at decision time.
- Include open-gap risk: if orders are sent for next open, the fill model must use next-open price plus slippage, not prior close.
- Include partial-fill and unfilled-order behavior in paper execution.

Recommended base cost model:

- Commission: 1 bp notional placeholder, even if the paper broker is commission-free.
- Half-spread fallback:
  - 2.5 bps for very liquid large caps with ADV > $1B.
  - 5 bps for ADV $250M-$1B.
  - 10 bps for ADV $100M-$250M.
  - 20 bps for ADV $25M-$100M.
  - reject below $25M unless explicitly allowed by a small-account experiment.
- Market impact:
  - `impact_bps = impact_k * sqrt(order_notional / ADV20)`
  - baseline `impact_k = 25`; conservative `impact_k = 50`.
- Total cost per side:
  - `commission_bps + half_spread_bps + impact_bps`.

The exact constants can be debated, but the plan should require base and stressed cost reports. If the edge disappears under plausible costs, the strategy fails as an executable portfolio even if the scanner remains useful.

### 4.5 Paper execution controls

Phase 7 should treat the paper account as a risk-infrastructure rehearsal. Required controls:

- Long-only unless a separate shorting/margin policy is written.
- No leverage by default.
- Paper account must be positively identified as paper before any order logic runs.
- Broker tradability flags must be checked before order placement.
- Marketable-limit orders with price collars should be the preferred baseline; pure market orders may remain a diagnostic comparison.
- Every order must carry a deterministic client order ID to prevent duplicate submissions.
- Order state machine must handle submitted, accepted, partially filled, filled, canceled, expired, rejected, and replaced states.
- Stale data kill switch: no orders if price, quote, fundamentals, universe, or risk snapshot is older than policy.
- Reconciliation: target positions, broker positions, cash, open orders, and local ledger must reconcile before new orders.
- Independent fill estimate: log broker paper fill and modeled fill/cost side by side.
- Circuit breakers: rolling drawdown, daily loss, data failure, broker API failure, excessive rejection rate, excessive slippage, and reconciliation mismatch.

## 5. Failure gates

### 5.1 Backtest must fail closed when any of these occur

- Universe is not point-in-time for the claimed historical period.
- Fundamentals are not point-in-time or lack source/availability timestamps.
- Forward P/E source timestamp is missing.
- A trade decision uses data published after the decision timestamp.
- Price data lacks split/dividend/corporate-action adjustment.
- Delisting, merger, ticker change, cash consideration, share consideration, or spinoff event is unresolved for any held security.
- Benchmark or factor returns are missing or date-misaligned.
- Transaction costs are disabled for a run that reports headline performance.
- Signal parameters were tuned on the same period being reported.
- A variant was selected after viewing holdout results.
- Candidate-count policy is undefined.
- Portfolio weights breach name, sector, liquidity, or correlation caps.
- Cash treatment is undefined.
- Backtest produces negative or impossible cash, impossible fills, or trades in non-tradable securities.
- The run manifest is incomplete.

When a gate fails, the report may show diagnostic counts and the reason for failure, but it must suppress Sharpe, CAGR, max drawdown, active return, alpha, and “best variant” language.

### 5.2 Paper run must fail closed when any of these occur

- Broker environment cannot be verified as paper.
- Data snapshot is stale or source timestamps are missing.
- Any order would breach name, sector, liquidity, correlation, cash, or drawdown rules.
- Any symbol is not tradable at the broker.
- Local ledger and broker positions/cash do not reconcile.
- Duplicate client order IDs or repeated submissions are detected.
- Order rejection rate exceeds the policy threshold.
- Broker simulated fills deviate from the internal model beyond the configured tolerance.
- Circuit breaker is active.
- Risk-state file cannot be written before order submission.
- Kill switch file or manual halt flag is present.

Failure means “do not place new orders in paper,” not “ignore and continue because there is no live money.”

## 6. Tradeoffs rejected

- **Rejected: free historical yfinance backtest using current fundamentals.** It is not a weak backtest; it is a misleading one because it directly creates look-ahead bias.
- **Rejected: fully invested equal-weight baskets regardless of candidate count.** A 2-name list is a scanner output, not a diversified portfolio.
- **Rejected: technical indicators as unregistered overrides to fundamentals.** That would mutate the thesis without evidence.
- **Rejected: tuning RSI/MACD/MA parameters until a good chart appears.** This would contaminate Phase 5 before Phase 6 starts.
- **Rejected: using paper-trading P&L as proof of alpha.** Paper is operational evidence, not alpha evidence.
- **Rejected: one benchmark only.** The strategy can appear to beat SPY while merely expressing value, quality, equal-weight, sector, or cash timing exposure.
- **Rejected: market orders as the sole paper baseline.** They are acceptable as a diagnostic baseline, but marketable limits with collars better rehearse risk control.
- **Rejected: manual corporate-event patching as a clean 5-10 year backtest.** A manual log can support forward-from-snapshot or worst-case diagnostics, but a headline historical backtest needs systematic point-in-time event coverage.
- **Rejected: live-trading scope.** The plan can define pre-live risk gates without adding live execution to the roadmap.

## 7. Open decisions for the user

These are genuine strategy/risk choices, not implementation details:

1. **Cash-heavy discipline vs. relaxed concentration.** The current 5% name cap implies large cash positions when fewer than 20 names pass. The user should decide whether that is desired or whether a separate “concentrated discretionary review” mode should exist. Recommendation: keep the systematic portfolio cash-heavy.
2. **Primary benchmark.** Choose SPY/RSP if the strategy remains large-cap tilted; choose VTI/Russell 3000 style benchmarks if Phase 2 truly covers all US common stocks.
3. **Rebalance cadence.** Quarterly is the most natural fundamental cadence; monthly may fit technical timing but increases turnover and cost sensitivity.
4. **Phase 5 role.** Decide whether signals are a tie-breaker among passes, an entry/exit timing overlay, or a separate experimental strategy. Recommendation: tie-breaker first.
5. **Paid point-in-time data budget.** Without it, Phase 6 should be limited to forward-from-snapshot research and must not claim historical Sharpe/CAGR evidence.
6. **Minimum evidence standard before Phase 7.** Decide whether all Phase 6 gates must pass before paper orders, or whether Phase 7 may rehearse order plumbing with a deliberately non-evidence-labeled toy strategy. Recommendation: allow plumbing tests only with clear “not strategy validation” labels.
7. **Paper account size.** Liquidity, impact, and capacity rules depend on intended notional size.
8. **Drawdown tolerance.** The current 10% rolling 30-day drawdown breaker is a reasonable placeholder, but the user must decide whether the strategy should tolerate higher drawdown for higher expected return.

## 8. Git-diff style edits

The patches below are written for reintegration by a separate agent. They intentionally do not modify the plan directly here.

### 8.1 Add a claim-boundary invariant to §4.11

**Rationale:** The plan warns about misleading backtests, but the claim boundary should be visible before the roadmap. This prevents Phase 3 scanner output, Phase 6 research output, and Phase 7 paper output from being conflated.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 4.11 Design tensions and methodology gaps
 These are real conflicts inside the plan that the phases need to hold in mind
 rather than pretend away.
+
+### 4.11.1 Evidence and claim boundary invariant
+
+The scanner, backtester, and paper-execution simulator are allowed to make
+different claims. Keep these boundaries explicit in every report:
+
+- **Phase 3 scanner reports** may claim only that a ticker met the current
+  criteria on a named scan date using named data sources and source timestamps.
+  The terms "candidate" and "near miss" mean rule status, not expected return.
+  Scanner rankings are prioritization aids for manual review, not alpha
+  evidence.
+- **Phase 6 backtests** may report Sharpe, CAGR, drawdown, active return,
+  factor alpha, or "best variant" language only after the run passes the
+  point-in-time universe, point-in-time fundamentals, corporate-action,
+  benchmark, factor, and transaction-cost gates. If any gate fails, the run may
+  emit diagnostic counts and failure reasons only.
+- **Phase 7 paper execution** may claim operational readiness in a simulated
+  broker account only: sizing, order generation, risk rejection, broker
+  reconciliation, and circuit-breaker behavior. Paper P&L is not alpha evidence
+  and cannot override a failed Phase 6 evidence gate.
+
+Failure mode to avoid: a useful daily scanner slowly accumulating strategy
+language before the data substrate can support that language. The project value
+is highest when it says "this name meets the thesis today" until it can honestly
+say "this frozen strategy variant had out-of-sample, cost-adjusted evidence."
```

### 8.2 Strengthen §4.12 cross-phase dependencies

**Rationale:** The current dependency table is good but should add dependency gates that prevent Phase 6/7 from running ahead of source timestamps, run manifests, portfolio rules, and risk-state persistence.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 4.12 Cross-phase dependencies
 | **Phase 3 → Phase 6** | Historical scan snapshots | No snapshots means no replayable candidate history. |
+| **Phase 3 → Phase 6** | Immutable source timestamps for universe, fundamentals, forward P/E, prices, and scan creation | Without source availability timestamps, the backtester cannot prove that a rebalance decision did not use future information. |
 | **Phase 4 → Phase 5** | `SectorCriteria` shape | Signal scores must combine with sector-specific fundamentals, so the data shape must be stable first. |
 | **Phase 5 → Phase 6** | Which filter version is being backtested | Phase 6 must test Phase 1 base, Phase 4 sector-aware, and Phase 5 scored variants as separate ablations. |
+| **Phase 5 → Phase 6** | Preregistered signal registry: indicator definitions, parameters, combination rules, train/validation/test dates, and trial inventory | Otherwise indicator tuning contaminates the evidence and turns Phase 6 into an overfit chart search. |
+| **Phase 6 → Phase 7** | Dataset gate + out-of-sample, cost-adjusted evidence gate + portfolio construction policy | Paper execution before these gates is allowed only as broker-plumbing rehearsal, not as strategy validation. |
 | **Phase 6 → Phase 7** | Backtest validation with acceptable Sharpe / drawdown | Paper execution before validation risks rehearsing a strategy with no evidence. |
+| **Phase 6/7 shared** | Deterministic portfolio construction for small candidate counts, residual cash, name/sector/correlation caps, and turnover bands | Without this, a 2-name candidate list silently becomes a concentrated fully invested portfolio. |
+| **Phase 7 risk** | Persisted risk state, order ledger, broker reconciliation, stale-data checks, and kill switch | Paper trading is still risk infrastructure; if these fail, the simulator must halt new paper orders. |
```

### 8.3 Replace Phase 5 with a preregistered validation protocol

**Rationale:** Phase 5 currently names indicators but leaves too much room for parameter mining. This replacement preserves the intended starter indicators while making the research process auditable and keeping signals subordinate to the fundamental thesis unless explicitly tested as a separate variant.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 5 Roadmap / Phase 5 — Signal layer (research-only until indicators committed)
-### Phase 5 — Signal layer (research-only until indicators committed)
-
-**Blocking questions:**
-- **Indicator set?** Starter set is RSI(14), MACD(12,26,9), 20d/50d moving-
-  average crossover, and volume > 2x 20-day average.
-- **Momentum window?** Use 200-day regime as the main value-investor-compatible
-  trend filter; 20d/50d remains a timing overlay.
-- **Scoring?** Rank-based scoring by indicator quantile. ML is explicitly later
-  than Phase 5.
-- **How do signals combine with Phase 4 fundamentals?** `[NEEDS DECISION]`:
-  either `fundamental_pass * signal_score` or a minimum-of-fundamental/signal
-  score. Phase 6 will test both if the user does not choose.
-
-This phase remains **research-only** until the indicator set and combination
-rule survive validation. Provisional commitment (reclassify as ready-to-execute
-once validated):
-
-- **Indicators**: RSI(14), MACD(12,26,9), 20d/50d moving-average crossover,
-  volume > 2× 20-day average.
-- **Combination rule**: z-score each indicator and sum into a composite
-  momentum score. Rank candidates within the Phase 1 / Phase 4 pass list.
-- **Output**: a scored list (not binary pass/fail). Phase 6 backtests the
-  combined "fundamentals pass + top-N by signal score" portfolio.
-
-**Open question (blocks full execution)**: which filter does Phase 6 backtest —
-the Phase 1 fundamental pass, the Phase 4 per-sector pass, or the Phase 5
-scored combination? Commitment: **Phase 6 backtests all three** as ablation
-variants, with the Phase 5 combination as the headline number.
+### Phase 5 — Signal layer (research-only; preregister before tuning)
+
+**Purpose:** Phase 5 is a ranking/timing layer for names that already pass the
+fundamental thesis. It is not allowed to turn a failed fundamental screen into a
+candidate unless that override is registered as a separate experimental variant
+and labeled separately in Phase 6.
+
+**Blocking questions:**
+- **Indicator set?** **[READY AS LOCKED STARTER SET]** RSI(14), MACD(12,26,9),
+  20d/50d moving-average crossover, volume > 2x 20-day average, and a 200-day
+  regime filter.
+- **Momentum window?** **[READY]** 200-day regime is the main
+  value-investor-compatible trend filter; 20d/50d remains a timing/ranking
+  overlay.
+- **Scoring?** **[READY FOR VALIDATION]** rank or z-score indicators and combine
+  into a transparent composite, but only after the exact formula is recorded in
+  the signal registry.
+- **How do signals combine with Phase 4 fundamentals?** **[READY DEFAULT]**
+  signals rank true fundamental passes only. Alternative combinations are
+  separate strategy variants, not silent changes to candidate semantics.
+
+**Research registry requirement:** before any Phase 5 result is evaluated,
+create a `strategy_variant_id` entry recording:
+- fundamental base variant: Phase 1 base filter, Phase 4 sector-aware filter, or
+  another explicitly named variant;
+- indicator formulas and exact parameters;
+- signal timestamp convention and price fields used;
+- combination rule and whether the signal is rank-only, entry filter, exit
+  filter, or separate strategy variant;
+- eligible universe and data-quality exclusions;
+- rebalance cadence, hold rules, and turnover policy;
+- train/validation/test date ranges;
+- primary metrics and failure gates;
+- all variants tested, including rejected variants.
+
+**Anti-overfit rules:**
+- Do not tune RSI/MACD/MA/volume parameters on the same period later reported as
+  evidence.
+- Use chronological train/validation/test splits or walk-forward validation.
+- Keep a final holdout period that is evaluated once.
+- Embargo at least one holding period between model-selection and evaluation
+  windows when holdings overlap.
+- Report the full trial inventory. Do not present the best-looking variant
+  without listing the trials that failed.
+- ML remains out of scope for Phase 5.
+
+**Initial ablation variants for Phase 6:**
+- `V0_phase1_base`: Phase 1 fundamental pass only.
+- `V1_phase4_sector`: Phase 4 sector-aware fundamental pass only.
+- `V2_phase5_rank`: Phase 4 pass list ranked by locked signal score; portfolio
+  selects top names subject to caps and cash rules.
+- `V3_phase5_regime`: Phase 4 pass list plus 200-day regime entry/timing filter.
+
+**Output:** a scored list for manual review and later backtest replay. The
+output remains non-binary except for the underlying fundamental pass/fail flag.
+No Phase 5 output may be described as alpha evidence until Phase 6 validates the
+registered variant out-of-sample after costs.
```

### 8.4 Replace Phase 6 with an evidence-gated backtest harness

**Rationale:** Phase 6 needs stronger acceptance criteria, a formal dataset manifest, a narrower free-data fallback, deterministic portfolio rules, and a hard suppression rule for biased runs.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 5 Roadmap / Phase 6 — Backtest harness (needs research; blocked on Phases 2, 3, 5)
-### Phase 6 — Backtest harness (needs research; blocked on Phases 2, 3, 5)
-
-**Blocking questions:**
-- **Point-in-time fundamentals source?** Paid vendor for Phase 6 (Polygon/FMP or
-  similar). SEC EDGAR XBRL parsing is free but large enough to be its own
-  project.
-- **Portfolio construction?** Equal-weight baseline, cap-weight comparison,
-  inverse-volatility as a robustness check.
-- **Rebalance frequency?** Quarterly baseline, matching fundamental update
-  cadence.
-- **Hold period?** Hold until exit signal, max 1 year.
-- **Slippage and commissions?** Include a simple model in Phase 6: 10 bps
-  slippage, $0 commission baseline.
-- **Survivorship handling?** Prefer paid PIT universe data. If unavailable,
-  include delisted names with a -100% return on delisting date as worst-case.
-- **Look-ahead avoidance?** Daily snapshots from Phase 2 onward; historical
-  backfill requires paid point-in-time data.
-- **Signal-selection forward bias?** Use walk-forward validation or a 60/40
-  train/test split; do not tune indicators on the same period being reported.
-
-**Biases (unaddressed today, must be addressed before Phase 6 runs):**
-
-- **Survivorship bias** — the universe contains only tickers that exist today.
-  Running a 2020-2026 backtest against this universe excludes every
-  delisted/merged ticker (PARA, HES, X, MMC from §2.5.4 alone). Estimated
-  impact: **+1 to +4% annualized return inflation** depending on the decade.
-  **Mitigation commitment**: Phase 6's headline historical backtest requires a
-  point-in-time universe source (CRSP, Compustat, or equivalent paid vendor).
-  If paid PIT data is not available, Phase 6 may only run an experimental
-  forward-from-snapshot test using Phase 2's `data/universe/YYYY-MM-DD.csv`
-  files plus a manual `data/corporate_events.csv` delisting log; delisted names
-  receive a `-100%` return shock on the delisting date unless a successor/cash
-  consideration is documented.
-
-- **Look-ahead bias** — yfinance returns today's fundamentals. Filtering a 2020
-  trade using 2026 earnings visibility is cheating. **Mitigation commitment**:
-  from Phase 2 onward, store daily immutable fundamental snapshots with
-  `valid_from_date` and `created_ts`. Backtests must call
-  `DataSource.fetch_fundamentals(ticker, asof=date)` and
-  `fetch_income_history(..., asof=date)`; using today's `fetch_metrics` inside
-  Phase 6 is a test failure, not a fallback.
-
-- **Corporate-action handling** — mergers, splits, spinoffs invalidate naive
-  ticker-level price series. §2.5.4 surfaced four such cases in five months.
-  **Mitigation commitment**: maintain `data/corporate_events.csv` with
-  `ticker,date,event_type,successor,cash_consideration,share_ratio,source_url`.
-  Phase 6 applies the event adjustment before computing returns; any backtest
-  interval containing an unhandled event fails closed and reports the missing
-  event instead of returning performance numbers.
-
-**Phase 6 cannot produce honest Sharpe / DD / CAGR numbers without all three
-mitigations.** This is explicit: a backtest shipped before the mitigations
-is worse than no backtest, because it will look believable.
-
-**Metrics to report (once mitigations are in):**
-- CAGR, max drawdown, Sharpe, hit rate (baseline absolute).
-- Active return vs. SPY and vs. Russell 1000 Value (style-matched).
-- Factor-attribution regression (Fama-French 5-factor) to separate factor
-  beta from residual.
-- Turnover, transaction-cost drag, average daily dollar volume, and estimated
-  capacity so returns are not reported without tradability context.
-
-**Replay scope**: 5-10 years, monthly rebalance, fundamental snapshot as of
-each month-end.
+### Phase 6 — Backtest harness and evidence gate (needs research; blocked on Phases 2, 3, 5)
+
+**Purpose:** Phase 6 decides whether a scanner rule is merely useful for manual
+review or has enough cost-adjusted, out-of-sample evidence to rehearse as a
+paper portfolio. It is an evidence gate, not a chart generator.
+
+**Blocking questions:**
+- **Point-in-time fundamentals source?** **[NEEDS DECISION / LIKELY PAID]**
+  Phase 6 headline historical performance requires paid or otherwise reliable
+  point-in-time fundamentals, point-in-time universe membership, delisting data,
+  and corporate-action handling. SEC EDGAR XBRL can support some trailing
+  metrics but does not provide consensus forward P/E and is large enough to be
+  its own project.
+- **Free-data fallback?** **[READY POLICY]** free data may support only
+  forward-from-snapshot replay beginning when Phase 2/3 snapshots exist. Do not
+  backfill old yfinance fundamentals or apply today's fundamentals to old
+  trades.
+- **Portfolio construction?** **[READY BASELINE]** capped equal-weight with
+  residual cash, max 5% per name, max 25% per sector, correlation cap, and no
+  forced full investment.
+- **Rebalance frequency?** **[READY BASELINE]** quarterly for fundamental
+  portfolios; monthly and annual are robustness checks. Daily signal refresh is
+  diagnostic unless a registered variant says otherwise.
+- **Hold period?** **[READY BASELINE]** hold until next rebalance unless a hard
+  risk/data/corporate-action exit fires; max 1 year is a robustness variant, not
+  the only rule.
+- **Slippage and commissions?** **[READY BASELINE]** two-sided commission,
+  spread, and impact model with base and stressed cost assumptions.
+- **Signal-selection forward bias?** **[READY POLICY]** use the Phase 5
+  preregistered train/validation/test or walk-forward protocol. No tuning on the
+  period reported as evidence.
+
+**Dataset eligibility manifest:** every Phase 6 run must write a manifest with:
+- strategy variant ID and code/data version;
+- universe source and point-in-time membership method;
+- fundamental source, metric availability timestamps, and filing/vendor lag;
+- forward P/E source and timestamp policy;
+- price source, adjustment policy, and total-return treatment;
+- corporate-action source and unresolved-event count;
+- benchmark set and return type;
+- factor dataset and frequency;
+- transaction-cost model version;
+- rebalance calendar and signal timestamp convention;
+- portfolio construction policy;
+- all exclusions and failure gates.
+
+**Bias gates:**
+- **Survivorship bias:** headline historical performance requires a
+  point-in-time universe including inactive, merged, renamed, and delisted
+  securities. If unavailable, run forward-from-snapshot only and suppress
+  headline Sharpe/CAGR/DD/active-return claims.
+- **Look-ahead bias:** every decision must use only data available before the
+  decision timestamp. Missing `available_ts`, `created_ts`, or filing/vendor lag
+  is a test failure.
+- **Corporate actions:** any unresolved merger, split, spinoff, delisting, cash
+  consideration, or share consideration affecting a held security fails the run
+  closed. Do not approximate silently.
+
+**Portfolio construction:** use the Phase 6/7 shared policy:
+- start with true fundamental passes;
+- apply registered signal ranking/timing only inside that set unless testing a
+  separately labeled override variant;
+- reject names with missing sector, missing liquidity, missing price, unhandled
+  corporate events, or failed tradability checks;
+- set `raw_weight = 1 / eligible_count` and
+  `target_weight = min(raw_weight, 0.05)`;
+- enforce max 25% per sector and correlated-cluster caps;
+- leave residual capital in cash/T-bills;
+- report eligible count, gross exposure, cash weight, turnover, and cash drag at
+  every rebalance.
+
+**Benchmarks:** report total-return performance versus:
+- broad-market benchmark: SPY or VTI depending on final universe breadth;
+- equal-weight benchmark: RSP or an internally constructed equal-weight eligible
+  universe;
+- style benchmark: Russell 1000 Value / IWD / IVE or broader value benchmark if
+  the universe includes smaller names;
+- sector-neutral internal benchmark;
+- cash/T-bill benchmark for residual cash.
+
+**Factor attribution:** run monthly factor attribution against Fama-French
+5-factor plus momentum where data is available. Report factor betas, alpha,
+t-stat/confidence interval, R-squared, residual volatility, sector contribution,
+single-name contribution, and leave-one-year / leave-one-sector / leave-one-top-
+winner sensitivity. If returns are explained by factor exposure, label them as
+factor exposure, not unique alpha.
+
+**Transaction costs and capacity:** report base and stressed cost results:
+- commission placeholder: 1 bp notional per side;
+- spread cost: actual quote spread if available, otherwise liquidity-tiered
+  half-spread;
+- market impact: `impact_bps = impact_k * sqrt(order_notional / ADV20)` with
+  baseline and conservative `impact_k` values;
+- liquidity gate: `ADV20 >= max(25_000_000, planned_order_notional / 0.01)`;
+- reject trades above participation limits;
+- report estimated strategy capacity.
+
+**Acceptance criteria before Phase 7 strategy paper run:**
+- dataset eligibility manifest complete;
+- all bias gates pass;
+- Phase 1, Phase 4, and Phase 5 variants reported as ablations;
+- final holdout performance is shown separately from training/validation;
+- after costs, active return is non-negative versus the primary broad-market and
+  relevant style benchmark, or the report explicitly fails the variant;
+- drawdown, turnover, and cost sensitivity are acceptable under user-selected
+  risk limits;
+- no single name, sector, year, or regime explains most of active return;
+- candidate-count distribution supports the claimed portfolio use case;
+- liquidity/capacity supports the intended paper account size.
+
+**Fail-closed rule:** if any eligibility, bias, portfolio, benchmark, factor, or
+cost gate fails, the run may print diagnostics and failure reasons only. It must
+not print headline Sharpe, CAGR, max drawdown, active return, factor alpha, or
+"best strategy" language.
+
+**Replay scope:** 5-10 years only when point-in-time data exists. Otherwise use
+forward-from-snapshot replay from the first immutable snapshot date and label it
+experimental.
```

### 8.5 Replace Phase 7 with paper-execution risk infrastructure

**Rationale:** The current Phase 7 commitments are directionally good but still treat market orders and fixed slippage too casually. This replacement makes paper trading a risk-system rehearsal, adds candidate-count/cash behavior, and separates broker paper fills from an independent execution model.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 5 Roadmap / Phase 7 — Execution simulation (needs research)
-### Phase 7 — Execution simulation (needs research)
-
-**Blocking questions:**
-- **Broker?** Alpaca for Phase 7; Interactive Brokers only if global assets or
-  more realistic routing become necessary.
-- **Order types?** Market orders only for the baseline.
-- **Fill model?** Next-open fill with 10 bps slippage.
-- **Slippage model?** Fixed 10 bps until scale matters; add spread/impact tiers
-  after the first paper run.
-- **Commissions?** Alpaca = $0 for US equities; keep a 1 bp placeholder in the
-  simulator so costs are not forgotten.
-- **Success criterion?** `[NEEDS DECISION]`: Sharpe > 1.0 over 5 years, positive
-  active return, max drawdown limit, or a user-defined blend.
-
-Provisional commitments (reclassify to ready-to-execute once validated):
-
-- **Broker**: **Alpaca paper trading** — free, REST-simple, equities-only.
-  Interactive Brokers reserved as Phase 7.5 if wider asset classes are needed.
-- **Order types**: market orders only in Phase 7; limit-order logic is Phase 8.
-- **Transaction-cost model** (see §4.11):
-  - Commission: 1 bp of notional (placeholder; Alpaca paper is commission-free
-    but we model a commission anyway so the sim generalizes to live).
-  - Bid-ask spread: half-spread of 5 bps for S&P 500 names, 20 bps below.
-  - Market impact: `impact_bps = 10 * sqrt(order_shares / avg_daily_volume)`.
-- **Position sizing**: equal-weight across candidates, **max 5% per name** and
-  **max 25% per sector**.
-- **Minimum liquidity filter**: reject names with 20-day average dollar volume
-  below `$25M` before order simulation; revisit threshold when account size is
-  known.
-- **Correlation check**: avoid portfolios where any pair has 60-day return
-  correlation > 0.80 unless the basket is explicitly a sector bet.
-- **Risk circuit breaker**: if rolling 30-day drawdown > 10%, halt new entries
-  and reduce gross exposure by 50% until drawdown recovers above -5%.
-
-Live trading is explicitly **not** on this roadmap — only after a multi-month
-forward test with the paper account.
+### Phase 7 — Paper execution simulation and risk infrastructure (needs research)
+
+**Purpose:** Phase 7 rehearses order generation, sizing, broker-paper routing,
+ledger reconciliation, fill logging, and risk controls. Paper P&L is not alpha
+evidence and cannot override a failed Phase 6 evidence gate.
+
+**Blocking questions:**
+- **Broker?** **[READY DEFAULT]** Alpaca paper trading for Phase 7 because it is
+  REST-simple and equities-oriented. Interactive Brokers remains a Phase 7.5
+  alternative if broader instruments, richer order types, or more realistic
+  routing tests become necessary.
+- **Order types?** **[REVISE BASELINE]** use marketable limit orders with price
+  collars as the main baseline; keep market orders as a diagnostic comparison.
+- **Fill model?** **[READY BASELINE]** signal after close -> next regular-session
+  open plus side-aware spread/impact. Log both broker paper fill and independent
+  modeled fill.
+- **Slippage model?** **[READY BASELINE]** two-sided commission + spread + impact
+  with base and stressed assumptions. Fixed 10 bps may remain only as a legacy
+  comparison.
+- **Commissions?** **[READY]** keep 1 bp notional placeholder in the simulator
+  even if the chosen paper broker is commission-free.
+- **Success criterion?** **[NEEDS USER DECISION]** paper success should combine
+  operational reliability, risk-rule compliance, reconciliation accuracy,
+  slippage-vs-model bounds, and forward performance versus benchmark. Do not use
+  paper Sharpe alone.
+
+**Preconditions for a strategy paper run:**
+- Phase 6 evidence gate passed for the exact strategy variant, or the run is
+  explicitly labeled broker-plumbing rehearsal with no strategy-validity claim.
+- Paper account size is declared.
+- Portfolio construction policy is fixed: capped equal weight, residual cash,
+  max 5% per name, max 25% per sector, correlation cap, and liquidity gate.
+- Cost model is fixed.
+- Risk-state persistence, order ledger, and reconciliation are implemented.
+
+**Broker/environment controls:**
+- Verify the account is a paper/simulated account before any order logic runs.
+- Long-only and no leverage by default.
+- Check broker tradability flags, exchange, asset status, and fractional-share
+  support if fractional sizing is used.
+- Use deterministic client order IDs and reject duplicate submissions.
+- Maintain local order state: submitted, accepted, partially filled, filled,
+  canceled, expired, rejected, and replaced.
+- Reconcile local target positions, broker positions, cash, open orders, and
+  ledger before placing new orders.
+
+**Position sizing and candidate-count policy:**
+- If 0 candidates pass, hold cash.
+- If 1-19 candidates pass, use capped equal weight and leave residual cash.
+- If 20+ candidates pass, the portfolio may reach 100% gross only if sector,
+  correlation, and liquidity caps allow it.
+- Never scale a small candidate set above caps to force full investment.
+
+**Liquidity and capacity:**
+- Reject names with `ADV20 < max(25_000_000, planned_order_notional / 0.01)`.
+- Reject orders exceeding the configured participation limit.
+- Reject symbols with stale price/volume data, halted status, failed tradability,
+  or unresolved corporate action.
+
+**Transaction-cost and fill logging:**
+- For every order, log decision timestamp, signal snapshot ID, intended side,
+  intended notional, ADV20, expected spread, expected impact, expected modeled
+  fill, broker paper fill, realized paper slippage, and reason for any rejection.
+- Compare broker paper fills to the internal fill model. If divergence exceeds
+  policy, halt new entries and investigate rather than treating favorable paper
+  fills as free edge.
+
+**Risk circuit breakers:**
+- Rolling 30-day drawdown > 10%: halt new entries and reduce gross exposure by
+  50% until drawdown recovers above -5%.
+- Daily paper loss > user-defined threshold: halt new entries for the day.
+- Stale data or missing source timestamp: no orders.
+- Broker API failure or excessive order rejection rate: no new orders.
+- Reconciliation mismatch: no new orders.
+- Kill-switch file or manual halt flag present: no new orders.
+
+**Paper success report:**
+- operational uptime and missed-run count;
+- order rejection/cancel/partial-fill statistics;
+- broker-fill vs modeled-fill slippage;
+- realized turnover and cost drag;
+- candidate-count distribution and average cash weight;
+- risk-limit breaches and circuit-breaker events;
+- forward performance versus chosen benchmark, clearly labeled as paper/forward
+  observation, not proof of live alpha.
+
+Live trading remains explicitly **out of scope**. A pre-live checklist may be
+kept as a risk document, but it is not a roadmap commitment to trade live.
```

### 8.6 Add a pre-live checklist without adding live scope

**Rationale:** The user requested a concrete pre-live checklist while keeping live trading out of scope. This patch adds the checklist as a non-roadmap risk gate.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 5 Roadmap / after Phase 7
+### Phase 7.9 — Pre-live checklist (risk gate only; live trading remains out of scope)
+
+This checklist exists to prevent accidental scope creep. Passing it does not
+authorize live trading; failing it means live trading must not be considered.
+
+- Phase 6 evidence gate passed for the exact frozen strategy variant.
+- At least one multi-month forward paper run completed with no unresolved risk,
+  reconciliation, or data-integrity incidents.
+- Paper run used the same universe, portfolio construction, cost model, and risk
+  limits intended for any later review.
+- Broker environment, order IDs, order state machine, local ledger, cash, and
+  positions reconciled consistently.
+- Independent fill model and broker paper fills were compared and unfavorable
+  differences were understood.
+- Drawdown, daily-loss, stale-data, liquidity, sector, name, correlation,
+  duplicate-order, and manual kill-switch controls were tested.
+- Corporate-action and delisting handling was tested on historical or simulated
+  events.
+- Capacity at intended account size was documented under base and stressed cost
+  assumptions.
+- Monitoring, alerting, incident log, and rollback procedure were documented.
+- User explicitly re-approved risk limits, benchmarks, account size, and maximum
+  acceptable drawdown.
+
+Until this checklist is externally reviewed and explicitly approved, the project
+remains scanner/backtest/paper-simulation only.
```

### 8.7 Replace §7.9 financial pitfalls with failure-gated pitfalls

**Rationale:** The current §7.9 table is useful but should explicitly say when metrics must be suppressed. This prevents a biased run from printing attractive numbers with a footnote.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 7.9 Financial pitfalls
-### 7.9 Financial pitfalls
-
-These are silent corruptors of Phase 6 backtest results and must stay visible in
-the testing and implementation plan:
-
-| Pitfall | Manifestation here | Mitigation |
-|---|---|---|
-| **Survivorship bias** | Universe is 200 surviving large-caps. Backtesting on them inflates returns by 1-4%/year. | Point-in-time universe snapshots (paid data) OR manual delisting log with return adjustment. |
-| **Look-ahead bias** | yfinance returns today's fundamentals; no historical P/E. Running filter against 2020 trade with 2026 data is pure look-ahead. | Snapshot fundamentals daily from Phase 2 onward; backtest queries `fundamentals_at(ticker, date)`. |
-| **Corporate actions** | PARA→PSKY, HES→delisted, X→delisted, MMC→unknown already happened in 5 months. Phase 6 5-10y window will have more. | `data/corporate_events.csv` with ticker/date/type/successor; backtest applies adjustments per event. |
-| **Point-in-time data integrity** | yfinance data is mutable (Yahoo updates/corrects retroactively). | Snapshot with `valid_from_date` + `created_ts` and never overwrite. |
-| **Currency** | All tickers assumed USD. ADRs can quote differently. | Validator already filters non-US exchanges; add explicit currency assertion. |
+### 7.9 Financial pitfalls and fail-closed test gates
+
+These are silent corruptors of Phase 6 backtest results. The mitigation is not a
+footnote; when the gate fails, Phase 6 must suppress headline performance
+numbers and print diagnostics only.
+
+| Pitfall | Manifestation here | Required gate | If gate fails |
+|---|---|---|---|
+| **Survivorship bias** | Universe contains current survivors unless Phase 2/paid PIT universe is used. | Rebalance-date universe includes active and inactive securities, delistings, mergers, ticker changes, and share classes. | No Sharpe/CAGR/DD/active return; forward-from-snapshot diagnostics only. |
+| **Look-ahead bias** | yfinance returns current fundamentals; historical P/E/forward P/E availability is unknown. | Every metric used in a decision has `available_ts` before the decision timestamp. | No historical performance numbers. |
+| **Forward-estimate leakage** | Forward P/E depends on analyst estimates and vendor timestamps. | Forward P/E source and timestamp are persisted; estimates are available before rebalance. | Exclude forward P/E variant or fail run. |
+| **Corporate actions** | Mergers, splits, spinoffs, delistings, cash/share consideration break ticker-level returns. | Held securities have resolved event treatment for the full interval. | Fail closed for the interval; report unresolved events. |
+| **Point-in-time data integrity** | Mutable vendor data can be corrected retroactively. | Snapshots are immutable and carry `created_ts`, source, and vendor/raw payload hash. | Diagnostic replay only. |
+| **Total-return omission** | Price-only returns miss dividends and distributions. | Backtest uses adjusted total-return data or explicitly models dividends. | Do not compare to total-return benchmarks. |
+| **Benchmark mismatch** | Strategy may load on value, equal-weight, sector, cash, or small-cap exposures. | Broad, equal-weight, style, sector-neutral, and cash benchmarks are reported. | No active-return claim. |
+| **Factor exposure mistaken for alpha** | P/E + growth + leverage filters can load on known factors. | Fama-French 5-factor plus momentum attribution or named alternative is reported. | Call result un-attributed; no alpha claim. |
+| **Small candidate concentration** | 2 passes can become a 50/50 book if weights are undefined. | Capped equal-weight, sector/correlation caps, and residual cash are implemented. | No portfolio backtest; scanner-only report. |
+| **Cost understatement** | Fixed 10 bps slippage can understate spread/impact and turnover drag. | Two-sided commission, spread, impact, turnover, and stressed-cost reports are enabled. | No executable-performance claim. |
+| **Liquidity/capacity overstatement** | Low-ADV names may look profitable but cannot absorb orders. | ADV/participation/capacity gates pass at intended account size. | Strategy cannot graduate to paper execution except plumbing tests. |
+| **Currency / instrument drift** | ADRs, preferreds, units, and non-USD securities can enter dynamic universe. | Instrument type, exchange, currency, and ADR/SPAC policy are persisted and checked. | Reject symbol or fail universe snapshot. |
```

### 8.8 Add a run-output suppression rule to Phase 6 metrics

**Rationale:** Even with the above replacement, this compact rule should appear wherever metrics are listed so report writers cannot miss it.

```diff
diff --git a/PLAN.md b/PLAN.md
--- a/PLAN.md
+++ b/PLAN.md
@@ Section 5 Roadmap / Phase 6 metrics to report
+**Metric suppression rule:** performance metrics are conditional outputs, not
+default outputs. If a run fails any bias, data, corporate-action, benchmark,
+factor, transaction-cost, or portfolio-construction gate, the report must replace
+Sharpe/CAGR/DD/active-return/alpha fields with `SUPPRESSED_GATE_FAILED` and list
+the failed gates. Do not print the numbers with a warning footnote.
```

## 9. Reviewer confidence

**High confidence:**

- Biased backtests are more dangerous than no backtest because they create credible-looking false evidence.
- Phase 5 needs preregistration and walk-forward/holdout discipline before indicators become part of a strategy narrative.
- Phase 6 should fail closed when point-in-time, survivorship, corporate-action, benchmark, factor, cost, or portfolio-construction gates fail.
- Small candidate counts must create cash-heavy portfolios under caps, not concentrated fully invested baskets.
- Paper trading should be treated as operational/risk infrastructure, not proof of alpha.

**Medium confidence:**

- The proposed default constants are reasonable starting points, not universal truths: max 5% per name, max 25% per sector, pairwise correlation threshold 0.80, 1% ADV participation, and the suggested spread/impact tiers.
- Quarterly rebalance is the natural default for a fundamental strategy, but monthly may be defensible if the user wants the technical overlay to matter more.
- Fama-French 5-factor plus momentum is the right first attribution stack; additional quality, low-volatility, sector, or q-factor models may be useful later.

**Assumptions and limits:**

- I reviewed the full canonical plan text provided in the prompt and treated it as the source of truth. I did not inspect implementation files, consistent with the workspace note that implementation files are not present in this snapshot.
- Broker-specific statements should be rechecked against official Alpaca and Interactive Brokers documentation immediately before Phase 7 implementation because paper-account features, data entitlements, order handling, and asset support can change.
- Data-vendor feasibility is not solved here. The plan still needs a user decision on paid point-in-time data versus a narrower forward-from-snapshot research path.
- The proposed git diffs are integration-ready markdown edits, not code changes.

## 10. Final self-check

- Read the whole canonical PLAN.md content provided, not only the highlighted anchors: **yes**.
- Prevented biased backtests from producing headline evidence: **yes; added fail-closed and metric-suppression rules**.
- Kept live trading out of scope while defining paper and pre-live risk gates: **yes**.
- Gave reintegration-ready replacement text and section-specific diffs: **yes**.
- Avoided implementation work and kept output to plan-review feedback: **yes**.
