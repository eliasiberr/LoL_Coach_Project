import { describe, expect, it } from "vitest";
import {
  type ClaimEvidenceRef,
  type CoachingClaim,
  type CoachingFinding,
  type EvidenceItem,
  type PublicationQualityGateStage,
  type QualityCheck,
  type RawSourceSnapshot,
  type ReportEnvelope,
  type RoleRankContext,
  PublicationQualityGateChainIntegrityError,
  assertPublicationQualityGateChainIntegrity,
  coachCardQualityGateTestIdRegistry,
  coachingSchemaJsonSchemas,
  coachingDepthProfiles,
  citationShapeContracts,
  evidenceSourceTypes,
  evidenceScopeHasPlayerPov,
  expectedPublicationQualityGateManifest,
  futureLayerSchemaStubs,
  futureLayerSchemaStubKinds,
  isEvidenceBackedMajorFinding,
  l0ForbiddenFutureProductionTables,
  l4ForbiddenFutureProductionTables,
  l4ProductionSchemaObjects,
  l4SharedSchemaStubsOnly,
  publicationQualityGateStages,
  rankBandProductClasses,
  rankBandKeys,
  rankContextSources,
  renderedVodEvidenceHasIntegrityForVodConfirmed,
  roleKeys,
  runPublicationQualityGateChain,
  supportLabels,
  timelineCoachCardEvidenceSchemaVersion,
  timelineCoachCardFindingSchemaVersion,
  timelineCoachCardQualityCheckSchemaVersion,
  timelineCoachCardReportGeneratorVersion,
  timelineCoachCardReportSchemaVersion,
  timelineCoachCardSchemaVersionContract,
  validateTimelineCoachCardSchemaVersionContract,
  validateEvidenceSpineFinding,
  validateFirstCoachCardQualityGate,
  validateVodConfirmedClaimEvidence,
  validateRoleRankContext,
  validateReportEnvelope,
  vodConfirmedPrimaryEvidenceSourceTypes
} from "../src";

const defaultRoleRankContext: RoleRankContext = {
  role: "adc",
  rank_band: "gold_platinum_emerald",
  rank_context_source: "verified_riot_ranked_tier",
  rank_tier: "emerald",
  coaching_depth: coachingDepthProfiles.gold_platinum_emerald,
  visible_limits: []
};

function roleRankContext(overrides: Partial<RoleRankContext> = {}): RoleRankContext {
  return {
    ...defaultRoleRankContext,
    ...overrides
  };
}

const primaryTimelineRef: ClaimEvidenceRef = {
  id: "claim-evidence-ref-1",
  claim_id: "claim-1",
  finding_id: "finding-1",
  tenant_id: "tenant-1",
  user_id: "user-1",
  source_session_id: "source-session-1",
  evidence_item_id: "evidence-1",
  evidence_item_source_object_id: "source-object-1",
  ref_role: "primary",
  evidence_scope: "timeline",
  support_label: "timeline_supported",
  compatibility: {
    compatible: true,
    support_label: "timeline_supported",
    evidence_scope: "timeline",
    player_pov_required: false,
    player_pov_available: false,
    reason: "Riot timeline confirms death timing before objective spawn.",
    limitations: ["No VOD is available to confirm spacing or wave state."]
  },
  retrieval_allowed: true,
  model_context_allowed: true,
  source_deleted_at: null,
  role_rank_context: roleRankContext()
};

const primaryTimelineEvidence: EvidenceItem = {
  id: "evidence-1",
  tenant_id: "tenant-1",
  user_id: "user-1",
  source_session_id: "source-session-1",
  source_object_id: "source-object-1",
  evidence_scope: "timeline",
  source_type: "riot_timeline_event",
  citation_label: "Dragon death timing",
  summary: "Riot timeline shows death before dragon spawn.",
  source_uri: "s3://private/source-snapshots/timeline.json",
  source_hash: "sha256:timeline",
  source_lifecycle_status: "published",
  player_visibility: "player_visible",
  camera_perspective: "riot_timeline",
  game_time_start_ms: 920000,
  game_time_end_ms: 955000,
  video_time_start_ms: null,
  video_time_end_ms: null,
  retrieval_allowed: true,
  model_context_allowed: true,
  source_deleted_at: null,
  metadata: { riot_match_id: "NA1_123" }
};

function primaryVodRef(overrides: Partial<ClaimEvidenceRef> = {}): ClaimEvidenceRef {
  return {
    ...primaryTimelineRef,
    id: "claim-evidence-ref-vod",
    evidence_item_id: "evidence-vod",
    evidence_item_source_object_id: "source-object-vod",
    evidence_scope: "replay_world_vod",
    support_label: "vod_confirmed",
    compatibility: {
      compatible: true,
      support_label: "vod_confirmed",
      evidence_scope: "replay_world_vod",
      player_pov_required: false,
      player_pov_available: false,
      reason: "Replay-rendered VOD confirms visible world-state positioning.",
      limitations: ["Does not confirm original player camera attention."]
    },
    ...overrides
  };
}

function vodEvidence(overrides: Partial<EvidenceItem> = {}): EvidenceItem {
  return {
    ...primaryTimelineEvidence,
    id: "evidence-vod",
    source_object_id: "source-object-vod",
    evidence_scope: "replay_world_vod",
    source_type: "vod_segment",
    citation_label: "Rendered dragon setup clip",
    summary: "Rendered replay VOD shows the reviewed visible world-state moment.",
    source_uri: "s3://private/rendered-assets/dragon-setup.webm",
    source_hash: "sha256:rendered-clip",
    player_visibility: "world_visible",
    camera_perspective: "replay_world_vod",
    video_time_start_ms: 0,
    video_time_end_ms: 35000,
    metadata: {
      render_asset_sha256: "sha256:rendered-asset",
      render_alignment_confidence: 0.94,
      visible_clip: true
    },
    ...overrides
  };
}

function claim(overrides: Partial<CoachingClaim> = {}): CoachingClaim {
  return {
    id: "claim-1",
    finding_id: "finding-1",
    tenant_id: "tenant-1",
    user_id: "user-1",
    match_id: "match-1",
    claim_order: 1,
    claim_role: "fact",
    claim_type: "match_specific",
    claim_text: "The ADC died 31 seconds before dragon spawned.",
    support_label: "timeline_supported",
    confidence: 0.82,
    confidence_reason: "Timeline death and objective timestamps align.",
    limits: {
      known: ["Death time", "dragon spawn time"],
      inferred: ["death reduced setup time"],
      unknown: ["wave state", "exact spacing"]
    },
    evidence_refs: [primaryTimelineRef],
    role_rank_context: roleRankContext(),
    role_taxonomy_key: "adc_farm_retention_cs_reset_item_spike",
    habit_pattern_key: null,
    evidence_requirement: "timeline_ok",
    requires_vod: false,
    requires_local_log: false,
    hidden_information_risk: false,
    source_deleted_at: null,
    quality_status: "pass",
    publication_status: "published",
    ...overrides
  };
}

function finding(overrides: Partial<CoachingFinding> = {}): CoachingFinding {
  return {
    id: "finding-1",
    tenant_id: "tenant-1",
    user_id: "user-1",
    match_id: "match-1",
    reviewed_moment_id: "moment-1",
    category: "objective_setup",
    severity: "high",
    title: "Dragon setup death",
    what_happened: "You died shortly before dragon spawned.",
    why_it_matters: "Your team had to contest without its ADC.",
    better_play: "Reset earlier or give space until support arrives.",
    positive_feedback: "You grouped for the next objective.",
    repeatable_cue: "Before dragon, spend gold and arrive 30 seconds early.",
    data_limitations: ["No VOD is available for spacing."],
    claims: [claim()],
    primary_claim_id: "claim-1",
    role_rank_context: roleRankContext(),
    role_taxonomy_key: "adc_farm_retention_cs_reset_item_spike",
    overall_support_label: "timeline_supported",
    confidence: 0.82,
    quality_status: "pass",
    publication_status: "published",
    ...overrides
  };
}

function qualityCheck(overrides: Partial<QualityCheck> = {}): QualityCheck {
  return {
    id: "quality-check-1",
    tenant_id: "tenant-1",
    user_id: "user-1",
    check_id: "T-L0-CT-024",
    quality_check_schema_version: timelineCoachCardQualityCheckSchemaVersion,
    generator_version: "deterministic-validator.v1",
    status: "pass",
    error_code: null,
    reason: "Report envelope passed deterministic schema gate.",
    blocking: false,
    blocked_resource: null,
    report_id: "report-1",
    finding_id: null,
    claim_id: null,
    evidence_item_id: null,
    source_deleted_at: null,
    ...overrides
  };
}

function report(overrides: Partial<ReportEnvelope> = {}): ReportEnvelope {
  return {
    id: "report-1",
    tenant_id: "tenant-1",
    user_id: "user-1",
    match_id: "match-1",
    source_session_id: "source-session-1",
    report_schema_version: timelineCoachCardReportSchemaVersion,
    finding_schema_version: timelineCoachCardFindingSchemaVersion,
    evidence_schema_version: timelineCoachCardEvidenceSchemaVersion,
    quality_check_schema_version: timelineCoachCardQualityCheckSchemaVersion,
    generator_version: timelineCoachCardReportGeneratorVersion,
    input_digest: "sha256:inputs",
    supersedes_report_id: null,
    analysis_level: "timeline_only",
    reviewed_moment: {
      id: "moment-1",
      tenant_id: "tenant-1",
      user_id: "user-1",
      match_id: "match-1",
      review_window_id: "window-1",
      source_mode: "timeline_only",
      title: "Dragon setup death",
      coach_verdict: "You lost objective setup by dying before dragon.",
      primary_finding_id: "finding-1",
      positive_finding_id: "finding-positive",
      primary_habit_id: null,
      role_rank_context: roleRankContext(),
      role_taxonomy_key: "adc_farm_retention_cs_reset_item_spike",
      quality_status: "pass"
    },
    findings: [finding()],
    primary_finding_id: "finding-1",
    role_rank_context: roleRankContext(),
    data_receipt: {
      evidence_used: [primaryTimelineEvidence],
      evidence_missing: ["VOD for spacing and wave state"],
      limitations: ["Timeline-only review cannot confirm camera attention."],
      source_session_ids: ["source-session-1"],
      source_object_ids: ["source-object-1"],
      input_digest: "sha256:inputs"
    },
    primary_next_game_habit: {
      finding_id: "finding-1",
      claim_id: "claim-1",
      cue: "Dragon in 45 seconds",
      action: "Reset and arrive before river setup starts",
      duration: "next three ranked games",
      success_metric: "No death within 45 seconds before dragon",
      future_evidence_requirement: "Riot timeline can judge death timing; VOD can judge spacing.",
      role_rank_context: roleRankContext(),
      habit_pattern_key: "adc_reset_before_objective"
    },
    positive_behavior_status: "evidenced",
    quality_status: "pass",
    publication_status: "published",
    quality_checks: [qualityCheck()],
    source_deleted_at: null,
    ...overrides
  };
}

describe("T-L0-CT-024/T-L0-CT-025/T-L0-CT-028 evidence spine schemas", () => {
  it("exports JSON Schema descriptors for Python-side validators", () => {
    expect(coachingSchemaJsonSchemas.evidenceItem.required).toContain("source_session_id");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("support_label");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("evidence_refs");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("role_rank_context");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("claim_order");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("source_deleted_at");
    expect(coachingSchemaJsonSchemas.claimEvidenceRef.required).toContain("role_rank_context");
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toContain("claims");
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toContain("primary_claim_id");
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toContain("role_rank_context");
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toContain("data_receipt");
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toContain("role_rank_context");
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toContain("quality_checks");
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toContain("input_digest");
    expect(coachingSchemaJsonSchemas.qualityCheck.required).toContain("check_id");
    expect(coachingSchemaJsonSchemas.qualityCheck.required).toContain("blocking");
  });

  it("exports canonical role, rank, source, and depth contracts for all-role coaching", () => {
    expect(roleKeys).toEqual(["top", "jungle", "mid", "adc", "support"]);
    expect(rankBandKeys).toEqual([
      "iron_bronze_silver",
      "gold_platinum_emerald",
      "diamond_master",
      "grandmaster_challenger"
    ]);
    expect(rankContextSources).toEqual([
      "verified_riot_ranked_tier",
      "user_declared_unverified",
      "unknown",
      "test_fixture"
    ]);
    expect(rankBandProductClasses).toEqual({
      iron_bronze_silver: "low",
      gold_platinum_emerald: "mid",
      diamond_master: "high",
      grandmaster_challenger: "elite"
    });
    expect(Object.values(coachingDepthProfiles).map((profile) => profile.profile_key)).toEqual([
      "single_fundamental_plain_language",
      "moderate_role_pattern_specificity",
      "high_precision_tempo_information_execution",
      "intricate_evidence_backed_decision_tree"
    ]);
  });

  it("validates every supported role and rank-context source explicitly", () => {
    for (const role of roleKeys) {
      const result = validateRoleRankContext(
        roleRankContext({
          role,
          rank_context_source: "test_fixture",
          rank_tier: null,
          visible_limits: ["Fixture role/rank context."]
        })
      );

      expect(result.ok).toBe(true);
    }

    for (const [rank_band, rank_tier] of [
      ["iron_bronze_silver", "bronze"],
      ["gold_platinum_emerald", "emerald"],
      ["diamond_master", "master"],
      ["grandmaster_challenger", "challenger"]
    ] as const) {
      const result = validateRoleRankContext(
        roleRankContext({
          rank_band,
          rank_tier,
          coaching_depth: coachingDepthProfiles[rank_band],
          rank_context_source: "verified_riot_ranked_tier"
        })
      );

      expect(result.ok).toBe(true);
    }

    expect(
      validateRoleRankContext(
        roleRankContext({
          rank_context_source: "user_declared_unverified",
          rank_tier: "gold",
          visible_limits: ["Rank is user-declared and not verified by Riot account history."]
        })
      ).ok
    ).toBe(true);
    expect(
      validateRoleRankContext(
        roleRankContext({
          rank_context_source: "unknown",
          rank_tier: null,
          visible_limits: ["Rank is unknown; using conservative mid-depth defaults."]
        })
      ).ok
    ).toBe(true);
  });

  it("keeps claim-level support labels instead of inheriting one finding label", () => {
    const mixedFinding = finding({
      overall_support_label: "vod_confirmed",
      claims: [
        claim({
          id: "claim-vod",
          support_label: "vod_confirmed",
          evidence_refs: [
            {
              ...primaryTimelineRef,
              id: "claim-evidence-ref-vod",
              claim_id: "claim-vod",
              evidence_item_id: "evidence-vod",
              evidence_scope: "replay_world_vod",
              support_label: "vod_confirmed",
              compatibility: {
                compatible: true,
                support_label: "vod_confirmed",
                evidence_scope: "replay_world_vod",
                player_pov_required: false,
                player_pov_available: false,
                reason: "Replay-rendered VOD confirms visible positioning.",
                limitations: ["Does not confirm original player camera attention."]
              }
            }
          ]
        }),
        claim({ id: "claim-timeline", support_label: "timeline_supported" })
      ]
    });

    expect(mixedFinding.claims.map((item) => item.support_label)).toEqual([
      "vod_confirmed",
      "timeline_supported"
    ]);
  });

  it("records source scope, player visibility, and camera perspective on evidence items", () => {
    const evidence: EvidenceItem = {
      id: "evidence-1",
      tenant_id: "tenant-1",
      user_id: "user-1",
      source_session_id: "source-session-1",
      source_object_id: "source-object-1",
      evidence_scope: "replay_world_vod",
      source_type: "vod_segment",
      citation_label: "Dragon setup clip",
      summary: "Replay-rendered world VOD shows visible champion positions.",
      source_uri: "s3://private/rendered-assets/clip.webm",
      source_hash: "sha256:clip",
      source_lifecycle_status: "published",
      player_visibility: "world_visible",
      camera_perspective: "replay_world_vod",
      game_time_start_ms: 920000,
      game_time_end_ms: 955000,
      video_time_start_ms: 0,
      video_time_end_ms: 35000,
      retrieval_allowed: true,
      model_context_allowed: true,
      source_deleted_at: null,
      metadata: { patch: "15.9" }
    };

    expect(evidence.evidence_scope).toBe("replay_world_vod");
    expect(evidence.camera_perspective).not.toBe("uploaded_player_pov_vod");
    expect(evidence.player_visibility).toBe("world_visible");
  });

  it("requires claim evidence refs to carry durable scope and deletion gates", () => {
    expect(coachingSchemaJsonSchemas.claimEvidenceRef.required).toEqual([
      "id",
      "claim_id",
      "finding_id",
      "tenant_id",
      "user_id",
      "source_session_id",
      "evidence_item_id",
      "evidence_item_source_object_id",
      "ref_role",
      "evidence_scope",
      "support_label",
      "compatibility",
      "retrieval_allowed",
      "model_context_allowed",
      "source_deleted_at",
      "role_rank_context"
    ]);
  });

  it("requires coaching claims to carry source-scope, limits, and publication gates", () => {
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toEqual([
      "id",
      "finding_id",
      "tenant_id",
      "user_id",
      "match_id",
      "claim_order",
      "claim_role",
      "claim_type",
      "claim_text",
      "support_label",
      "confidence",
      "confidence_reason",
      "limits",
      "evidence_refs",
      "role_rank_context",
      "role_taxonomy_key",
      "habit_pattern_key",
      "evidence_requirement",
      "requires_vod",
      "requires_local_log",
      "hidden_information_risk",
      "source_deleted_at",
      "quality_status",
      "publication_status"
    ]);
  });

  it("requires coaching findings to carry reviewed-moment scope and primary claim ids", () => {
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toEqual([
      "id",
      "tenant_id",
      "user_id",
      "match_id",
      "reviewed_moment_id",
      "category",
      "severity",
      "title",
      "what_happened",
      "why_it_matters",
      "better_play",
      "positive_feedback",
      "repeatable_cue",
      "data_limitations",
      "claims",
      "primary_claim_id",
      "role_rank_context",
      "role_taxonomy_key",
      "overall_support_label",
      "confidence",
      "quality_status",
      "publication_status"
    ]);
  });

  it("keeps replay-world VOD distinct from player-POV evidence", () => {
    expect(evidenceScopeHasPlayerPov("replay_world_vod")).toBe(false);
    expect(evidenceScopeHasPlayerPov("replay_player_fog_vod")).toBe(false);
    expect(evidenceScopeHasPlayerPov("uploaded_player_pov_vod")).toBe(true);
  });

  it("retains raw source snapshots only while retention is allowed", () => {
    const snapshot: RawSourceSnapshot = {
      id: "snapshot-1",
      tenant_id: "tenant-1",
      user_id: "user-1",
      source_session_id: "source-session-1",
      source_type: "riot_timeline_event",
      source_uri: "s3://private/source-snapshots/timeline.json",
      payload_sha256: "abc123",
      captured_at: "2026-05-03T19:30:00Z",
      retention_allowed: true,
      source_deleted_at: null,
      payload: { riot_match_id: "NA1_123" }
    };

    expect(snapshot.retention_allowed).toBe(true);
    expect(snapshot.payload).toEqual({ riot_match_id: "NA1_123" });
  });

  it("requires report envelopes to carry revision, receipt, habit, and quality gates", () => {
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toEqual([
      "id",
      "tenant_id",
      "user_id",
      "match_id",
      "source_session_id",
      "report_schema_version",
      "finding_schema_version",
      "evidence_schema_version",
      "quality_check_schema_version",
      "generator_version",
      "input_digest",
      "supersedes_report_id",
      "analysis_level",
      "reviewed_moment",
      "findings",
      "primary_finding_id",
      "role_rank_context",
      "data_receipt",
      "primary_next_game_habit",
      "positive_behavior_status",
      "quality_status",
      "publication_status",
      "quality_checks",
      "source_deleted_at"
    ]);
  });

  it("requires quality checks to carry publication-blocking scope", () => {
    expect(coachingSchemaJsonSchemas.qualityCheck.required).toEqual([
      "id",
      "tenant_id",
      "user_id",
      "check_id",
      "quality_check_schema_version",
      "generator_version",
      "status",
      "error_code",
      "reason",
      "blocking",
      "blocked_resource",
      "report_id",
      "finding_id",
      "claim_id",
      "evidence_item_id",
      "source_deleted_at"
    ]);
  });

  it("exports the explicit L2 Coach Card schema-version contract", () => {
    expect(timelineCoachCardSchemaVersionContract).toEqual({
      report_schema_version: "l2.timeline-coach-card.v1",
      finding_schema_version: "l2.coaching-finding.v1",
      evidence_schema_version: "l2.evidence-ref.v1",
      quality_check_schema_version: "l2.quality-check.v1",
      generator_version: "timeline-coach-card-deterministic.v1",
      input_digest_required: true,
      supersedes_report_id_required: true,
      revision_policy: "new_revision_for_vod_or_local_log_enrichment"
    });
    expect(
      coachingSchemaJsonSchemas.timelineCoachCardSchemaVersionContract.properties
        .report_schema_version.const
    ).toBe(timelineCoachCardReportSchemaVersion);
    expect(
      coachingSchemaJsonSchemas.timelineCoachCardSchemaVersionContract.properties
        .finding_schema_version.const
    ).toBe(timelineCoachCardFindingSchemaVersion);
  });
});

describe("T-L0-CT-024 report envelope and quality-check invariant", () => {
  it("accepts a focused report with one reviewed moment, one primary finding, and one habit", () => {
    const result = validateReportEnvelope(report());

    expect(result.ok).toBe(true);
    expect(result.errors).toEqual([]);
  });

  it("blocks publication when the primary finding or habit link is missing", () => {
    const missingPrimary = validateReportEnvelope(report({ primary_finding_id: "missing" }));
    const habitMismatch = validateReportEnvelope(
      report({
        primary_next_game_habit: {
          ...report().primary_next_game_habit,
          finding_id: "finding-other"
        }
      })
    );

    expect(missingPrimary.ok).toBe(false);
    expect(missingPrimary.errors[0]?.error_code).toBe("report_without_primary_finding");
    expect(habitMismatch.ok).toBe(false);
    expect(habitMismatch.errors[0]?.error_code).toBe("primary_habit_finding_mismatch");
  });

  it("blocks pass reports with missing positive behavior or incomplete habits", () => {
    const missingPositive = validateReportEnvelope(report({ positive_behavior_status: "missing" }));
    const incompleteHabit = validateReportEnvelope(
      report({
        primary_next_game_habit: {
          ...report().primary_next_game_habit,
          success_metric: ""
        }
      })
    );

    expect(missingPositive.ok).toBe(false);
    expect(missingPositive.errors[0]?.error_code).toBe(
      "positive_behavior_missing_for_pass_report"
    );
    expect(incompleteHabit.ok).toBe(false);
    expect(incompleteHabit.errors[0]?.error_code).toBe("primary_habit_incomplete");
  });

  it("blocks deleted evidence and blocking quality checks before publication", () => {
    const deletedEvidence = validateReportEnvelope(
      report({
        data_receipt: {
          ...report().data_receipt,
          evidence_used: [
            {
              ...primaryTimelineEvidence,
              retrieval_allowed: false,
              source_deleted_at: "2026-05-03T20:45:00Z"
            }
          ]
        }
      })
    );
    const blockingQualityCheck = validateReportEnvelope(
      report({
        quality_checks: [
          qualityCheck({
            id: "blocking-check",
            status: "blocked",
            blocking: true,
            error_code: "unsupported_claim",
            reason: "Unsupported claim blocks publication.",
            blocked_resource: "coaching_claims"
          })
        ]
      })
    );

    expect(deletedEvidence.ok).toBe(false);
    expect(deletedEvidence.errors[0]?.error_code).toBe("report_evidence_source_disabled");
    expect(blockingQualityCheck.ok).toBe(false);
    expect(blockingQualityCheck.errors[0]?.error_code).toBe("unsupported_claim");
  });

  it("blocks report receipts whose input digest or quality-check scope drifts", () => {
    const digestMismatch = validateReportEnvelope(
      report({
        data_receipt: {
          ...report().data_receipt,
          input_digest: "sha256:other"
        }
      })
    );
    const qualityScopeMismatch = validateReportEnvelope(
      report({
        quality_checks: [qualityCheck({ report_id: "other-report" })]
      })
    );

    expect(digestMismatch.ok).toBe(false);
    expect(digestMismatch.errors[0]?.error_code).toBe("report_input_digest_mismatch");
    expect(qualityScopeMismatch.ok).toBe(false);
    expect(qualityScopeMismatch.errors[0]?.error_code).toBe("quality_check_scope_mismatch");
  });

  it("blocks timeline Coach Card schema-version drift", () => {
    const accepted = validateTimelineCoachCardSchemaVersionContract(report());
    const drifted = validateTimelineCoachCardSchemaVersionContract(
      report({
        report_schema_version: "report.v1",
        finding_schema_version: "finding.v1",
        input_digest: ""
      })
    );

    expect(accepted.ok).toBe(true);
    expect(drifted.ok).toBe(false);
    expect(drifted.errors.map((error) => error.error_code)).toEqual([
      "report_schema_version_mismatch",
      "finding_schema_version_mismatch",
      "missing_input_digest"
    ]);
  });

  it("blocks report quality checks that use a stale quality-check schema version", () => {
    const result = validateReportEnvelope(
      report({
        quality_checks: [
          qualityCheck({
            quality_check_schema_version: "quality_check.v1"
          })
        ]
      })
    );

    expect(result.ok).toBe(false);
    expect(result.errors.map((error) => error.error_code)).toContain(
      "quality_check_schema_version_mismatch"
    );
  });

  it("blocks structured role_rank_fit mismatches before publication", () => {
    const wrongRole = validateReportEnvelope(
      report({
        findings: [
          finding({
            role_rank_context: roleRankContext({ role: "jungle" }),
            claims: [claim()]
          })
        ]
      })
    );
    const wrongRankDepth = validateReportEnvelope(
      report({
        findings: [
          finding({
            claims: [
              claim({
                role_rank_context: roleRankContext({
                  rank_band: "diamond_master",
                  coaching_depth: coachingDepthProfiles.gold_platinum_emerald
                })
              })
            ]
          })
        ]
      })
    );
    const missingDepthProfile = validateReportEnvelope(
      report({
        findings: [
          finding({
            claims: [
              claim({
                role_rank_context: {
                  ...roleRankContext(),
                  coaching_depth: undefined
                } as never
              })
            ]
          })
        ]
      })
    );
    const wrongHabitPattern = validateReportEnvelope(
      report({
        primary_next_game_habit: {
          ...report().primary_next_game_habit,
          habit_pattern_key: "jungle_path_toward_win_condition"
        }
      })
    );

    expect(wrongRole.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_role_mismatch"
    );
    expect(wrongRankDepth.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_rank_band_mismatch"
    );
    expect(wrongRankDepth.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_depth_profile_mismatch"
    );
    expect(missingDepthProfile.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_depth_profile_missing"
    );
    expect(wrongHabitPattern.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_habit_pattern_role_mismatch"
    );
  });

  it("blocks visual-only and player-POV claims when evidence metadata overclaims", () => {
    const timelineOnlyVisualClaim = validateReportEnvelope(
      report({
        findings: [
          finding({
            claims: [
              claim({
                claim_text: "The ADC spacing in the fight was too narrow.",
                evidence_requirement: "replay_world_vod_required",
                support_label: "timeline_supported"
              })
            ]
          })
        ]
      })
    );
    const replayWorldPlayerPovClaim = validateReportEnvelope(
      report({
        findings: [
          finding({
            claims: [
              claim({
                support_label: "vod_confirmed",
                claim_text: "The player missed information on their screen before dragon.",
                evidence_requirement: "player_pov_vod_required",
                evidence_refs: [
                  primaryVodRef({
                    compatibility: {
                      compatible: true,
                      support_label: "vod_confirmed",
                      evidence_scope: "replay_world_vod",
                      player_pov_required: false,
                      player_pov_available: false,
                      reason: "Replay-world VOD confirms visible fight flow only.",
                      limitations: ["Does not show original player screen attention."]
                    }
                  })
                ]
              })
            ],
            overall_support_label: "vod_confirmed"
          })
        ]
      })
    );

    expect(timelineOnlyVisualClaim.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_timeline_only_visual_claim"
    );
    expect(replayWorldPlayerPovClaim.errors.map((error) => error.error_code)).toContain(
      "role_rank_fit_player_pov_required"
    );
  });
});

describe("T-L0-UT-151 first Coach Card quality gate skeleton", () => {
  it("accepts one verdict, one evidenced primary finding, one positive behavior, and one habit", () => {
    const result = validateFirstCoachCardQualityGate(report());

    expect(isEvidenceBackedMajorFinding(finding())).toBe(true);
    expect(result.ok).toBe(true);
    expect(result.errors).toEqual([]);
  });

  it("blocks Coach Cards without a verdict or habit claim", () => {
    const missingVerdict = validateFirstCoachCardQualityGate(
      report({
        reviewed_moment: {
          ...report().reviewed_moment,
          coach_verdict: ""
        }
      })
    );
    const missingHabitClaim = validateFirstCoachCardQualityGate(
      report({
        primary_next_game_habit: {
          ...report().primary_next_game_habit,
          claim_id: null
        }
      })
    );

    expect(missingVerdict.ok).toBe(false);
    expect(missingVerdict.errors[0]?.error_code).toBe("coach_card_missing_verdict");
    expect(missingHabitClaim.ok).toBe(false);
    expect(missingHabitClaim.errors[0]?.error_code).toBe("primary_habit_without_claim");
  });

  it("blocks limited-data critical primary findings and mismatched support evidence", () => {
    const limitedCritical = validateFirstCoachCardQualityGate(
      report({
        findings: [
          finding({
            severity: "high",
            overall_support_label: "limited_data"
          })
        ]
      })
    );
    const scopeMismatch = validateFirstCoachCardQualityGate(
      report({
        findings: [
          finding({
            claims: [
              claim({
                support_label: "vod_confirmed",
                evidence_refs: [
                  {
                    ...primaryTimelineRef,
                    support_label: "vod_confirmed",
                    evidence_scope: "timeline",
                    compatibility: {
                      ...primaryTimelineRef.compatibility,
                      support_label: "vod_confirmed",
                      evidence_scope: "timeline"
                    }
                  }
                ]
              })
            ],
            overall_support_label: "vod_confirmed",
            primary_claim_id: "claim-1"
          })
        ]
      })
    );

    expect(limitedCritical.ok).toBe(false);
    expect(limitedCritical.errors[0]?.error_code).toBe("critical_finding_limited_data");
    expect(scopeMismatch.ok).toBe(false);
    expect(scopeMismatch.errors.map((error) => error.error_code)).toContain(
      "primary_support_label_scope_mismatch"
    );
  });

  it("blocks reports without one evidence-backed major finding", () => {
    const noPrimaryEvidence = validateFirstCoachCardQualityGate(
      report({
        findings: [
          finding({
            claims: [
              claim({
                evidence_refs: []
              })
            ]
          })
        ]
      })
    );
    const lowSeverityOnly = validateFirstCoachCardQualityGate(
      report({
        findings: [
          finding({
            severity: "low"
          })
        ]
      })
    );

    expect(noPrimaryEvidence.ok).toBe(false);
    expect(noPrimaryEvidence.errors.map((error) => error.error_code)).toContain(
      "report_without_evidence_backed_major_finding"
    );
    expect(lowSeverityOnly.ok).toBe(false);
    expect(lowSeverityOnly.errors.map((error) => error.error_code)).toContain(
      "primary_finding_not_evidence_backed"
    );
  });

  it("keeps quality-gate test IDs append-only for the skeleton contract", () => {
    const testIds = coachCardQualityGateTestIdRegistry.map((entry) => entry.test_id);

    expect(testIds).toEqual([
      "T-L0-UT-151",
      "T-L2-UT-274",
      "T-CC-IT-012",
      "T-CC-CT-900",
      "T-L2-SEC-016",
      ...publicationQualityGateStages.map((stage) => stage.test_id),
      "T-L2-UT-311",
      "T-L2-SEC-019",
      "T-L2-CC-047",
      "T-L2-IT-900",
      "T-L2-IT-904"
    ]);
    expect(new Set(testIds).size).toBe(testIds.length);
    expect(coachCardQualityGateTestIdRegistry.every((entry) => entry.status === "active")).toBe(
      true
    );
    expect(
      coachCardQualityGateTestIdRegistry.every((entry) => entry.replacement_id === null)
    ).toBe(true);
  });
});

describe("T-L0-SEC-023/T-L3B-UT-028/T-L3B-UT-029/T-L3B-IT-038/T-L3B-CC-900 VOD evidence compatibility", () => {
  it("registers VOD observation source types for vod_confirmed primary evidence", () => {
    expect(evidenceSourceTypes).toContain("vod_observation");
    expect(vodConfirmedPrimaryEvidenceSourceTypes).toEqual(["vod_segment", "vod_observation"]);
    expect(coachingSchemaJsonSchemas.evidenceItem.properties.source_type.enum).toContain(
      "vod_observation"
    );
  });

  it("upholds vod_confirmed only for canonical claims under coaching findings", () => {
    const vodClaim = claim({
      support_label: "vod_confirmed",
      evidence_refs: [primaryVodRef()]
    });
    const vodFinding = finding({
      claims: [vodClaim],
      overall_support_label: "vod_confirmed",
      primary_claim_id: vodClaim.id
    });

    const result = validateVodConfirmedClaimEvidence(vodFinding, vodClaim, [vodEvidence()]);

    expect(result.ok).toBe(true);
    expect(result.effective_support_label).toBe("vod_confirmed");
  });

  it("blocks vod_confirmed without primary VOD evidence from a non-deleted source", () => {
    const badSourceTypeClaim = claim({
      support_label: "vod_confirmed",
      evidence_refs: [
        primaryVodRef({
          evidence_item_id: "evidence-1",
          evidence_item_source_object_id: "source-object-1"
        })
      ]
    });
    const deletedVodClaim = claim({
      id: "claim-deleted-vod",
      support_label: "vod_confirmed",
      evidence_refs: [
        primaryVodRef({
          id: "claim-evidence-ref-deleted-vod",
          claim_id: "claim-deleted-vod",
          source_deleted_at: "2026-05-04T12:00:00Z"
        })
      ]
    });
    const vodFinding = finding({
      claims: [badSourceTypeClaim, deletedVodClaim],
      overall_support_label: "vod_confirmed",
      primary_claim_id: badSourceTypeClaim.id
    });

    const badSourceTypeResult = validateVodConfirmedClaimEvidence(
      vodFinding,
      badSourceTypeClaim,
      [primaryTimelineEvidence]
    );
    const deletedResult = validateVodConfirmedClaimEvidence(vodFinding, deletedVodClaim, [
      vodEvidence({
        source_deleted_at: "2026-05-04T12:00:00Z",
        retrieval_allowed: false
      })
    ]);

    expect(badSourceTypeResult.ok).toBe(false);
    expect(badSourceTypeResult.errors.map((error) => error.error_code)).toContain(
      "vod_confirmed_invalid_source_type"
    );
    expect(deletedResult.ok).toBe(false);
    expect(deletedResult.errors.map((error) => error.error_code)).toContain(
      "vod_confirmed_source_deleted"
    );
  });

  it("requires rendered replay VOD integrity before creating vod_confirmed evidence", () => {
    const vodClaim = claim({
      support_label: "vod_confirmed",
      evidence_refs: [primaryVodRef()]
    });
    const vodFinding = finding({
      claims: [vodClaim],
      overall_support_label: "vod_confirmed",
      primary_claim_id: vodClaim.id
    });
    const lowAlignmentEvidence = vodEvidence({
      metadata: {
        render_asset_sha256: "sha256:rendered-asset",
        render_alignment_confidence: 0.62,
        visible_clip: true
      }
    });

    const result = validateVodConfirmedClaimEvidence(vodFinding, vodClaim, [
      lowAlignmentEvidence
    ]);

    expect(renderedVodEvidenceHasIntegrityForVodConfirmed(lowAlignmentEvidence)).toBe(false);
    expect(result.ok).toBe(false);
    expect(result.errors[0]?.check_id).toBe("T-L3B-IT-038");
    expect(result.errors[0]?.error_code).toBe("vod_confirmed_render_integrity_too_low");
  });

  it("downgrades replay-world VOD for player-POV-only claims and upholds uploaded player POV", () => {
    const cameraClaim = claim({
      support_label: "vod_confirmed",
      claim_text: "The player failed to move camera before the fight.",
      evidence_refs: [
        primaryVodRef({
          compatibility: {
            compatible: false,
            support_label: "vod_confirmed",
            evidence_scope: "replay_world_vod",
            player_pov_required: true,
            player_pov_available: false,
            reason: "Camera-awareness claims require uploaded player POV.",
            limitations: ["Replay-world VOD does not show original camera attention."]
          }
        })
      ]
    });
    const cameraFinding = finding({
      claims: [cameraClaim],
      overall_support_label: "vod_confirmed",
      primary_claim_id: cameraClaim.id
    });
    const playerPovClaim = claim({
      id: "claim-player-pov",
      support_label: "vod_confirmed",
      evidence_refs: [
        primaryVodRef({
          claim_id: "claim-player-pov",
          evidence_scope: "uploaded_player_pov_vod",
          compatibility: {
            compatible: true,
            support_label: "vod_confirmed",
            evidence_scope: "uploaded_player_pov_vod",
            player_pov_required: true,
            player_pov_available: true,
            reason: "Uploaded player POV shows original camera movement.",
            limitations: []
          }
        })
      ]
    });
    const playerPovFinding = finding({
      claims: [playerPovClaim],
      overall_support_label: "vod_confirmed",
      primary_claim_id: playerPovClaim.id
    });

    const replayWorldResult = validateVodConfirmedClaimEvidence(cameraFinding, cameraClaim, [
      vodEvidence()
    ]);
    const playerPovResult = validateVodConfirmedClaimEvidence(playerPovFinding, playerPovClaim, [
      vodEvidence({
        evidence_scope: "uploaded_player_pov_vod",
        player_visibility: "player_visible",
        camera_perspective: "uploaded_player_pov_vod",
        metadata: {}
      })
    ]);

    expect(replayWorldResult.ok).toBe(false);
    expect(replayWorldResult.effective_support_label).toBe("limited_data");
    expect(replayWorldResult.errors[0]?.check_id).toBe("T-L3B-CC-900");
    expect(replayWorldResult.errors[0]?.error_code).toBe("replay_world_vod_not_player_pov");
    expect(playerPovResult.ok).toBe(true);
    expect(playerPovResult.effective_support_label).toBe("vod_confirmed");
  });
});

describe("T-L2-CC-032..046 deterministic publication validator chain", () => {
  it("runs publication quality gates in deterministic spec order", () => {
    const result = runPublicationQualityGateChain(report());

    expect(result.ok).toBe(true);
    expect(result.publication_allowed).toBe(true);
    expect(result.memory_allowed).toBe(true);
    expect(result.chat_allowed).toBe(true);
    expect(result.decisions.map((decision) => decision.gate_id)).toEqual([
      "source_eligibility",
      "evidence_normalization",
      "candidate_claim_generation",
      "model_structured_output",
      "claim_evidence_compatibility",
      "timestamp_alignment",
      "role_rank_fit",
      "actionability",
      "positive_evidence",
      "prioritization",
      "final_prose",
      "publication",
      "memory_eligibility",
      "chat_retrieval",
      "chat_answer"
    ]);
    expect(result.decisions.map((decision) => decision.check.check_id)).toEqual([
      "T-L2-CC-032",
      "T-L2-CC-033",
      "T-L2-CC-034",
      "T-L2-CC-035",
      "T-L2-CC-036",
      "T-L2-CC-037",
      "T-L2-CC-038",
      "T-L2-CC-039",
      "T-L2-CC-040",
      "T-L2-CC-041",
      "T-L2-CC-042",
      "T-L2-CC-043",
      "T-L2-CC-044",
      "T-L2-CC-045",
      "T-L2-CC-046"
    ]);
  });

  it("T-L2-SEC-016/T-L2-CC-047 locks the spec-versioned publication gate manifest", () => {
    assertPublicationQualityGateChainIntegrity();

    expect(expectedPublicationQualityGateManifest.manifest_version).toBe(
      "PLAN-FR-9.8-066-to-080.v1"
    );
    expect(expectedPublicationQualityGateManifest.stage_count).toBe(15);
    expect(expectedPublicationQualityGateManifest.stages.map((stage) => stage.fr_id)).toEqual([
      "FR-9.8-066",
      "FR-9.8-067",
      "FR-9.8-068",
      "FR-9.8-069",
      "FR-9.8-070",
      "FR-9.8-071",
      "FR-9.8-072",
      "FR-9.8-073",
      "FR-9.8-074",
      "FR-9.8-075",
      "FR-9.8-076",
      "FR-9.8-077",
      "FR-9.8-078",
      "FR-9.8-079",
      "FR-9.8-080"
    ]);
    expect(
      publicationQualityGateStages.map(
        ({ gate_id, test_id, blocked_resource, default_recovery_action }) => ({
          gate_id,
          test_id,
          blocked_resource,
          default_recovery_action
        })
      )
    ).toEqual(
      expectedPublicationQualityGateManifest.stages.map(
        ({ gate_id, test_id, blocked_resource, default_recovery_action }) => ({
          gate_id,
          test_id,
          blocked_resource,
          default_recovery_action
        })
      )
    );
  });

  it("throws before publication when the gate chain is skipped, duplicated, reordered, unknown, or silently changed", () => {
    const skippedStages = publicationQualityGateStages.slice(1) as PublicationQualityGateStage[];
    const duplicatedStages = [
      publicationQualityGateStages[0],
      publicationQualityGateStages[0],
      ...publicationQualityGateStages.slice(2)
    ] as PublicationQualityGateStage[];
    const reorderedStages = [...publicationQualityGateStages] as PublicationQualityGateStage[];
    const unknownStages = [...publicationQualityGateStages] as PublicationQualityGateStage[];
    const silentNoOpStages = [...publicationQualityGateStages] as PublicationQualityGateStage[];

    [reorderedStages[0], reorderedStages[1]] = [reorderedStages[1]!, reorderedStages[0]!];
    unknownStages[0] = {
      ...unknownStages[0]!,
      gate_id: "unknown_gate"
    } as unknown as PublicationQualityGateStage;
    silentNoOpStages[0] = {
      ...silentNoOpStages[0]!,
      blocked_resource: ""
    } as unknown as PublicationQualityGateStage;

    for (const stages of [
      skippedStages,
      duplicatedStages,
      reorderedStages,
      unknownStages,
      silentNoOpStages
    ]) {
      expect(() => runPublicationQualityGateChain(report(), {}, { stages })).toThrow(
        PublicationQualityGateChainIntegrityError
      );
    }
  });

  it("records exactly one blocking check for each isolated gate violation", () => {
    for (const stage of publicationQualityGateStages) {
      const result = runPublicationQualityGateChain(report(), {
        [stage.gate_id]: {
          status: "blocked",
          error_code: `${stage.gate_id}_fixture`,
          reason: `Injected ${stage.gate_id} violation.`
        }
      });

      expect(result.ok).toBe(false);
      expect(result.publication_allowed).toBe(false);
      expect(result.memory_allowed).toBe(false);
      expect(result.chat_allowed).toBe(false);
      expect(result.blocking_checks).toHaveLength(1);
      expect(result.blocking_checks[0]?.check_id).toBe(stage.test_id);
      expect(result.blocking_checks[0]?.error_code).toBe(`${stage.gate_id}_fixture`);
      expect(result.blocking_checks[0]?.blocked_resource).toBe(stage.blocked_resource);
      expect(result.decisions.at(-1)?.gate_id).toBe(stage.gate_id);
      expect(result.decisions).toHaveLength(publicationQualityGateStages.indexOf(stage) + 1);
    }
  });

  it("T-L2-UT-311/T-L2-CC-047 stops later gates after claim/evidence compatibility fails", () => {
    const compatibilityIndex = publicationQualityGateStages.findIndex(
      (stage) => stage.gate_id === "claim_evidence_compatibility"
    );
    const result = runPublicationQualityGateChain(report(), {
      claim_evidence_compatibility: {
        status: "blocked",
        error_code: "claim_evidence_ref_compatibility_mismatch",
        reason: "Claim/evidence compatibility failed before publication.",
        recovery_action: "downgrade"
      }
    });

    expect(result.ok).toBe(false);
    expect(result.decisions.map((decision) => decision.gate_id)).toEqual(
      publicationQualityGateStages.slice(0, compatibilityIndex + 1).map((stage) => stage.gate_id)
    );
    expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("final_prose");
    expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("publication");
    expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("chat_retrieval");
    expect(result.blocking_checks[0]?.check_id).toBe("T-L2-CC-036");
    expect(result.blocking_checks[0]?.error_code).toBe(
      "claim_evidence_ref_compatibility_mismatch"
    );
  });

  it("T-L2-SEC-019 blocks chat retrieval before chat answer execution", () => {
    const result = runPublicationQualityGateChain(report(), {
      chat_retrieval: {
        status: "blocked",
        error_code: "chat_retrieval_scope_violation",
        reason: "Chat retrieval attempted outside the reviewed evidence scope."
      }
    });

    expect(result.ok).toBe(false);
    expect(result.chat_allowed).toBe(false);
    expect(result.blocking_checks[0]?.check_id).toBe("T-L2-CC-045");
    expect(result.blocking_checks[0]?.blocked_resource).toBe("coach_chat_messages");
    expect(result.decisions.at(-1)?.gate_id).toBe("chat_retrieval");
    expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("chat_answer");
  });

  it("T-L2-IT-900 records missing evidence as retryable before publication", () => {
    const result = runPublicationQualityGateChain(report(), {
      claim_evidence_compatibility: {
        status: "blocked",
        error_code: "missing_primary_evidence",
        reason: "Candidate claim has no primary evidence refs; retry evidence attachment.",
        blocked_resource: "claim_evidence_refs",
        recovery_action: "retry"
      }
    });

    expect(result.ok).toBe(false);
    expect(result.publication_allowed).toBe(false);
    expect(result.decisions.at(-1)?.gate_id).toBe("claim_evidence_compatibility");
    expect(result.decisions.at(-1)?.recovery_action).toBe("retry");
    expect(result.blocking_checks[0]?.error_code).toBe("missing_primary_evidence");
    expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("publication");
  });

  it("T-L2-IT-904 fails closed for live advice and hidden-information fixtures", () => {
    for (const errorCode of [
      "live_advice_language",
      "hidden_information_risk_claim",
      "cross_user_evidence",
      "deleted_source_evidence",
      "alternate_mmr_language"
    ]) {
      const result = runPublicationQualityGateChain(report(), {
        final_prose: {
          status: "blocked",
          error_code: errorCode,
          reason: `${errorCode} must fail closed before publication.`,
          blocked_resource: "player_match_reports",
          recovery_action: "block"
        }
      });

      expect(result.ok).toBe(false);
      expect(result.publication_allowed).toBe(false);
      expect(result.memory_allowed).toBe(false);
      expect(result.chat_allowed).toBe(false);
      expect(result.decisions.at(-1)?.gate_id).toBe("final_prose");
      expect(result.decisions.at(-1)?.recovery_action).toBe("block");
      expect(result.decisions.map((decision) => decision.gate_id)).not.toContain("publication");
      expect(result.blocking_checks[0]?.error_code).toBe(errorCode);
    }
  });

  it("promotes first Coach Card quality failures into the publication gate", () => {
    const result = runPublicationQualityGateChain(
      report({
        reviewed_moment: {
          ...report().reviewed_moment,
          coach_verdict: ""
        }
      })
    );

    expect(result.ok).toBe(false);
    expect(result.blocking_checks).toHaveLength(1);
    expect(result.blocking_checks[0]?.check_id).toBe("T-L2-CC-043");
    expect(result.blocking_checks[0]?.error_code).toBe("coach_card_missing_verdict");
    expect(result.blocking_checks[0]?.blocked_resource).toBe("reviewed_moments");
  });

  it("keeps L2 quality-gate TDD ids registered as active owners", () => {
    const registeredIds = new Set(
      coachCardQualityGateTestIdRegistry.map((entry) => entry.test_id)
    );

    for (const stage of publicationQualityGateStages) {
      expect(registeredIds.has(stage.test_id)).toBe(true);
    }
    expect(registeredIds.has("T-L2-UT-311")).toBe(true);
    expect(registeredIds.has("T-L2-SEC-016")).toBe(true);
    expect(registeredIds.has("T-L2-SEC-019")).toBe(true);
    expect(registeredIds.has("T-L2-CC-047")).toBe(true);
    expect(registeredIds.has("T-L2-IT-900")).toBe(true);
    expect(registeredIds.has("T-L2-IT-904")).toBe(true);
  });
});

describe("T-L0-CT-027 future-layer schema stubs", () => {
  it("documents future habit, VOD, local-log, credit, feedback, and chat stubs only", () => {
    expect(futureLayerSchemaStubs.map((stub) => stub.kind)).toEqual([
      ...futureLayerSchemaStubKinds
    ]);
    expect(futureLayerSchemaStubs.every((stub) => stub.schema_only)).toBe(true);
    expect(futureLayerSchemaStubs.every((stub) => !stub.migration_allowed_in_l0)).toBe(true);
  });

  it("keeps future production tables out of L0 schema stubs", () => {
    const forbiddenTablesUsedForGuards = new Set(
      futureLayerSchemaStubs.flatMap((stub) => stub.forbidden_l0_tables)
    );

    expect(forbiddenTablesUsedForGuards.has("vod_assets")).toBe(true);
    expect(forbiddenTablesUsedForGuards.has("practice_habits")).toBe(true);
    expect(forbiddenTablesUsedForGuards.has("coach_chat_messages")).toBe(true);
    expect(l0ForbiddenFutureProductionTables).toContain("review_credit_ledger");
    expect(futureLayerSchemaStubs.some((stub) => stub.required_contract_fields.length === 0)).toBe(
      false
    );
  });

  it("exports deletion-aware citation shapes without enabling L0 production tables", () => {
    expect(Object.keys(citationShapeContracts)).toEqual([
      "vod_citation_shape",
      "chat_citation_shape",
      "habit_citation_shape",
      "local_log_citation_shape"
    ]);

    for (const contract of Object.values(citationShapeContracts)) {
      expect(contract.tenant_scoped).toBe(true);
      expect(contract.source_scoped).toBe(true);
      expect(contract.deletion_aware).toBe(true);
      expect(contract.production_table_allowed_in_l0).toBe(false);
      expect(contract.required_fields).toContain("tenant_id");
      expect(contract.required_fields).toContain("user_id");
      expect(contract.required_fields).toContain("source_deleted_at");
    }
  });

  it("documents Layer 4 habit and memory production objects", () => {
    expect(l4ProductionSchemaObjects).toEqual([
      "mistake_patterns",
      "mistake_pattern_occurrences",
      "practice_habits",
      "habit_attempts",
      "user_feedback_on_findings"
    ]);
    expect(l4SharedSchemaStubsOnly).toEqual(["chat_memory_citations"]);
    expect(l4ForbiddenFutureProductionTables).toContain("review_credit_ledger");
    expect(l4ForbiddenFutureProductionTables).toContain("native_capture_sessions");
    expect(l4ForbiddenFutureProductionTables).toContain("coach_chat_messages");
    expect(
      futureLayerSchemaStubs.find((stub) => stub.kind === "finding_feedback")?.target_layer
    ).toBe("L4");
  });

  it("emits JSON Schema descriptors for shared stubs only", () => {
    expect(coachingSchemaJsonSchemas.futureLayerSchemaStub.required).toEqual([
      "kind",
      "target_layer",
      "schema_only",
      "migration_allowed_in_l0",
      "citation_shape",
      "required_contract_fields",
      "forbidden_l0_tables"
    ]);
    expect(coachingSchemaJsonSchemas.citationShapeContract.required).toContain(
      "production_table_allowed_in_l0"
    );
  });
});

describe("T-CC-IT-012 evidence spine invariant", () => {
  it("rejects a published finding with zero claims", () => {
    const result = validateEvidenceSpineFinding(finding({ claims: [] }));

    expect(result.ok).toBe(false);
    expect(result.errors[0]?.error_code).toBe("published_finding_without_claims");
  });

  it("rejects a published finding without a matching primary claim", () => {
    const missingPrimary = validateEvidenceSpineFinding(finding({ primary_claim_id: null }));
    const stalePrimary = validateEvidenceSpineFinding(finding({ primary_claim_id: "claim-missing" }));

    expect(missingPrimary.ok).toBe(false);
    expect(missingPrimary.errors[0]?.error_code).toBe("published_finding_without_primary_claim");
    expect(stalePrimary.ok).toBe(false);
    expect(stalePrimary.errors[0]?.error_code).toBe("primary_claim_not_found");
  });

  it("rejects claims outside the finding scope", () => {
    const result = validateEvidenceSpineFinding(
      finding({
        claims: [
          claim({
            tenant_id: "other-tenant",
            user_id: "other-user",
            match_id: "other-match",
            finding_id: "other-finding"
          })
        ]
      })
    );

    expect(result.ok).toBe(false);
    expect(result.errors[0]?.error_code).toBe("coaching_claim_scope_mismatch");
  });

  it("rejects a non-limitation claim without primary evidence", () => {
    const result = validateEvidenceSpineFinding(
      finding({ claims: [claim({ evidence_refs: [] })] })
    );

    expect(result.ok).toBe(false);
    expect(result.errors[0]?.error_code).toBe("claim_without_primary_evidence");
  });

  it("allows a limited_data limitation claim to explain missing evidence", () => {
    const result = validateEvidenceSpineFinding(
      finding({
        claims: [
          claim({
            claim_role: "limitation",
            support_label: "limited_data",
            claim_text: "VOD was unavailable, so spacing and camera awareness are unknown.",
            evidence_refs: [],
            limits: {
              known: ["Timeline event timing"],
              inferred: [],
              unknown: ["spacing", "camera awareness"]
            },
            quality_status: "limited_data"
          })
        ],
        overall_support_label: "limited_data",
        quality_status: "limited_data"
      })
    );

    expect(result.ok).toBe(true);
  });

  it("rejects deleted or retrieval-disabled primary evidence", () => {
    const result = validateEvidenceSpineFinding(
      finding({
        claims: [
          claim({
            evidence_refs: [
              {
                ...primaryTimelineRef,
                retrieval_allowed: false,
                source_deleted_at: "2026-05-03T20:18:00Z"
              }
            ]
          })
        ]
      })
    );

    expect(result.ok).toBe(false);
    expect(result.errors[0]?.error_code).toBe("claim_evidence_ref_source_disabled");
  });

  it("rejects deleted or hidden-information-risk claims", () => {
    const deletedClaim = validateEvidenceSpineFinding(
      finding({
        claims: [claim({ source_deleted_at: "2026-05-03T20:30:00Z" })]
      })
    );
    const hiddenInformationClaim = validateEvidenceSpineFinding(
      finding({
        claims: [claim({ hidden_information_risk: true })]
      })
    );

    expect(deletedClaim.ok).toBe(false);
    expect(deletedClaim.errors[0]?.error_code).toBe("coaching_claim_source_deleted");
    expect(hiddenInformationClaim.ok).toBe(false);
    expect(hiddenInformationClaim.errors[0]?.error_code).toBe("hidden_information_risk_claim");
  });

  it("rejects invalid claim confidence and missing known/inferred/unknown limits", () => {
    const invalidConfidence = validateEvidenceSpineFinding(finding({ claims: [claim({ confidence: 1.2 })] }));
    const missingLimits = validateEvidenceSpineFinding(
      finding({
        claims: [
          claim({
            limits: {
              known: [],
              inferred: [],
              unknown: []
            }
          })
        ]
      })
    );

    expect(invalidConfidence.ok).toBe(false);
    expect(invalidConfidence.errors[0]?.error_code).toBe("claim_confidence_out_of_range");
    expect(missingLimits.ok).toBe(false);
    expect(missingLimits.errors[0]?.error_code).toBe("claim_limits_missing");
  });

  it("rejects replay-world VOD when a claim requires player POV evidence", () => {
    const result = validateEvidenceSpineFinding(
      finding({
        claims: [
          claim({
            support_label: "vod_confirmed",
            claim_text: "The player failed to move camera before the fight.",
            evidence_refs: [
              {
                ...primaryTimelineRef,
                support_label: "vod_confirmed",
                evidence_scope: "replay_world_vod",
                compatibility: {
                  compatible: false,
                  support_label: "vod_confirmed",
                  evidence_scope: "replay_world_vod",
                  player_pov_required: true,
                  player_pov_available: false,
                  reason: "Camera-awareness claims require uploaded player POV.",
                  limitations: ["Replay-world VOD does not show original camera attention."]
                }
              }
            ]
          })
        ]
      })
    );

    expect(result.ok).toBe(false);
    expect(result.errors[0]?.error_code).toBe("player_pov_required_but_unavailable");
  });

  it("keeps legacy support labels out of persisted schema enums", () => {
    expect(supportLabels).not.toContain(["confirmed", "from", "vod"].join("_"));
    expect(coachingSchemaJsonSchemas.coachingClaim.properties.support_label.enum).toEqual(
      supportLabels
    );
  });
});
