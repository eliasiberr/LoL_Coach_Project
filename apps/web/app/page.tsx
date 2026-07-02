import { LayerZeroScope } from "@lol-coach/shared";
import {
  AuthPlaceholder,
  EvidenceList,
  MatchDetailDrawer,
  PrivacyControlList,
  ReviewAction,
  RiotDisclaimer,
  SectionLabel
} from "@lol-coach/ui";

const flow = [
  {
    title: "Import one match",
    body: "Start from a completed ranked game in any role and keep the review post-game only."
  },
  {
    title: "Find one moment",
    body: "Choose the most decisive reviewed moment before broad analysis."
  },
  {
    title: "Publish one card",
    body: "Show a verdict, one improvement, one positive, and cited evidence."
  },
  {
    title: "Carry one habit",
    body: "Track the next-game cue across the next three ranked games."
  }
];

const coachCardReport = {
  title: "Support objective setup break",
  timestamp: "18:42",
  primaryHabitId: "report-habit-support-vision-before-objective",
  supportLabel: "timeline_supported",
  limitation: "Timeline data shows recalls, deaths, lane timing, and objective timing. Wave state, exact spacing, target selection, mechanics, camera awareness, and intent stay unclaimed until VOD or player-POV evidence exists.",
  verdict:
    "You synced the reset, but waited until dragon setup had started to place first river vision, turning a clean support tempo window into a rushed face-check.",
  habit:
    "For the next 3 ranked games as support, 45 seconds before dragon, ask: is my first safe river ward line already placed?",
  positive:
    "You left base with your lane partner, which kept the rotation coordinated before the late vision setup.",
  primaryImprovement:
    "Move first, place the safe river ward line, then decide whether to hover mid or regroup for dragon."
};

const roleRankDepth = {
  role: "support",
  roleLabel: "Support",
  rankBand: "gold_platinum_emerald",
  rankBandLabel: "Gold/Platinum/Emerald",
  rankContextSource: "verified_riot_ranked_tier",
  rankContextSourceLabel: "Verified Riot ranked tier",
  coachingDepth: "moderate_role_pattern_specificity",
  coachingDepthLabel: "Moderate role pattern specificity",
  roleTaxonomyKey: "support_vision_denial_objective_ward_timing",
  habitPatternKey: "support_setup_vision_before_objective",
  sourceBoundary: "replay_world_vod_not_player_pov"
} as const;

const roleCoverageExamples = [
  {
    role: "top",
    label: "Top",
    taxonomyKey: "top_side_lane_pressure_objective_timing",
    habitPatternKey: "top_reset_or_hover_before_objective"
  },
  {
    role: "jungle",
    label: "Jungle",
    taxonomyKey: "jungle_objective_crossmap_farm_tradeoff",
    habitPatternKey: "jungle_reset_before_spawn_timer"
  },
  {
    role: "mid",
    label: "Mid",
    taxonomyKey: "mid_river_objective_jungle_entrance_skirmish",
    habitPatternKey: "mid_reset_before_objective_timer"
  },
  {
    role: "adc",
    label: "ADC",
    taxonomyKey: "adc_farm_retention_cs_reset_item_spike",
    habitPatternKey: "adc_reset_before_objective"
  },
  {
    role: "support",
    label: "Support",
    taxonomyKey: roleRankDepth.roleTaxonomyKey,
    habitPatternKey: roleRankDepth.habitPatternKey
  }
] as const;

const rankCalibrationStates = [
  {
    label: "Low",
    rankBand: "iron_bronze_silver",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "single_fundamental_plain_language"
  },
  {
    label: "Mid",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "moderate_role_pattern_specificity"
  },
  {
    label: "High",
    rankBand: "diamond_master",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "high_precision_tempo_information_execution"
  },
  {
    label: "Elite",
    rankBand: "grandmaster_challenger",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "intricate_evidence_backed_decision_tree"
  },
  {
    label: "Unknown",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "unknown",
    coachingDepth: "moderate_role_pattern_specificity"
  },
  {
    label: "User-declared",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "user_declared_unverified",
    coachingDepth: "moderate_role_pattern_specificity"
  }
] as const;

const entitlementScaffold = {
  surface: "layer_3_5_evidence_gap_packaging",
  freeCoachCard: "available",
  coreDepth: "internal_only",
  vodDepth: "selected_window_visual_confirmation_only",
  billingEnforcement: "not_started",
  billingPlaceholderState: "not_started",
  lockedSectionPreviewState: "visible_below_complete_card_and_habit",
  missingEvidenceCopyState: "state_backed_cta",
  publicPackagingState: "selected_window_visual_confirmation_only",
  replayRenderStateProof: "success_failure_fallback_limited_data_explained",
  publicVodCtaScope: "selected_window_visual_confirmation_only",
  visibleUpgradePrompt: true,
  layer25bPackagingVisible: true,
  reviewUnitLedger: "private_beta_hold_release_only",
  reviewUnitState: "private_beta_selected_window_hold",
  reviewUnitRequired: 1,
  stripeCheckoutState: "absent",
  paidCreditConsumptionState: "absent",
  futureCreditMapping: "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
} as const;

const partialResultPolicy = {
  completedPartial: true,
  limitedData: true,
  userAcceptanceRequired: true,
  reviewUnitRestoration: "automatic_for_technical_or_no_usable_review",
  reviewUnitConsumption: "only_after_user_accepts_usable_partial",
  nextActions: "accept_retry_fallback_timeline_or_release"
} as const;

const evidenceGapPackaging = [
  {
    key: "wave_state",
    findingSupportLabel: "timeline_supported",
    requiredSource: "replay_or_uploaded_vod",
    analyticsTrigger: "replay_upload_interest",
    copy:
      "Timeline data alone cannot judge wave state. Treat it as an evidence gap until replay or uploaded VOD can show the wave.",
    cta: "Add selected-window visual confirmation"
  },
  {
    key: "target_selection",
    findingSupportLabel: "stat_inferred",
    requiredSource: "replay_or_uploaded_vod",
    analyticsTrigger: "fallback_video_interest",
    copy:
      "Timeline data alone cannot confirm spacing or target selection. Keep those claims limited until visual evidence exists.",
    cta: "Attach same-window video when render cannot run"
  },
  {
    key: "spacing",
    findingSupportLabel: "timeline_supported",
    requiredSource: "replay_or_uploaded_vod",
    analyticsTrigger: "second_review_interest",
    copy:
      "If spacing remains the unanswered evidence gap, track demand for another selected-window review.",
    cta: "Track second selected-window review interest"
  },
  {
    key: "camera_awareness",
    findingSupportLabel: "limited_data",
    requiredSource: "uploaded_player_pov_vod",
    analyticsTrigger: "core_continuity_interest",
    copy:
      "Camera awareness, screen attention, cursor-visible mechanics, original player POV UI, comms, and intent require uploaded player-POV evidence.",
    cta: "Mark as player-POV evidence needed"
  }
] as const;

const lockedPreviews = [
  {
    key: "vod_confirmation",
    title: "VOD confirmation preview",
    copy:
      "Selected-window video can add proof for visible wave, spacing, and target-selection questions."
  },
  {
    key: "mistake_continuity",
    title: "Mistake continuity preview",
    copy:
      "Future habit memory will compare this mistake against later games after the beta memory layer opens."
  },
  {
    key: "controlled_followup",
    title: "Controlled follow-up preview",
    copy: "Later follow-up answers will stay scoped to reviewed evidence for this moment."
  }
] as const;

export default function Home() {
  const currentHabit = {
    id: coachCardReport.primaryHabitId,
    source: "report_embedded_primary_habit",
    role: roleRankDepth.role,
    rankBand: roleRankDepth.rankBand,
    rankContextSource: roleRankDepth.rankContextSource,
    coachingDepth: roleRankDepth.coachingDepth,
    roleTaxonomyKey: roleRankDepth.roleTaxonomyKey,
    patternKey: roleRankDepth.habitPatternKey,
    persistentAttempts: "not_started",
    text: coachCardReport.habit
  };
  const evidenceItems = [
    {
      label: "vod_confirmed",
      description:
        "The selected-window VOD clip supports the visible reset timing and dragon setup sequence for this reviewed moment.",
      clipTimestamp: "18:20-19:05",
      alignmentCopy:
        "Video 00:00:04-00:00:49 maps to game time 18:20-19:05 with strong selected-window alignment.",
      limitationCopy:
        "Replay-world VOD can support visible world state and actions, but camera awareness and screen attention still require uploaded player-POV evidence.",
      visibility: "private" as const,
      privacyControls: [
        {
          label: "Private by default",
          status: "active" as const,
          description:
            "Clip evidence stays scoped to this reviewed moment and is not public."
        },
        {
          label: "Delete reviewed source",
          status: "available" as const,
          description:
            "Disables clip retrieval, citations, signed URLs, and model context before cleanup finishes."
        }
      ]
    },
    {
      label: "timeline_supported",
      description: "Recall, death, objective, and lane event timing support this Coach Card."
    },
    {
      label: "limited_data",
      description:
        "Wave state, spacing, target selection, camera awareness, mechanics, and intent stay limited until the right visual evidence exists."
    }
  ];
  const privacyControls = [
    {
      label: "Delete reviewed sources",
      status: "available" as const,
      description: "Immediately disables retrieval, citations, sharing, and model context."
    },
    {
      label: "Request report export",
      status: "queued" as const,
      description: "Queues generated Coach Card and report data; download artifacts stay off until later gates."
    },
    {
      label: "Privacy settings",
      status: "available" as const,
      description: "Keeps coaching scoped to post-game reviewed evidence."
    }
  ];
  const selectedMatchFacts = [
    {
      label: "Resolved Riot ID",
      value: "ArcBolt#NA1"
    },
    {
      label: "PUUID status",
      value: "Resolved server-side for this import"
    },
    {
      label: "Queue and role",
      value: "Ranked Solo/Duo · Support · Rakan"
    },
    {
      label: "Eligibility filter",
      value: "Ranked role candidate"
    },
    {
      label: "Why these details are shown",
      value: "They explain the objective_vision_setup window at 18:20-19:05."
    }
  ];

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand" aria-label="AI League of Legends Coach">
          <strong>AI LoL Coach</strong>
          <span>Reviewed Moment + Habit Beta</span>
        </div>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · evidence-backed · all roles
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Coach Card report page"
        className="main"
        data-beta-readiness-report="required"
        data-beta-second-session-metric-key="second_session_import"
        data-beta-second-session-source="riot_import_jobs"
        data-billing-enforcement={entitlementScaffold.billingEnforcement}
        data-billing-placeholder-state={entitlementScaffold.billingPlaceholderState}
        data-coaching-depth={roleRankDepth.coachingDepth}
        data-core-depth={entitlementScaffold.coreDepth}
        data-entitlement-surface={entitlementScaffold.surface}
        data-free-coach-card={entitlementScaffold.freeCoachCard}
        data-future-credit-mapping={entitlementScaffold.futureCreditMapping}
        data-layer25b-packaging-visible={String(entitlementScaffold.layer25bPackagingVisible)}
        data-locked-section-preview-state={entitlementScaffold.lockedSectionPreviewState}
        data-missing-evidence-copy-state={entitlementScaffold.missingEvidenceCopyState}
        data-public-packaging-state={entitlementScaffold.publicPackagingState}
        data-public-vod-cta-scope={entitlementScaffold.publicVodCtaScope}
        data-provisional-review-units={String(entitlementScaffold.reviewUnitRequired)}
        data-replay-render-state-proof={entitlementScaffold.replayRenderStateProof}
        data-review-unit-ledger={entitlementScaffold.reviewUnitLedger}
        data-review-unit-state={entitlementScaffold.reviewUnitState}
        data-paid-credit-consumption-state={entitlementScaffold.paidCreditConsumptionState}
        data-rank-band={roleRankDepth.rankBand}
        data-rank-context-source={roleRankDepth.rankContextSource}
        data-stripe-checkout-state={entitlementScaffold.stripeCheckoutState}
        data-role={roleRankDepth.role}
        data-role-taxonomy-key={roleRankDepth.roleTaxonomyKey}
        data-ui="coach-card-page"
        data-visible-upgrade-prompt={String(entitlementScaffold.visibleUpgradePrompt)}
        data-vod-depth={entitlementScaffold.vodDepth}
        data-vod-source-boundary={roleRankDepth.sourceBoundary}
      >
        <section
          aria-labelledby="report-title"
          className="report-first"
          data-ui="coach-card-report"
        >
          <article
            aria-label="Coach Card"
            className="coach-card primary-report-card"
            data-beta-event-source="usage_events"
            data-beta-metric-key="coach_card_completion"
            data-beta-source-record-id="usage-coach-card-sample"
            data-coaching-depth={roleRankDepth.coachingDepth}
            data-habit-pattern-key={roleRankDepth.habitPatternKey}
            data-rank-band={roleRankDepth.rankBand}
            data-rank-context-source={roleRankDepth.rankContextSource}
            data-role={roleRankDepth.role}
            data-role-taxonomy-key={roleRankDepth.roleTaxonomyKey}
            data-ui="coach-card"
            data-vod-source-boundary={roleRankDepth.sourceBoundary}
          >
            <div className="report-heading" data-ui="reviewed-moment">
              <div>
                <SectionLabel className="eyebrow">Reviewed moment</SectionLabel>
                <h1 id="report-title">{coachCardReport.title}</h1>
              </div>
              <span className="timestamp">{coachCardReport.timestamp}</span>
            </div>

            <p
              aria-label="Coach verdict"
              className="verdict focusable-report-section"
              data-ui="coach-verdict"
              tabIndex={0}
            >
              {coachCardReport.verdict}
            </p>

            <div
              aria-label="Primary next-game habit"
              className="habit-callout focusable-report-section"
              data-ui="primary-next-game-habit"
              tabIndex={0}
            >
              <SectionLabel className="eyebrow">Next-three-games habit</SectionLabel>
              <ReviewAction className="habit-text">{coachCardReport.habit}</ReviewAction>
              <a className="habit-cta" data-ui="habit-commitment-cta" href="/current-habit">
                Commit to Current Habit
              </a>
            </div>

            <section
              aria-label="Evidence-backed positive behavior"
              className="report-positive focusable-report-section"
              data-ui="positive-behavior"
              tabIndex={0}
            >
              <h2>Positive behavior</h2>
              <p className="positive">{coachCardReport.positive}</p>
            </section>

            <div className="support-strip" data-ui="support-and-limitations">
              <span className="label">Support: {coachCardReport.supportLabel}</span>
              <span>{coachCardReport.limitation}</span>
              <a className="evidence-affordance" data-ui="evidence-affordance" href="#evidence-title">
                Open evidence drawer
              </a>
            </div>

            <section
              aria-labelledby="start-live-review-title"
              className="first-run-panel"
              data-sample-card-state="realistic_sample_card"
              data-ui="start-live-review-cta"
            >
              <SectionLabel className="eyebrow">Your first review</SectionLabel>
              <h2 id="start-live-review-title">Review one of your own ranked matches</h2>
              <p>
                This Coach Card is a realistic sample. Run a manual Riot ID
                lookup preview to build a real post-game card for any of the
                five roles.
              </p>
              <a className="habit-cta" data-ui="start-live-review-link" href="/review">
                Start your first review
              </a>
            </section>

            <section
              aria-labelledby="role-rank-depth-title"
              className="report-improvement"
              data-coaching-depth={roleRankDepth.coachingDepth}
              data-placement-state="below_primary_habit_and_positive_behavior"
              data-rank-band={roleRankDepth.rankBand}
              data-rank-context-source={roleRankDepth.rankContextSource}
              data-role={roleRankDepth.role}
              data-role-coverage={roleCoverageExamples.map((example) => example.role).join(",")}
              data-role-taxonomy-key={roleRankDepth.roleTaxonomyKey}
              data-rank-calibration-states={rankCalibrationStates
                .map((state) => `${state.label}:${state.rankContextSource}:${state.rankBand}`)
                .join(",")}
              data-ui="role-rank-depth-detail"
              data-vod-source-boundary={roleRankDepth.sourceBoundary}
            >
              <SectionLabel className="eyebrow">Role/rank depth</SectionLabel>
              <h2 id="role-rank-depth-title">
                {roleRankDepth.roleLabel} · {roleRankDepth.rankBandLabel}
              </h2>
              <p>
                {roleRankDepth.coachingDepthLabel} from {roleRankDepth.rankContextSourceLabel}.
                Replay-world VOD can confirm world-state timing here, not player camera or
                screen attention.
              </p>
              <div className="habit-detail-grid" aria-label="Role coverage examples">
                {roleCoverageExamples.map((example) => (
                  <section
                    className="habit-detail"
                    data-habit-pattern-key={example.habitPatternKey}
                    data-role={example.role}
                    data-role-taxonomy-key={example.taxonomyKey}
                    data-ui="role-coverage-example"
                    key={example.role}
                  >
                    <h3>{example.label}</h3>
                    <p>{example.taxonomyKey}</p>
                  </section>
                ))}
              </div>
              <div className="habit-detail-grid" aria-label="Rank calibration states">
                {rankCalibrationStates.map((state) => (
                  <section
                    className="habit-detail"
                    data-coaching-depth={state.coachingDepth}
                    data-rank-band={state.rankBand}
                    data-rank-context-source={state.rankContextSource}
                    data-ui="rank-calibration-state"
                    key={`${state.label}-${state.rankContextSource}`}
                  >
                    <h3>{state.label}</h3>
                    <p>{state.coachingDepth}</p>
                  </section>
                ))}
              </div>
            </section>

            <section
              aria-labelledby="missing-evidence-title"
              className="report-improvement"
              data-billing-placeholder-state={entitlementScaffold.billingPlaceholderState}
              data-locked-section-preview-state={entitlementScaffold.lockedSectionPreviewState}
              data-missing-evidence-copy-state={entitlementScaffold.missingEvidenceCopyState}
              data-public-packaging-state={entitlementScaffold.publicPackagingState}
              data-public-vod-cta-scope={entitlementScaffold.publicVodCtaScope}
              data-replay-render-state-proof={entitlementScaffold.replayRenderStateProof}
              data-support-label="limited_data"
              data-ui="missing-evidence-copy"
            >
              <h2 id="missing-evidence-title">Evidence gaps</h2>
              {evidenceGapPackaging.map((gap) => (
                <div
                  className="evidence-gap-row"
                  data-analytics-trigger={gap.analyticsTrigger}
                  data-beta-event-source={
                    gap.analyticsTrigger === "second_review_interest"
                      ? "layer_3_5_analytics_events"
                      : "replay_render_jobs"
                  }
                  data-beta-metric-key={
                    gap.analyticsTrigger === "second_review_interest"
                      ? "second_review_demand"
                      : "selected_window_rofl_render_proof"
                  }
                  data-finding-support-label={gap.findingSupportLabel}
                  data-gap-key={gap.key}
                  data-public-vod-cta-scope={entitlementScaffold.publicVodCtaScope}
                  data-required-source={gap.requiredSource}
                  data-ui="evidence-gap-cta"
                  key={gap.key}
                >
                  <p>{gap.copy}</p>
                  <a className="evidence-affordance" href="/replay-upload">
                    {gap.cta}
                  </a>
                </div>
              ))}
            </section>

            <section
              aria-label="Primary improvement"
              className="report-improvement"
              data-ui="primary-improvement"
            >
              <h2>Primary improvement</h2>
              <p>{coachCardReport.primaryImprovement}</p>
            </section>
          </article>

          <section
            aria-labelledby="habit-title"
            className="habit-panel"
            data-habit-id={currentHabit.id}
            data-habit-pattern-key={currentHabit.patternKey}
            data-habit-continuity="report_embedded_only_until_layer_4"
            data-habit-source={currentHabit.source}
            data-beta-event-source="practice_habits"
            data-beta-metric-key="habit_activation"
            data-beta-source-record-id="practice-habit-sample"
            data-coaching-depth={currentHabit.coachingDepth}
            data-persistent-attempts={currentHabit.persistentAttempts}
            data-rank-band={currentHabit.rankBand}
            data-rank-context-source={currentHabit.rankContextSource}
            data-role={currentHabit.role}
            data-role-taxonomy-key={currentHabit.roleTaxonomyKey}
            data-ui="current-habit-shell"
            id="current-habit"
          >
            <h2 id="habit-title">Current Habit</h2>
            <ReviewAction className="habit-text">{currentHabit.text}</ReviewAction>
            <a className="secondary-action" data-ui="current-habit-page-link" href="/current-habit">
              Open Current Habit
            </a>
          </section>

          <section
            aria-labelledby="review-unit-title"
            className="habit-panel"
            data-future-credit-mapping={entitlementScaffold.futureCreditMapping}
            data-limited-data={String(partialResultPolicy.limitedData)}
            data-paid-enforcement-active="false"
            data-partial-result-acceptance-required={String(
              partialResultPolicy.userAcceptanceRequired
            )}
            data-partial-result-next-actions={partialResultPolicy.nextActions}
            data-review-unit-restoration={partialResultPolicy.reviewUnitRestoration}
            data-provisional-review-units={String(entitlementScaffold.reviewUnitRequired)}
            data-review-unit-consumption={partialResultPolicy.reviewUnitConsumption}
            data-review-unit-state={entitlementScaffold.reviewUnitState}
            data-selected-window-completed-partial={String(partialResultPolicy.completedPartial)}
            data-ui="provisional-review-unit-message"
          >
            <h2 id="review-unit-title">Private beta review unit</h2>
            <p>
              One private beta review unit can hold a selected-window VOD review.
              Technical, policy, unsupported-patch, low-alignment, or no-usable-review
              outcomes release it automatically; partial or limited usable reviews ask
              for acceptance before the unit is used.
            </p>
          </section>

          <section
            aria-labelledby="layer35-packaging-title"
            className="habit-panel"
            data-billing-enforcement={entitlementScaffold.billingEnforcement}
            data-locked-preview-count={String(lockedPreviews.length)}
            data-locked-section-preview-state={entitlementScaffold.lockedSectionPreviewState}
            data-paid-credit-consumption-state={entitlementScaffold.paidCreditConsumptionState}
            data-placement-state="visible_below_complete_card_and_habit"
            data-stripe-checkout-state={entitlementScaffold.stripeCheckoutState}
            data-ui="layer35-packaging"
          >
            <SectionLabel className="eyebrow">Evidence depth</SectionLabel>
            <h2 id="layer35-packaging-title">More proof, same reviewed moment</h2>
            <p>
              These previews point to proof, precision, continuity, and controlled follow-up
              paths after this complete Coach Card and habit.
            </p>
            <div className="habit-detail-grid" aria-label="Locked evidence-depth previews">
              {lockedPreviews.map((preview) => (
                <section
                  className="habit-detail"
                  data-paid-enforcement-active="false"
                  data-preview-key={preview.key}
                  data-ui="locked-preview"
                  key={preview.key}
                >
                  <h3>{preview.title}</h3>
                  <p>{preview.copy}</p>
                </section>
              ))}
            </div>
          </section>

          <section
            aria-labelledby="beta-feedback-title"
            className="habit-panel"
            data-beta-event-source="user_feedback_on_findings"
            data-ui="beta-feedback"
          >
            <SectionLabel className="eyebrow">Feedback</SectionLabel>
            <h2 id="beta-feedback-title">Was this useful?</h2>
            <div className="habit-detail-grid" aria-label="Beta feedback">
              {[
                ["useful", "quality_feedback_useful"],
                ["wrong", "quality_feedback_wrong"],
                ["too generic", "quality_feedback_too_generic"],
                ["needs video", "quality_feedback_needs_video"],
                ["not actionable", "quality_feedback_not_actionable"]
              ].map(([label, metricKey]) => (
                <button
                  className="secondary-action"
                  data-beta-event-source="user_feedback_on_findings"
                  data-beta-metric-key={metricKey}
                  data-ui="beta-feedback-option"
                  key={metricKey}
                  type="button"
                >
                  {label}
                </button>
              ))}
            </div>
          </section>
        </section>

        <section className="hero" aria-labelledby="page-title">
          <div className="intro">
            <SectionLabel className="eyebrow">Reviewed Moment + Habit Beta</SectionLabel>
            <h1 id="page-title">One painful match. One Coach Card. One habit.</h1>
            <p>
              The first product surface stays focused on post-game review: import
              a completed ranked match for any role, identify one decisive reviewed
              moment, cite the evidence, and leave the player with a single
              next-game cue.
            </p>

            <section
              aria-labelledby="first-review-title"
              className="first-run-panel"
              data-sample-card-state="realistic_sample_card"
              data-ui="first-run-onboarding"
            >
              <SectionLabel className="eyebrow">First review</SectionLabel>
              <h2 id="first-review-title">Start your first review</h2>
              <p>Play first. Review after. Leave with one habit for next game.</p>
              <p className="citation">
                Free Coach Cards use Riot match and timeline data. They cannot confirm
                wave state, spacing, exact positioning, camera movement, or screen
                attention without compatible visual evidence.
              </p>
              <div className="action-row">
                <a className="secondary-action" data-ui="start-review-cta" href="#manual-preview-title">
                  Use Riot ID preview
                </a>
                <a className="secondary-action" data-ui="replay-upload-link" href="/replay-upload">
                  Add replay evidence
                </a>
              </div>
            </section>

            <div className="flow" aria-label="Reviewed moment loop">
              {flow.map((step) => (
                <div className="flow-item" key={step.title}>
                  <strong>{step.title}</strong>
                  <span>{step.body}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="review-stack" aria-label="Coach Card shell">
            <article
              aria-label="Selected review window"
              className="coach-card"
              data-ui="selected-review-window"
            >
              <div className="moment">
                <div>
                  <SectionLabel className="eyebrow">Selected review window</SectionLabel>
                  <h2>{coachCardReport.title}</h2>
                </div>
                <span className="timestamp">{coachCardReport.timestamp}</span>
              </div>

              <p className="verdict">{coachCardReport.verdict}</p>

              <div className="coach-grid">
                <div>
                  <h3>Primary improvement</h3>
                  <p>{coachCardReport.primaryImprovement}</p>
                </div>
                <div>
                  <h3>Positive behavior</h3>
                  <p className="positive">{coachCardReport.positive}</p>
                </div>
              </div>

              <MatchDetailDrawer
                className="match-detail-drawer"
                facts={selectedMatchFacts}
                summary="Only match facts that explain this selected review window are shown."
                title="Match details for selected window"
              />
            </article>

            <section className="privacy-panel" aria-labelledby="manual-preview-title">
              <div>
                <SectionLabel className="eyebrow">Unverified preview</SectionLabel>
                <h2 id="manual-preview-title">Manual Riot ID lookup preview</h2>
              </div>
              <p className="citation">
                Entering a Riot ID reviews the selected participant only. It does
                not verify account ownership or unlock durable memory, private
                coach chat, paid account history, shareable profiles, or
                VOD-to-account linking.
              </p>
              <ReviewAction className="habit-text">
                Public custom-match history stays hidden unless the relevant
                player opts in under the required model.
              </ReviewAction>
            </section>

            <section className="evidence-panel" aria-labelledby="evidence-title">
              <h2 id="evidence-title">Evidence Drawer</h2>
              <p className="citation">
                Claims remain qualified until source-backed evidence is attached.
              </p>
              <EvidenceList className="evidence-list" items={evidenceItems} />
            </section>

            <section className="privacy-panel" aria-labelledby="privacy-title">
              <div>
                <SectionLabel className="eyebrow">Privacy</SectionLabel>
                <h2 id="privacy-title">Controls</h2>
              </div>
              <PrivacyControlList className="privacy-list" items={privacyControls} />
              <RiotDisclaimer className="riot-disclaimer" />
            </section>
          </div>
        </section>
      </main>
    </div>
  );
}
