export const supportLabels = [
  "vod_confirmed",
  "timeline_supported",
  "local_log_supported",
  "stat_inferred",
  "knowledge_based",
  "limited_data"
] as const;

export type SupportLabel = (typeof supportLabels)[number];

export const evidenceScopes = [
  "timeline",
  "derived_metric",
  "replay_world_vod",
  "replay_player_fog_vod",
  "uploaded_player_pov_vod",
  "local_log",
  "knowledge"
] as const;

export type EvidenceScope = (typeof evidenceScopes)[number];

export interface SupportLabelPolicy {
  description: string;
  primary_evidence_scopes: readonly EvidenceScope[];
  requires_missing_evidence_note: boolean;
  critical_finding_allowed: boolean;
}

export const supportLabelPolicies: Record<SupportLabel, SupportLabelPolicy> = {
  vod_confirmed: {
    description:
      "Visually observed in reviewed footage; player-POV-only states require uploaded player POV.",
    primary_evidence_scopes: ["replay_world_vod", "replay_player_fog_vod", "uploaded_player_pov_vod"],
    requires_missing_evidence_note: false,
    critical_finding_allowed: true
  },
  timeline_supported: {
    description: "Strongly supported by Riot match or timeline data.",
    primary_evidence_scopes: ["timeline", "derived_metric"],
    requires_missing_evidence_note: false,
    critical_finding_allowed: true
  },
  local_log_supported: {
    description: "Strengthened by finalized post-game local log data.",
    primary_evidence_scopes: ["local_log"],
    requires_missing_evidence_note: false,
    critical_finding_allowed: true
  },
  stat_inferred: {
    description: "Plausible from stats but not fully confirmed without missing evidence.",
    primary_evidence_scopes: ["timeline", "derived_metric"],
    requires_missing_evidence_note: true,
    critical_finding_allowed: true
  },
  knowledge_based: {
    description: "Based on champion, matchup, or composition knowledge, not player intent.",
    primary_evidence_scopes: ["knowledge"],
    requires_missing_evidence_note: false,
    critical_finding_allowed: false
  },
  limited_data: {
    description: "Useful but incomplete evidence state or explicit limitation claim.",
    primary_evidence_scopes: ["timeline", "derived_metric", "knowledge"],
    requires_missing_evidence_note: true,
    critical_finding_allowed: false
  }
};

export function isSupportLabel(value: string): value is SupportLabel {
  return supportLabels.includes(value as SupportLabel);
}

export function assertSupportLabel(value: string): SupportLabel {
  if (isSupportLabel(value)) {
    return value;
  }

  throw new Error(`Invalid support label: ${value}`);
}

export const supportLabelJsonSchema = {
  $id: "https://schemas.lolcoach.local/support-label.schema.json",
  title: "SupportLabel",
  type: "string",
  enum: supportLabels
} as const;

export const evidenceSourceTypes = [
  "riot_match_detail",
  "riot_timeline_event",
  "derived_metric",
  "report_section",
  "vod_segment",
  "vod_observation",
  "local_log_window",
  "mistake_pattern",
  "knowledge"
] as const;

export type EvidenceSourceType = (typeof evidenceSourceTypes)[number];

export const vodConfirmedPrimaryEvidenceSourceTypes = [
  "vod_segment",
  "vod_observation"
] as const;

export type VodConfirmedPrimaryEvidenceSourceType =
  (typeof vodConfirmedPrimaryEvidenceSourceTypes)[number];

export const vodConfirmedMinimumAlignmentConfidence = 0.8;

export const playerVisibilityScopes = [
  "player_visible",
  "team_visible",
  "world_visible",
  "not_applicable",
  "unknown"
] as const;

export type PlayerVisibilityScope = (typeof playerVisibilityScopes)[number];

export const cameraPerspectives = [
  "riot_timeline",
  "derived_metric",
  "replay_world_vod",
  "replay_player_fog_vod",
  "uploaded_player_pov_vod",
  "local_log",
  "knowledge",
  "unknown"
] as const;

export type CameraPerspective = (typeof cameraPerspectives)[number];

export const claimRoles = [
  "fact",
  "interpretation",
  "alternative",
  "habit",
  "positive",
  "limitation"
] as const;

export type ClaimRole = (typeof claimRoles)[number];

export const claimTypes = [
  "match_specific",
  "coaching_interpretation",
  "generic_knowledge",
  "privacy_limit"
] as const;

export type ClaimType = (typeof claimTypes)[number];

export const evidenceRefRoles = ["primary", "supporting", "limitation", "contradictory"] as const;

export type EvidenceRefRole = (typeof evidenceRefRoles)[number];

export const sourceObjectLifecycleStatuses = [
  "active",
  "quarantined",
  "processing",
  "published",
  "deletion_pending",
  "retrieval_disabled",
  "deleted",
  "deidentified"
] as const;

export type SourceObjectLifecycleStatus = (typeof sourceObjectLifecycleStatuses)[number];

export const qualityStatuses = ["pass", "limited_data", "fail", "retracted"] as const;

export type QualityStatus = (typeof qualityStatuses)[number];

export const qualityCheckStatuses = ["pass", "blocked", "warning"] as const;

export type QualityCheckStatus = (typeof qualityCheckStatuses)[number];

export const publicationStatuses = ["draft", "published", "retracted", "source_limited"] as const;

export type PublicationStatus = (typeof publicationStatuses)[number];

export const timelineCoachCardReportSchemaVersion = "l2.timeline-coach-card.v1" as const;
export const timelineCoachCardFindingSchemaVersion = "l2.coaching-finding.v1" as const;
export const timelineCoachCardEvidenceSchemaVersion = "l2.evidence-ref.v1" as const;
export const timelineCoachCardQualityCheckSchemaVersion = "l2.quality-check.v1" as const;
export const timelineCoachCardReportGeneratorVersion =
  "timeline-coach-card-deterministic.v1" as const;
export const deterministicQualityCheckGeneratorVersion = "deterministic-validator.v1" as const;

export const timelineCoachCardSchemaVersionContract = {
  report_schema_version: timelineCoachCardReportSchemaVersion,
  finding_schema_version: timelineCoachCardFindingSchemaVersion,
  evidence_schema_version: timelineCoachCardEvidenceSchemaVersion,
  quality_check_schema_version: timelineCoachCardQualityCheckSchemaVersion,
  generator_version: timelineCoachCardReportGeneratorVersion,
  input_digest_required: true,
  supersedes_report_id_required: true,
  revision_policy: "new_revision_for_vod_or_local_log_enrichment"
} as const;

export const reviewWindowTypes = [
  "death",
  "objective_setup",
  "teamfight",
  "lane_phase",
  "reset",
  "gold_swing"
] as const;

export type ReviewWindowType = (typeof reviewWindowTypes)[number];

export const analysisLevels = ["timeline_only", "clip_uploaded", "vod_window", "local_capture"] as const;

export type AnalysisLevel = (typeof analysisLevels)[number];

export const roleKeys = ["top", "jungle", "mid", "adc", "support"] as const;

export type RoleKey = (typeof roleKeys)[number];

export const rankBandKeys = [
  "iron_bronze_silver",
  "gold_platinum_emerald",
  "diamond_master",
  "grandmaster_challenger"
] as const;

export type RankBandKey = (typeof rankBandKeys)[number];

export const rankBandProductClasses = {
  iron_bronze_silver: "low",
  gold_platinum_emerald: "mid",
  diamond_master: "high",
  grandmaster_challenger: "elite"
} as const satisfies Record<RankBandKey, string>;

export type RankBandProductClass = (typeof rankBandProductClasses)[RankBandKey];

export const rankContextSources = [
  "verified_riot_ranked_tier",
  "user_declared_unverified",
  "unknown",
  "test_fixture"
] as const;

export type RankContextSource = (typeof rankContextSources)[number];

export const rankTiersByBand = {
  iron_bronze_silver: ["iron", "bronze", "silver"],
  gold_platinum_emerald: ["gold", "platinum", "emerald"],
  diamond_master: ["diamond", "master"],
  grandmaster_challenger: ["grandmaster", "challenger"]
} as const satisfies Record<RankBandKey, readonly string[]>;

export const coachingDepthProfileKeys = [
  "single_fundamental_plain_language",
  "moderate_role_pattern_specificity",
  "high_precision_tempo_information_execution",
  "intricate_evidence_backed_decision_tree"
] as const;

export type CoachingDepthProfileKey = (typeof coachingDepthProfileKeys)[number];

export interface CoachingDepthProfile {
  profile_key: CoachingDepthProfileKey;
  rank_band: RankBandKey;
  candidate_selection: string;
  model_context: string;
  validation: string;
  final_prose: string;
  habit_generation: string;
  memory_matching: string;
}

export const coachingDepthProfiles: Record<RankBandKey, CoachingDepthProfile> = {
  iron_bronze_silver: {
    profile_key: "single_fundamental_plain_language",
    rank_band: "iron_bronze_silver",
    candidate_selection: "Pick one observable fundamental mistake or repeatable strength.",
    model_context: "Use plain language, minimal theory, and avoid overload.",
    validation: "Block unsupported precision and require a clear next-game habit.",
    final_prose: "Short, concrete, and focused on one visible cue.",
    habit_generation: "One observable habit with a simple success metric.",
    memory_matching: "Match broad role pattern plus repeated outcome."
  },
  gold_platinum_emerald: {
    profile_key: "moderate_role_pattern_specificity",
    rank_band: "gold_platinum_emerald",
    candidate_selection: "Prefer timing, reset, objective, wave, vision, and fight-entry patterns.",
    model_context: "Use moderate role specificity and explain the tradeoff.",
    validation: "Require role/rank fit and evidence limits before publication.",
    final_prose: "Tie the moment to a role responsibility without sprawling.",
    habit_generation: "One role-specific habit that can be checked over three ranked games.",
    memory_matching: "Match role taxonomy, habit key, and selected-window outcome."
  },
  diamond_master: {
    profile_key: "high_precision_tempo_information_execution",
    rank_band: "diamond_master",
    candidate_selection: "Prefer tempo, matchup windows, information use, sequencing, and execution tradeoffs.",
    model_context: "Use precise League vocabulary only when the evidence supports it.",
    validation: "Block shallow generic advice and unsupported visual claims.",
    final_prose: "Be specific about timing, alternative, and consequence.",
    habit_generation: "One precise checkpoint that reduces repeat decision errors.",
    memory_matching: "Match fine-grained role taxonomy and rank-depth profile."
  },
  grandmaster_challenger: {
    profile_key: "intricate_evidence_backed_decision_tree",
    rank_band: "grandmaster_challenger",
    candidate_selection: "Prefer small high-leverage errors with strong evidence and explicit limits.",
    model_context: "Use decision-tree reasoning, but cite what is known, inferred, and unknown.",
    validation: "Require stronger support and visible uncertainty for intricate claims.",
    final_prose: "Precise, evidence-backed, and explicit about narrow alternatives.",
    habit_generation: "One high-signal habit linked to a repeat decision branch.",
    memory_matching: "Match exact role taxonomy, habit key, and evidence strength."
  }
};

export const evidenceRequirements = [
  "timeline_ok",
  "replay_world_vod_required",
  "player_pov_vod_required",
  "local_log_required"
] as const;

export type EvidenceRequirement = (typeof evidenceRequirements)[number];

export type RoleTaxonomyKey = `${RoleKey}_${string}`;
export type HabitPatternKey = `${RoleKey}_${string}`;

export interface RoleRankContext {
  role: RoleKey;
  rank_band: RankBandKey;
  rank_context_source: RankContextSource;
  rank_tier: string | null;
  coaching_depth: CoachingDepthProfile;
  visible_limits: string[];
}

export const positiveBehaviorStatuses = [
  "evidenced",
  "conservative_evidence_backed",
  "missing"
] as const;

export type PositiveBehaviorStatus = (typeof positiveBehaviorStatuses)[number];

export const futureLayerSchemaStubKinds = [
  "practice_habit",
  "habit_attempt",
  "finding_feedback",
  "review_credit",
  "vod_citation",
  "local_log_citation",
  "chat_citation"
] as const;

export type FutureLayerSchemaStubKind = (typeof futureLayerSchemaStubKinds)[number];

export const citationShapeKinds = [
  "vod_citation_shape",
  "chat_citation_shape",
  "habit_citation_shape",
  "local_log_citation_shape"
] as const;

export type CitationShapeKind = (typeof citationShapeKinds)[number];

export const l0ForbiddenFutureProductionTables = [
  "vod_assets",
  "vod_analysis_jobs",
  "vod_segments",
  "replay_assets",
  "replay_render_jobs",
  "coach_chat_threads",
  "coach_chat_messages",
  "coach_knowledge_chunks",
  "practice_habits",
  "habit_attempts",
  "mistake_patterns",
  "mistake_pattern_occurrences",
  "billing_customers",
  "subscriptions",
  "review_credit_ledger",
  "native_capture_sessions",
  "local_log_windows"
] as const;

export const l4ProductionSchemaObjects = [
  "mistake_patterns",
  "mistake_pattern_occurrences",
  "practice_habits",
  "habit_attempts",
  "user_feedback_on_findings"
] as const;

export const l4SharedSchemaStubsOnly = ["chat_memory_citations"] as const;

export const l4ForbiddenFutureProductionTables = [
  "review_credit_ledger",
  "billing_customers",
  "subscriptions",
  "coach_chat_threads",
  "coach_chat_messages",
  "native_capture_sessions",
  "local_log_windows"
] as const;

export interface CitationShapeContract {
  kind: CitationShapeKind;
  required_fields: string[];
  tenant_scoped: true;
  source_scoped: true;
  deletion_aware: true;
  production_table_allowed_in_l0: false;
}

export interface FutureLayerSchemaStub {
  kind: FutureLayerSchemaStubKind;
  target_layer: string;
  schema_only: true;
  migration_allowed_in_l0: false;
  citation_shape: CitationShapeKind | null;
  required_contract_fields: string[];
  forbidden_l0_tables: readonly (typeof l0ForbiddenFutureProductionTables)[number][];
}

export type JsonPrimitive = string | number | boolean | null;
export type JsonValue = JsonPrimitive | { [key: string]: JsonValue } | JsonValue[];
export type JsonObject = { [key: string]: JsonValue };

export const citationShapeContracts: Record<CitationShapeKind, CitationShapeContract> = {
  vod_citation_shape: {
    kind: "vod_citation_shape",
    required_fields: [
      "tenant_id",
      "user_id",
      "source_session_id",
      "source_object_id",
      "evidence_item_id",
      "game_time_start_ms",
      "game_time_end_ms",
      "source_deleted_at"
    ],
    tenant_scoped: true,
    source_scoped: true,
    deletion_aware: true,
    production_table_allowed_in_l0: false
  },
  chat_citation_shape: {
    kind: "chat_citation_shape",
    required_fields: [
      "tenant_id",
      "user_id",
      "match_id",
      "finding_id",
      "claim_id",
      "evidence_item_id",
      "source_deleted_at"
    ],
    tenant_scoped: true,
    source_scoped: true,
    deletion_aware: true,
    production_table_allowed_in_l0: false
  },
  habit_citation_shape: {
    kind: "habit_citation_shape",
    required_fields: [
      "tenant_id",
      "user_id",
      "match_id",
      "practice_habit_stub_id",
      "finding_id",
      "future_evidence_requirement",
      "source_deleted_at"
    ],
    tenant_scoped: true,
    source_scoped: true,
    deletion_aware: true,
    production_table_allowed_in_l0: false
  },
  local_log_citation_shape: {
    kind: "local_log_citation_shape",
    required_fields: [
      "tenant_id",
      "user_id",
      "source_session_id",
      "source_object_id",
      "evidence_item_id",
      "source_deleted_at"
    ],
    tenant_scoped: true,
    source_scoped: true,
    deletion_aware: true,
    production_table_allowed_in_l0: false
  }
};

export const futureLayerSchemaStubs: readonly FutureLayerSchemaStub[] = [
  {
    kind: "practice_habit",
    target_layer: "L4",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: "habit_citation_shape",
    required_contract_fields: ["tenant_id", "user_id", "finding_id", "cue", "action"],
    forbidden_l0_tables: ["practice_habits"]
  },
  {
    kind: "habit_attempt",
    target_layer: "L4",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: "habit_citation_shape",
    required_contract_fields: ["tenant_id", "user_id", "practice_habit_stub_id", "attempt_number"],
    forbidden_l0_tables: ["habit_attempts"]
  },
  {
    kind: "finding_feedback",
    target_layer: "L4",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: null,
    required_contract_fields: ["tenant_id", "user_id", "finding_id", "feedback_value"],
    forbidden_l0_tables: []
  },
  {
    kind: "review_credit",
    target_layer: "L5",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: null,
    required_contract_fields: ["tenant_id", "user_id", "credit_bucket", "usage_event_id"],
    forbidden_l0_tables: ["review_credit_ledger", "subscriptions", "billing_customers"]
  },
  {
    kind: "vod_citation",
    target_layer: "L3A",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: "vod_citation_shape",
    required_contract_fields: ["tenant_id", "user_id", "source_session_id", "evidence_item_id"],
    forbidden_l0_tables: ["vod_assets", "vod_analysis_jobs", "vod_segments"]
  },
  {
    kind: "local_log_citation",
    target_layer: "L8",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: "local_log_citation_shape",
    required_contract_fields: ["tenant_id", "user_id", "source_session_id", "evidence_item_id"],
    forbidden_l0_tables: ["native_capture_sessions", "local_log_windows"]
  },
  {
    kind: "chat_citation",
    target_layer: "L6",
    schema_only: true,
    migration_allowed_in_l0: false,
    citation_shape: "chat_citation_shape",
    required_contract_fields: ["tenant_id", "user_id", "match_id", "finding_id", "evidence_item_id"],
    forbidden_l0_tables: ["coach_chat_threads", "coach_chat_messages", "coach_knowledge_chunks"]
  }
];

export const coachCardQualityGateTestIdRegistry = [
  {
    test_id: "T-L0-UT-151",
    title: "First Coach Card quality gate skeleton",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-UT-274",
    title: "Has at least one evidence-backed major finding",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-CC-IT-012",
    title: "Evidence spine property invariant",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-CC-CT-900",
    title: "Test ID append-only audit",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-SEC-016",
    title: "Publication source eligibility blocks inactive or deleted sources",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-032",
    title: "Quality gate class: source_eligibility",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-033",
    title: "Quality gate class: evidence_normalization",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-034",
    title: "Quality gate class: candidate_claim_generation",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-035",
    title: "Quality gate class: model_structured_output",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-036",
    title: "Quality gate class: claim_evidence_compatibility",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-037",
    title: "Quality gate class: timestamp_alignment",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-038",
    title: "Quality gate class: role_rank_fit",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-039",
    title: "Quality gate class: actionability",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-040",
    title: "Quality gate class: positive_evidence",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-041",
    title: "Quality gate class: prioritization",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-042",
    title: "Quality gate class: final_prose",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-043",
    title: "Quality gate class: publication",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-044",
    title: "Quality gate class: memory_eligibility",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-045",
    title: "Quality gate class: chat_retrieval",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-046",
    title: "Quality gate class: chat_answer",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-UT-311",
    title: "Claim/evidence compatibility before synthesis and publication",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-SEC-019",
    title: "Chat retrieval deterministic DB/service gate",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-CC-047",
    title: "Quality gate order is deterministic",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-IT-900",
    title: "Missing evidence retry/downgrade flow",
    status: "active",
    replacement_id: null
  },
  {
    test_id: "T-L2-IT-904",
    title: "Live-advice fail-closed flow",
    status: "active",
    replacement_id: null
  }
] as const;

export const expectedPublicationQualityGateManifest = {
  manifest_version: "PLAN-FR-9.8-066-to-080.v1",
  stage_count: 15,
  stages: [
    {
      fr_id: "FR-9.8-066",
      gate_id: "source_eligibility",
      test_id: "T-L2-CC-032",
      blocked_resource: "source_sessions",
      default_recovery_action: "block"
    },
    {
      fr_id: "FR-9.8-067",
      gate_id: "evidence_normalization",
      test_id: "T-L2-CC-033",
      blocked_resource: "evidence_items",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-068",
      gate_id: "candidate_claim_generation",
      test_id: "T-L2-CC-034",
      blocked_resource: "coaching_claims",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-069",
      gate_id: "model_structured_output",
      test_id: "T-L2-CC-035",
      blocked_resource: "player_match_reports",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-070",
      gate_id: "claim_evidence_compatibility",
      test_id: "T-L2-CC-036",
      blocked_resource: "claim_evidence_refs",
      default_recovery_action: "downgrade"
    },
    {
      fr_id: "FR-9.8-071",
      gate_id: "timestamp_alignment",
      test_id: "T-L2-CC-037",
      blocked_resource: "evidence_items",
      default_recovery_action: "downgrade"
    },
    {
      fr_id: "FR-9.8-072",
      gate_id: "role_rank_fit",
      test_id: "T-L2-CC-038",
      blocked_resource: "coaching_claims",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-073",
      gate_id: "actionability",
      test_id: "T-L2-CC-039",
      blocked_resource: "player_match_reports",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-074",
      gate_id: "positive_evidence",
      test_id: "T-L2-CC-040",
      blocked_resource: "coaching_findings",
      default_recovery_action: "downgrade"
    },
    {
      fr_id: "FR-9.8-075",
      gate_id: "prioritization",
      test_id: "T-L2-CC-041",
      blocked_resource: "player_match_reports",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-076",
      gate_id: "final_prose",
      test_id: "T-L2-CC-042",
      blocked_resource: "player_match_reports",
      default_recovery_action: "retry"
    },
    {
      fr_id: "FR-9.8-077",
      gate_id: "publication",
      test_id: "T-L2-CC-043",
      blocked_resource: "player_match_reports",
      default_recovery_action: "block"
    },
    {
      fr_id: "FR-9.8-078",
      gate_id: "memory_eligibility",
      test_id: "T-L2-CC-044",
      blocked_resource: "mistake_pattern_occurrences",
      default_recovery_action: "retract"
    },
    {
      fr_id: "FR-9.8-079",
      gate_id: "chat_retrieval",
      test_id: "T-L2-CC-045",
      blocked_resource: "coach_chat_messages",
      default_recovery_action: "block"
    },
    {
      fr_id: "FR-9.8-080",
      gate_id: "chat_answer",
      test_id: "T-L2-CC-046",
      blocked_resource: "coach_chat_messages",
      default_recovery_action: "block"
    }
  ]
} as const;

export const publicationQualityGateStages = [
  {
    gate_id: "source_eligibility",
    test_id: "T-L2-CC-032",
    blocked_resource: "source_sessions",
    default_recovery_action: "block"
  },
  {
    gate_id: "evidence_normalization",
    test_id: "T-L2-CC-033",
    blocked_resource: "evidence_items",
    default_recovery_action: "retry"
  },
  {
    gate_id: "candidate_claim_generation",
    test_id: "T-L2-CC-034",
    blocked_resource: "coaching_claims",
    default_recovery_action: "retry"
  },
  {
    gate_id: "model_structured_output",
    test_id: "T-L2-CC-035",
    blocked_resource: "player_match_reports",
    default_recovery_action: "retry"
  },
  {
    gate_id: "claim_evidence_compatibility",
    test_id: "T-L2-CC-036",
    blocked_resource: "claim_evidence_refs",
    default_recovery_action: "downgrade"
  },
  {
    gate_id: "timestamp_alignment",
    test_id: "T-L2-CC-037",
    blocked_resource: "evidence_items",
    default_recovery_action: "downgrade"
  },
  {
    gate_id: "role_rank_fit",
    test_id: "T-L2-CC-038",
    blocked_resource: "coaching_claims",
    default_recovery_action: "retry"
  },
  {
    gate_id: "actionability",
    test_id: "T-L2-CC-039",
    blocked_resource: "player_match_reports",
    default_recovery_action: "retry"
  },
  {
    gate_id: "positive_evidence",
    test_id: "T-L2-CC-040",
    blocked_resource: "coaching_findings",
    default_recovery_action: "downgrade"
  },
  {
    gate_id: "prioritization",
    test_id: "T-L2-CC-041",
    blocked_resource: "player_match_reports",
    default_recovery_action: "retry"
  },
  {
    gate_id: "final_prose",
    test_id: "T-L2-CC-042",
    blocked_resource: "player_match_reports",
    default_recovery_action: "retry"
  },
  {
    gate_id: "publication",
    test_id: "T-L2-CC-043",
    blocked_resource: "player_match_reports",
    default_recovery_action: "block"
  },
  {
    gate_id: "memory_eligibility",
    test_id: "T-L2-CC-044",
    blocked_resource: "mistake_pattern_occurrences",
    default_recovery_action: "retract"
  },
  {
    gate_id: "chat_retrieval",
    test_id: "T-L2-CC-045",
    blocked_resource: "coach_chat_messages",
    default_recovery_action: "block"
  },
  {
    gate_id: "chat_answer",
    test_id: "T-L2-CC-046",
    blocked_resource: "coach_chat_messages",
    default_recovery_action: "block"
  }
] as const;

export type PublicationQualityGateStage = (typeof publicationQualityGateStages)[number];
export type PublicationQualityGateId = PublicationQualityGateStage["gate_id"];
export type PublicationQualityGateRecoveryAction =
  PublicationQualityGateStage["default_recovery_action"];

export class PublicationQualityGateChainIntegrityError extends Error {
  constructor(reason: string) {
    super(`Publication quality gate chain integrity violation: ${reason}`);
    this.name = "PublicationQualityGateChainIntegrityError";
  }
}

export interface PublicationQualityGateProbe {
  status: QualityCheckStatus;
  error_code: string | null;
  reason: string;
  blocking?: boolean;
  blocked_resource?: string;
  finding_id?: string;
  evidence_item_id?: string;
  recovery_action?: PublicationQualityGateRecoveryAction;
}

export type PublicationQualityGateProbeMap = Partial<
  Record<PublicationQualityGateId, PublicationQualityGateProbe>
>;

export interface PublicationQualityGateDecision {
  gate_id: PublicationQualityGateId;
  check: QualityCheck;
  recovery_action: PublicationQualityGateRecoveryAction;
  blocks_publication: boolean;
  blocks_memory: boolean;
  blocks_chat: boolean;
}

export interface PublicationQualityGateChainResult {
  ok: boolean;
  publication_allowed: boolean;
  memory_allowed: boolean;
  chat_allowed: boolean;
  decisions: PublicationQualityGateDecision[];
  blocking_checks: QualityCheck[];
}

export interface PublicationQualityGateChainOptions {
  stages?: readonly PublicationQualityGateStage[];
}

export function assertPublicationQualityGateChainIntegrity(
  stages: readonly PublicationQualityGateStage[] = publicationQualityGateStages
): void {
  const expectedStages = expectedPublicationQualityGateManifest.stages;
  const activeRegistryIds = new Set(
    coachCardQualityGateTestIdRegistry
      .filter((entry) => entry.status === "active")
      .map((entry) => entry.test_id)
  );
  const seenGateIds = new Set<string>();
  const seenTestIds = new Set<string>();

  if (stages.length !== expectedPublicationQualityGateManifest.stage_count) {
    throw new PublicationQualityGateChainIntegrityError(
      `expected ${expectedPublicationQualityGateManifest.stage_count} stages from ${expectedPublicationQualityGateManifest.manifest_version}, received ${stages.length}`
    );
  }

  for (let index = 0; index < expectedStages.length; index += 1) {
    const expectedStage = expectedStages[index];
    const stage = stages[index];

    if (expectedStage === undefined) {
      throw new PublicationQualityGateChainIntegrityError(
        `missing manifest stage at index ${index}`
      );
    }

    if (stage === undefined) {
      throw new PublicationQualityGateChainIntegrityError(
        `missing stage ${expectedStage.gate_id} at index ${index}`
      );
    }

    if (seenGateIds.has(stage.gate_id)) {
      throw new PublicationQualityGateChainIntegrityError(
        `duplicated gate_id ${stage.gate_id} at index ${index}`
      );
    }
    seenGateIds.add(stage.gate_id);

    if (seenTestIds.has(stage.test_id)) {
      throw new PublicationQualityGateChainIntegrityError(
        `duplicated test_id ${stage.test_id} at index ${index}`
      );
    }
    seenTestIds.add(stage.test_id);

    for (const field of [
      "gate_id",
      "test_id",
      "blocked_resource",
      "default_recovery_action"
    ] as const) {
      if (stage[field] !== expectedStage[field]) {
        throw new PublicationQualityGateChainIntegrityError(
          `stage ${index} expected ${field}=${expectedStage[field]} for ${expectedStage.fr_id}, received ${stage[field]}`
        );
      }
    }

    if (!activeRegistryIds.has(expectedStage.test_id)) {
      throw new PublicationQualityGateChainIntegrityError(
        `expected active TDD owner ${expectedStage.test_id} for ${expectedStage.gate_id}`
      );
    }
  }

  for (const requiredCompanionId of ["T-L2-SEC-016", "T-L2-CC-047"] as const) {
    if (!activeRegistryIds.has(requiredCompanionId)) {
      throw new PublicationQualityGateChainIntegrityError(
        `expected active companion TDD owner ${requiredCompanionId}`
      );
    }
  }
}

export interface RawSourceSnapshot {
  id: string;
  tenant_id: string;
  user_id: string;
  source_session_id: string;
  source_type: EvidenceSourceType;
  source_uri: string;
  payload_sha256: string;
  captured_at: string;
  retention_allowed: boolean;
  source_deleted_at: string | null;
  payload: JsonObject;
}

export interface EvidenceItem {
  id: string;
  tenant_id: string;
  user_id: string;
  source_session_id: string;
  source_object_id: string;
  evidence_scope: EvidenceScope;
  source_type: EvidenceSourceType;
  citation_label: string;
  summary: string;
  source_uri: string | null;
  source_hash: string | null;
  source_lifecycle_status: SourceObjectLifecycleStatus;
  player_visibility: PlayerVisibilityScope;
  camera_perspective: CameraPerspective;
  game_time_start_ms: number | null;
  game_time_end_ms: number | null;
  video_time_start_ms: number | null;
  video_time_end_ms: number | null;
  retrieval_allowed: boolean;
  model_context_allowed: boolean;
  source_deleted_at: string | null;
  metadata: JsonObject;
}

export interface EvidenceCompatibilityResult {
  compatible: boolean;
  support_label: SupportLabel;
  evidence_scope: EvidenceScope;
  player_pov_required: boolean;
  player_pov_available: boolean;
  reason: string;
  limitations: string[];
}

export interface ClaimEvidenceRef {
  id: string;
  claim_id: string;
  finding_id: string;
  tenant_id: string;
  user_id: string;
  source_session_id: string;
  evidence_item_id: string;
  evidence_item_source_object_id: string;
  ref_role: EvidenceRefRole;
  evidence_scope: EvidenceScope;
  support_label: SupportLabel;
  compatibility: EvidenceCompatibilityResult;
  retrieval_allowed: boolean;
  model_context_allowed: boolean;
  source_deleted_at: string | null;
  role_rank_context: RoleRankContext;
}

export interface ClaimLimits {
  known: string[];
  inferred: string[];
  unknown: string[];
}

export interface CoachingClaim {
  id: string;
  finding_id: string;
  tenant_id: string;
  user_id: string;
  match_id: string | null;
  claim_order: number;
  claim_role: ClaimRole;
  claim_type: ClaimType;
  claim_text: string;
  support_label: SupportLabel;
  confidence: number;
  confidence_reason: string | null;
  limits: ClaimLimits;
  evidence_refs: ClaimEvidenceRef[];
  role_rank_context: RoleRankContext;
  role_taxonomy_key: RoleTaxonomyKey;
  habit_pattern_key: HabitPatternKey | null;
  evidence_requirement: EvidenceRequirement;
  requires_vod: boolean;
  requires_local_log: boolean;
  hidden_information_risk: boolean;
  source_deleted_at: string | null;
  quality_status: QualityStatus;
  publication_status: PublicationStatus;
}

export interface CoachingFinding {
  id: string;
  tenant_id: string;
  user_id: string;
  match_id: string;
  reviewed_moment_id: string | null;
  category: string;
  severity: "low" | "medium" | "high";
  title: string;
  what_happened: string;
  why_it_matters: string;
  better_play: string | null;
  positive_feedback: string | null;
  repeatable_cue: string | null;
  data_limitations: string[];
  claims: CoachingClaim[];
  primary_claim_id: string | null;
  role_rank_context: RoleRankContext;
  role_taxonomy_key: RoleTaxonomyKey;
  overall_support_label: SupportLabel;
  confidence: number;
  quality_status: QualityStatus;
  publication_status: PublicationStatus;
}

export interface ReviewWindow {
  id: string;
  tenant_id: string;
  user_id: string;
  match_id: string;
  user_match_subject_id: string | null;
  window_type: ReviewWindowType;
  game_time_start_ms: number;
  game_time_end_ms: number;
  selection_reason: string;
  priority_score: number;
  selected_by: "system" | "user";
  vod_required_for_confidence: boolean;
  role_rank_context: RoleRankContext;
  role_taxonomy_key: RoleTaxonomyKey;
}

export interface ReviewedMoment {
  id: string;
  tenant_id: string;
  user_id: string;
  match_id: string;
  review_window_id: string;
  source_mode: AnalysisLevel;
  title: string;
  coach_verdict: string;
  primary_finding_id: string;
  positive_finding_id: string;
  primary_habit_id: string | null;
  role_rank_context: RoleRankContext;
  role_taxonomy_key: RoleTaxonomyKey;
  quality_status: QualityStatus;
}

export interface ReportEnvelope {
  id: string;
  tenant_id: string;
  user_id: string;
  match_id: string;
  source_session_id: string;
  report_schema_version: string;
  finding_schema_version: string;
  evidence_schema_version: string;
  quality_check_schema_version: string;
  generator_version: string;
  input_digest: string;
  supersedes_report_id: string | null;
  analysis_level: AnalysisLevel;
  reviewed_moment: ReviewedMoment;
  findings: CoachingFinding[];
  primary_finding_id: string;
  role_rank_context: RoleRankContext;
  data_receipt: {
    evidence_used: EvidenceItem[];
    evidence_missing: string[];
    limitations: string[];
    source_session_ids: string[];
    source_object_ids: string[];
    input_digest: string;
  };
  primary_next_game_habit: {
    finding_id: string;
    claim_id: string | null;
    cue: string;
    action: string;
    duration: string;
    success_metric: string;
    future_evidence_requirement: string;
    role_rank_context: RoleRankContext;
    habit_pattern_key: HabitPatternKey;
  };
  positive_behavior_status: PositiveBehaviorStatus;
  quality_status: QualityStatus;
  publication_status: PublicationStatus;
  quality_checks: QualityCheck[];
  source_deleted_at: string | null;
}

export interface QualityCheck {
  id: string;
  tenant_id: string;
  user_id: string;
  check_id: string;
  quality_check_schema_version: string;
  generator_version: string;
  status: QualityCheckStatus;
  error_code: string | null;
  reason: string;
  blocking: boolean;
  blocked_resource: string | null;
  report_id: string | null;
  finding_id: string | null;
  claim_id: string | null;
  evidence_item_id: string | null;
  source_deleted_at: string | null;
}

export interface EvidenceSpineValidationResult {
  ok: boolean;
  errors: QualityCheck[];
}

export interface VodConfirmedClaimEvidenceValidationResult extends EvidenceSpineValidationResult {
  effective_support_label: SupportLabel;
}

interface RoleRankValidationIssue {
  error_code: string;
  reason: string;
}

export function validateRoleRankContext(context: RoleRankContext): EvidenceSpineValidationResult {
  const errors = collectRoleRankContextIssues(context).map((issue) =>
    createStandaloneRoleRankQualityCheck(issue)
  );

  return { ok: errors.length === 0, errors };
}

function collectRoleRankContextIssues(context: RoleRankContext | undefined): RoleRankValidationIssue[] {
  const issues: RoleRankValidationIssue[] = [];
  const rawContext = context as Partial<RoleRankContext> | undefined;

  if (rawContext === undefined || rawContext === null) {
    return [
      {
        error_code: "role_rank_fit_context_missing",
        reason: "Role/rank/depth context is required before publication."
      }
    ];
  }

  if (!roleKeys.includes(rawContext.role as RoleKey)) {
    issues.push({
      error_code: "role_rank_fit_role_mismatch",
      reason: "Role/rank context must use one canonical ranked role."
    });
  }

  if (!rankBandKeys.includes(rawContext.rank_band as RankBandKey)) {
    issues.push({
      error_code: "role_rank_fit_rank_band_mismatch",
      reason: "Role/rank context must use one canonical rank band."
    });
  }

  if (!rankContextSources.includes(rawContext.rank_context_source as RankContextSource)) {
    issues.push({
      error_code: "role_rank_fit_rank_context_source_invalid",
      reason: "Rank context must identify whether rank is verified, user-declared, unknown, or a test fixture."
    });
  }

  if (rawContext.coaching_depth === undefined || rawContext.coaching_depth === null) {
    issues.push({
      error_code: "role_rank_fit_depth_profile_missing",
      reason: "Role/rank context must include the structured coaching depth profile."
    });
  } else {
    const depth = rawContext.coaching_depth as Partial<CoachingDepthProfile>;
    if (
      !coachingDepthProfileKeys.includes(depth.profile_key as CoachingDepthProfileKey) ||
      !rankBandKeys.includes(depth.rank_band as RankBandKey)
    ) {
      issues.push({
        error_code: "role_rank_fit_depth_profile_missing",
        reason: "Coaching depth profile must use canonical profile and rank-band keys."
      });
    }

    if (
      rawContext.rank_band !== undefined &&
      depth.rank_band !== undefined &&
      depth.rank_band !== rawContext.rank_band
    ) {
      issues.push({
        error_code: "role_rank_fit_depth_profile_mismatch",
        reason: "Coaching depth profile must match the subject rank band."
      });
    }
  }

  if (
    rawContext.rank_context_source === "verified_riot_ranked_tier" &&
    !rankTierMatchesBand(rawContext.rank_tier, rawContext.rank_band)
  ) {
    issues.push({
      error_code: "role_rank_fit_rank_band_mismatch",
      reason: "Verified Riot ranked tier must resolve to the same rank band as the role/rank context."
    });
  }

  if (rawContext.rank_context_source === "unknown") {
    if (
      rawContext.rank_band !== "gold_platinum_emerald" ||
      rawContext.coaching_depth?.profile_key !== "moderate_role_pattern_specificity"
    ) {
      issues.push({
        error_code: "role_rank_fit_unknown_rank_without_conservative_default",
        reason: "Unknown rank must use conservative mid-depth defaults."
      });
    }

    if ((rawContext.visible_limits ?? []).length === 0) {
      issues.push({
        error_code: "role_rank_fit_unknown_rank_without_visible_limit",
        reason: "Unknown rank context must expose a visible source limit."
      });
    }
  }

  if (
    rawContext.rank_context_source === "user_declared_unverified" &&
    (rawContext.visible_limits ?? []).length === 0
  ) {
    issues.push({
      error_code: "role_rank_fit_unverified_rank_without_limit",
      reason: "User-declared rank must be labeled unverified before it calibrates coaching depth."
    });
  }

  return issues;
}

function rankTierMatchesBand(rankTier: string | null | undefined, rankBand: RankBandKey | undefined): boolean {
  if (rankTier === null || rankTier === undefined || rankBand === undefined) {
    return false;
  }

  const normalizedTier = rankTier.trim().toLowerCase();
  return (rankTiersByBand[rankBand] as readonly string[]).includes(normalizedTier);
}

function roleTaxonomyKeyBelongsToRole(key: string | null | undefined, role: RoleKey | undefined): boolean {
  return typeof key === "string" && role !== undefined && key.startsWith(`${role}_`);
}

function habitPatternKeyBelongsToRole(key: string | null | undefined, role: RoleKey | undefined): boolean {
  return typeof key === "string" && role !== undefined && key.startsWith(`${role}_`);
}

function createStandaloneRoleRankQualityCheck(issue: RoleRankValidationIssue): QualityCheck {
  return {
    id: `T-L2-CC-038:${issue.error_code}:role-rank-context`,
    tenant_id: "schema-contract",
    user_id: "schema-contract",
    check_id: "T-L2-CC-038",
    quality_check_schema_version: timelineCoachCardQualityCheckSchemaVersion,
    generator_version: deterministicQualityCheckGeneratorVersion,
    status: "blocked",
    error_code: issue.error_code,
    reason: issue.reason,
    blocking: true,
    blocked_resource: "role_rank_context",
    report_id: null,
    finding_id: null,
    claim_id: null,
    evidence_item_id: null,
    source_deleted_at: null
  };
}

export function validateEvidenceSpineFinding(finding: CoachingFinding): EvidenceSpineValidationResult {
  const errors: QualityCheck[] = [];

  errors.push(
    ...collectRoleRankContextIssues(finding.role_rank_context).map((issue) =>
      createQualityCheck(finding, {
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "coaching_findings"
      })
    )
  );

  if (!roleTaxonomyKeyBelongsToRole(finding.role_taxonomy_key, finding.role_rank_context?.role)) {
    errors.push(
      createQualityCheck(finding, {
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_role_taxonomy_mismatch",
        reason: "Finding taxonomy keys must be scoped to the reviewed player's role.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (!isSupportLabel(finding.overall_support_label)) {
    errors.push(
      createQualityCheck(finding, {
        check_id: "T-L0-CT-902",
        error_code: "invalid_finding_support_label",
        reason: "Coaching findings must use canonical overall support labels.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (finding.publication_status === "published" && finding.claims.length === 0) {
    errors.push(
      createQualityCheck(finding, {
        check_id: "T-CC-IT-012",
        error_code: "published_finding_without_claims",
        reason: "Published findings must contain at least one coaching claim.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (finding.publication_status === "published") {
    if (finding.primary_claim_id === null) {
      errors.push(
        createQualityCheck(finding, {
          check_id: "T-CC-IT-012",
          error_code: "published_finding_without_primary_claim",
          reason: "Published findings must identify one primary coaching claim.",
          blocked_resource: "coaching_findings"
        })
      );
    } else if (!finding.claims.some((claim) => claim.id === finding.primary_claim_id)) {
      errors.push(
        createQualityCheck(finding, {
          claim_id: finding.primary_claim_id,
          check_id: "T-CC-IT-012",
          error_code: "primary_claim_not_found",
          reason: "The primary claim id must reference a claim on the same finding.",
          blocked_resource: "coaching_findings"
        })
      );
    }
  }

  for (const claim of finding.claims) {
    const claimErrors = validateCoachingClaim(finding, claim);
    errors.push(...claimErrors);

    if (!isSupportLabel(claim.support_label)) {
      errors.push(
        createQualityCheck(finding, {
          claim_id: claim.id,
          check_id: "T-L0-CT-902",
          error_code: "invalid_support_label",
          reason: "Coaching claims must use canonical support labels.",
          blocked_resource: "coaching_claims"
        })
      );
    }

    if (!claimHasPrimaryEvidenceOrLimitedDataException(claim)) {
      errors.push(
        createQualityCheck(finding, {
          claim_id: claim.id,
          check_id: "T-CC-IT-012",
          error_code: "claim_without_primary_evidence",
          reason:
            "Every claim needs primary evidence unless it is a limited_data limitation claim.",
          blocked_resource: "claim_evidence_refs"
        })
      );
    }

    for (const evidenceRef of claim.evidence_refs) {
      const evidenceRefErrors = validateClaimEvidenceRef(finding, claim, evidenceRef);
      errors.push(...evidenceRefErrors);
    }
  }

  return { ok: errors.length === 0, errors };
}

export function validateReportEnvelope(report: ReportEnvelope): EvidenceSpineValidationResult {
  const errors: QualityCheck[] = [];

  if (report.analysis_level === "timeline_only") {
    errors.push(...validateTimelineCoachCardSchemaVersionContract(report).errors);
  }

  if (report.source_deleted_at !== null) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "report_source_deleted",
        reason: "Reports derived from deleted sources cannot remain publishable.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (report.data_receipt.input_digest !== report.input_digest) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "report_input_digest_mismatch",
        reason: "Report envelopes must keep the rendered data receipt tied to the exact input digest.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (
    report.reviewed_moment.tenant_id !== report.tenant_id ||
    report.reviewed_moment.user_id !== report.user_id ||
    report.reviewed_moment.match_id !== report.match_id
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "reviewed_moment_scope_mismatch",
        reason: "The reviewed moment must stay inside the report tenant, user, and match scope.",
        blocked_resource: "reviewed_moments"
      })
    );
  }

  errors.push(
    ...collectRoleRankContextIssues(report.role_rank_context).map((issue) =>
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "player_match_reports"
      })
    )
  );

  errors.push(
    ...collectRoleRankContextIssues(report.reviewed_moment.role_rank_context).map((issue) =>
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "reviewed_moments"
      })
    )
  );

  if (
    report.reviewed_moment.role_rank_context.role !== report.role_rank_context.role ||
    report.reviewed_moment.role_rank_context.rank_band !== report.role_rank_context.rank_band
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code:
          report.reviewed_moment.role_rank_context.role !== report.role_rank_context.role
            ? "role_rank_fit_role_mismatch"
            : "role_rank_fit_rank_band_mismatch",
        reason: "Reviewed moment role/rank context must match the report subject.",
        blocked_resource: "reviewed_moments"
      })
    );
  }

  if (
    !roleTaxonomyKeyBelongsToRole(
      report.reviewed_moment.role_taxonomy_key,
      report.reviewed_moment.role_rank_context.role
    )
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_role_taxonomy_mismatch",
        reason: "Reviewed moment taxonomy keys must be scoped to the reviewed player's role.",
        blocked_resource: "reviewed_moments"
      })
    );
  }

  const primaryFinding = report.findings.find((finding) => finding.id === report.primary_finding_id);
  if (primaryFinding === undefined) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "report_without_primary_finding",
        reason: "Report envelopes must identify exactly one primary coaching finding.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (report.primary_next_game_habit.finding_id !== report.primary_finding_id) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "primary_habit_finding_mismatch",
        reason: "The primary next-game habit must be tied to the report primary finding.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  errors.push(
    ...collectRoleRankContextIssues(report.primary_next_game_habit.role_rank_context).map((issue) =>
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "player_match_reports"
      })
    )
  );

  if (
    report.primary_next_game_habit.role_rank_context.role !== report.role_rank_context.role ||
    report.primary_next_game_habit.role_rank_context.rank_band !== report.role_rank_context.rank_band
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code:
          report.primary_next_game_habit.role_rank_context.role !== report.role_rank_context.role
            ? "role_rank_fit_role_mismatch"
            : "role_rank_fit_rank_band_mismatch",
        reason: "Primary habit role/rank context must match the report subject.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (
    !habitPatternKeyBelongsToRole(
      report.primary_next_game_habit.habit_pattern_key,
      report.primary_next_game_habit.role_rank_context.role
    )
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_habit_pattern_role_mismatch",
        reason: "Primary next-game habit pattern keys must match the reviewed player's role.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (
    report.primary_next_game_habit.cue.trim() === "" ||
    report.primary_next_game_habit.action.trim() === "" ||
    report.primary_next_game_habit.duration.trim() === "" ||
    report.primary_next_game_habit.success_metric.trim() === "" ||
    report.primary_next_game_habit.future_evidence_requirement.trim() === ""
  ) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "primary_habit_incomplete",
        reason: "The primary next-game habit must include cue, action, duration, success metric, and future evidence requirement.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (report.positive_behavior_status === "missing" && report.quality_status === "pass") {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-CT-024",
        error_code: "positive_behavior_missing_for_pass_report",
        reason: "A passing Coach Card needs evidenced or conservative positive behavior.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  for (const finding of report.findings) {
    if (
      finding.tenant_id !== report.tenant_id ||
      finding.user_id !== report.user_id ||
      finding.match_id !== report.match_id ||
      (finding.reviewed_moment_id !== null && finding.reviewed_moment_id !== report.reviewed_moment.id)
    ) {
      errors.push(
        createReportQualityCheck(report, {
          finding_id: finding.id,
          check_id: "T-L0-CT-024",
          error_code: "report_finding_scope_mismatch",
          reason: "Report findings must stay in the report tenant, user, match, and reviewed-moment scope.",
          blocked_resource: "coaching_findings"
        })
      );
    }

    if (
      finding.role_rank_context.role !== report.role_rank_context.role ||
      finding.role_rank_context.rank_band !== report.role_rank_context.rank_band
    ) {
      errors.push(
        createReportQualityCheck(report, {
          finding_id: finding.id,
          check_id: "T-L2-CC-038",
          error_code:
            finding.role_rank_context.role !== report.role_rank_context.role
              ? "role_rank_fit_role_mismatch"
              : "role_rank_fit_rank_band_mismatch",
          reason: "Finding role/rank context must match the report subject.",
          blocked_resource: "coaching_findings"
        })
      );
    }

    errors.push(...validateEvidenceSpineFinding(finding).errors);
  }

  for (const evidence of report.data_receipt.evidence_used) {
    if (
      evidence.tenant_id !== report.tenant_id ||
      evidence.user_id !== report.user_id ||
      evidence.source_session_id !== report.source_session_id
    ) {
      errors.push(
        createReportQualityCheck(report, {
          evidence_item_id: evidence.id,
          check_id: "T-L0-CT-024",
          error_code: "report_evidence_scope_mismatch",
          reason: "Report data receipts must cite evidence from the same tenant, user, and source session.",
          blocked_resource: "evidence_items"
        })
      );
    }

    if (evidence.source_deleted_at !== null || !evidence.retrieval_allowed || !evidence.model_context_allowed) {
      errors.push(
        createReportQualityCheck(report, {
          evidence_item_id: evidence.id,
          check_id: "T-L0-CT-024",
          error_code: "report_evidence_source_disabled",
          reason: "Deleted or retrieval-disabled evidence cannot remain in a report data receipt.",
          blocked_resource: "evidence_items"
        })
      );
    }
  }

  for (const qualityCheck of report.quality_checks) {
    if (
      qualityCheck.tenant_id !== report.tenant_id ||
      qualityCheck.user_id !== report.user_id ||
      qualityCheck.report_id !== report.id
    ) {
      errors.push(
        createReportQualityCheck(report, {
          check_id: "T-L0-CT-024",
          error_code: "quality_check_scope_mismatch",
          reason: "Report quality checks must stay in the same tenant, user, and report scope.",
          blocked_resource: "report_quality_checks"
        })
      );
    }

    if (qualityCheck.quality_check_schema_version !== report.quality_check_schema_version) {
      errors.push(
        createReportQualityCheck(report, {
          check_id: "T-L2-CT-009",
          error_code: "quality_check_schema_version_mismatch",
          reason: "Report quality checks must use the report's explicit quality-check schema version.",
          blocked_resource: "report_quality_checks"
        })
      );
    }

    if (qualityCheck.status === "blocked" || qualityCheck.blocking) {
      errors.push(qualityCheck);
    }
  }

  return { ok: errors.length === 0, errors };
}

export function validateTimelineCoachCardSchemaVersionContract(
  report: ReportEnvelope
): EvidenceSpineValidationResult {
  const errors: QualityCheck[] = [];
  const expected = timelineCoachCardSchemaVersionContract;
  const versionFields = [
    "report_schema_version",
    "finding_schema_version",
    "evidence_schema_version",
    "quality_check_schema_version",
    "generator_version"
  ] as const;

  for (const field of versionFields) {
    if (report[field] !== expected[field]) {
      errors.push(
        createReportQualityCheck(report, {
          check_id: "T-L2-CT-009",
          error_code: `${field}_mismatch`,
          reason: `Timeline Coach Card reports must use ${expected[field]} for ${field}.`,
          blocked_resource: "player_match_reports"
        })
      );
    }
  }

  if (report.input_digest.trim() === "") {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-SEC-022",
        error_code: "missing_input_digest",
        reason: "Timeline Coach Card reports must carry the digest of exact source inputs.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  if (report.supersedes_report_id === report.id) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-CT-009",
        error_code: "report_revision_self_reference",
        reason: "A regenerated Coach Card revision cannot supersede itself.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  return { ok: errors.length === 0, errors };
}

export function validateCoachingClaim(finding: CoachingFinding, claim: CoachingClaim): QualityCheck[] {
  const errors: QualityCheck[] = [];

  errors.push(
    ...collectRoleRankContextIssues(claim.role_rank_context).map((issue) =>
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "coaching_claims"
      })
    )
  );

  if (
    claim.role_rank_context.role !== finding.role_rank_context.role ||
    claim.role_rank_context.rank_band !== finding.role_rank_context.rank_band
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code:
          claim.role_rank_context.role !== finding.role_rank_context.role
            ? "role_rank_fit_role_mismatch"
            : "role_rank_fit_rank_band_mismatch",
        reason: "Claim role/rank context must match the parent finding.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (!roleTaxonomyKeyBelongsToRole(claim.role_taxonomy_key, claim.role_rank_context?.role)) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_role_taxonomy_mismatch",
        reason: "Claim taxonomy keys must be scoped to the reviewed player's role.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (
    claim.habit_pattern_key !== null &&
    !habitPatternKeyBelongsToRole(claim.habit_pattern_key, claim.role_rank_context?.role)
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_habit_pattern_role_mismatch",
        reason: "Claim habit pattern keys must match the reviewed player's role.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (
    claim.evidence_requirement === "replay_world_vod_required" &&
    !claim.evidence_refs.some((ref) =>
      ["replay_world_vod", "replay_player_fog_vod", "uploaded_player_pov_vod"].includes(
        ref.evidence_scope
      )
    )
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_timeline_only_visual_claim",
        reason: "Visual-only wave, spacing, target, and execution claims require VOD evidence.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (
    claim.evidence_requirement === "player_pov_vod_required" &&
    !claim.evidence_refs.some(
      (ref) =>
        ref.evidence_scope === "uploaded_player_pov_vod" &&
        ref.compatibility.player_pov_required &&
        ref.compatibility.player_pov_available
    )
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L2-CC-038",
        error_code: "role_rank_fit_player_pov_required",
        reason:
          "Camera, cursor, screen-attention, and original UI claims require uploaded player-POV evidence.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  if (
    claim.tenant_id !== finding.tenant_id ||
    claim.user_id !== finding.user_id ||
    claim.finding_id !== finding.id ||
    (claim.match_id !== null && claim.match_id !== finding.match_id)
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L0-CT-025",
        error_code: "coaching_claim_scope_mismatch",
        reason: "Coaching claims must stay in the same tenant, user, finding, and match scope.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (claim.source_deleted_at !== null) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L0-CT-025",
        error_code: "coaching_claim_source_deleted",
        reason: "Claims derived from deleted sources cannot remain publishable.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (claim.hidden_information_risk) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-CC-IT-012",
        error_code: "hidden_information_risk_claim",
        reason: "Evidence-backed findings must not publish hidden-information-risk claims.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (claim.confidence < 0 || claim.confidence > 1) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L0-CT-025",
        error_code: "claim_confidence_out_of_range",
        reason: "Claim confidence must be a normalized value from 0 to 1.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  if (
    claim.limits.known.length === 0 &&
    claim.limits.inferred.length === 0 &&
    claim.limits.unknown.length === 0
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L0-CT-025",
        error_code: "claim_limits_missing",
        reason: "Claims must describe known, inferred, or unknown limits for evidence review.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  return errors;
}

export function evidenceScopeHasPlayerPov(evidenceScope: EvidenceScope): boolean {
  return evidenceScope === "uploaded_player_pov_vod";
}

export function evidenceScopeSupportsLabel(
  supportLabel: SupportLabel,
  evidenceScope: EvidenceScope
): boolean {
  return supportLabelPolicies[supportLabel].primary_evidence_scopes.includes(evidenceScope);
}

export function isEvidenceBackedMajorFinding(finding: CoachingFinding): boolean {
  if (
    finding.publication_status !== "published" ||
    finding.quality_status !== "pass" ||
    finding.overall_support_label === "limited_data"
  ) {
    return false;
  }

  if (finding.severity !== "medium" && finding.severity !== "high") {
    return false;
  }

  if (
    finding.what_happened.trim() === "" ||
    finding.why_it_matters.trim() === "" ||
    finding.repeatable_cue === null ||
    finding.repeatable_cue.trim() === "" ||
    finding.data_limitations.length === 0
  ) {
    return false;
  }

  return finding.claims.some((claim) => {
    if (
      claim.claim_role === "limitation" ||
      claim.support_label === "limited_data" ||
      claim.publication_status !== "published" ||
      claim.quality_status !== "pass"
    ) {
      return false;
    }

    return claim.evidence_refs.some(
      (evidenceRef) =>
        evidenceRef.ref_role === "primary" &&
        evidenceRef.retrieval_allowed &&
        evidenceRef.model_context_allowed &&
        evidenceRef.source_deleted_at === null &&
        evidenceRef.support_label === claim.support_label &&
        evidenceScopeSupportsLabel(evidenceRef.support_label, evidenceRef.evidence_scope)
    );
  });
}

export function validateFirstCoachCardQualityGate(
  report: ReportEnvelope
): EvidenceSpineValidationResult {
  const errors = [...validateReportEnvelope(report).errors];
  const primaryFinding = report.findings.find((finding) => finding.id === report.primary_finding_id);

  if (report.reviewed_moment.coach_verdict.trim() === "") {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-UT-151",
        error_code: "coach_card_missing_verdict",
        reason: "The first Coach Card quality gate requires one coach verdict.",
        blocked_resource: "reviewed_moments"
      })
    );
  }

  if (primaryFinding?.severity === "high" && primaryFinding.overall_support_label === "limited_data") {
    errors.push(
      createReportQualityCheck(report, {
        finding_id: primaryFinding.id,
        check_id: "T-L0-UT-151",
        error_code: "critical_finding_limited_data",
        reason: "Limited data cannot be used as the support label for a critical primary finding.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (!report.findings.some(isEvidenceBackedMajorFinding)) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L2-UT-274",
        error_code: "report_without_evidence_backed_major_finding",
        reason: "A publishable Coach Card needs at least one evidence-backed major finding.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (primaryFinding !== undefined && !isEvidenceBackedMajorFinding(primaryFinding)) {
    errors.push(
      createReportQualityCheck(report, {
        finding_id: primaryFinding.id,
        check_id: "T-L2-UT-274",
        error_code: "primary_finding_not_evidence_backed",
        reason: "The primary Coach Card finding must be a published evidence-backed major finding.",
        blocked_resource: "coaching_findings"
      })
    );
  }

  if (report.primary_next_game_habit.claim_id === null) {
    errors.push(
      createReportQualityCheck(report, {
        check_id: "T-L0-UT-151",
        error_code: "primary_habit_without_claim",
        reason: "The first Coach Card quality gate requires the habit to cite one primary claim.",
        blocked_resource: "player_match_reports"
      })
    );
  } else if (
    primaryFinding !== undefined &&
    !primaryFinding.claims.some((claim) => claim.id === report.primary_next_game_habit.claim_id)
  ) {
    errors.push(
      createReportQualityCheck(report, {
        finding_id: primaryFinding.id,
        check_id: "T-L0-UT-151",
        error_code: "primary_habit_claim_not_found",
        reason: "The primary habit claim must belong to the primary finding.",
        blocked_resource: "player_match_reports"
      })
    );
  }

  const primaryFindingEvidenceRefs =
    primaryFinding?.claims.flatMap((claim) =>
      claim.evidence_refs.filter((evidenceRef) => evidenceRef.ref_role === "primary")
    ) ?? [];

  if (
    primaryFindingEvidenceRefs.some(
      (evidenceRef) =>
        !evidenceScopeSupportsLabel(evidenceRef.support_label, evidenceRef.evidence_scope)
    )
  ) {
    errors.push(
      createReportQualityCheck(report, {
        finding_id: primaryFinding?.id ?? report.primary_finding_id,
        check_id: "T-L0-UT-151",
        error_code: "primary_support_label_scope_mismatch",
        reason: "Primary Coach Card evidence must match the canonical support-label policy.",
        blocked_resource: "evidence_items"
      })
    );
  }

  return { ok: errors.length === 0, errors };
}

export function runPublicationQualityGateChain(
  report: ReportEnvelope,
  probes: PublicationQualityGateProbeMap = {},
  options: PublicationQualityGateChainOptions = {}
): PublicationQualityGateChainResult {
  const stages = options.stages ?? publicationQualityGateStages;
  assertPublicationQualityGateChainIntegrity(stages);

  const firstCoachCardResult = validateFirstCoachCardQualityGate(report);
  const decisions: PublicationQualityGateDecision[] = [];

  for (const stage of stages) {
    const probe =
      probes[stage.gate_id] ?? defaultPublicationQualityGateProbe(stage, firstCoachCardResult);
    const check = createPublicationQualityGateCheck(report, stage, probe);
    const blocksPublication = check.status === "blocked" || check.blocking;
    const recoveryAction = probe.recovery_action ?? stage.default_recovery_action;

    decisions.push({
      gate_id: stage.gate_id,
      check,
      recovery_action: recoveryAction,
      blocks_publication: blocksPublication,
      blocks_memory: blocksPublication,
      blocks_chat: blocksPublication
    });

    if (blocksPublication) {
      break;
    }
  }

  const blockingChecks = decisions
    .filter((decision) => decision.blocks_publication)
    .map((decision) => decision.check);

  return {
    ok: blockingChecks.length === 0,
    publication_allowed: blockingChecks.length === 0,
    memory_allowed: blockingChecks.length === 0,
    chat_allowed: blockingChecks.length === 0,
    decisions,
    blocking_checks: blockingChecks
  };
}

export function validateClaimEvidenceRef(
  finding: CoachingFinding,
  claim: CoachingClaim,
  evidenceRef: ClaimEvidenceRef
): QualityCheck[] {
  const errors: QualityCheck[] = [];

  errors.push(
    ...collectRoleRankContextIssues(evidenceRef.role_rank_context).map((issue) =>
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L2-CC-038",
        error_code: issue.error_code,
        reason: issue.reason,
        blocked_resource: "claim_evidence_refs"
      })
    )
  );

  if (
    evidenceRef.role_rank_context.role !== claim.role_rank_context.role ||
    evidenceRef.role_rank_context.rank_band !== claim.role_rank_context.rank_band
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L2-CC-038",
        error_code:
          evidenceRef.role_rank_context.role !== claim.role_rank_context.role
            ? "role_rank_fit_role_mismatch"
            : "role_rank_fit_rank_band_mismatch",
        reason: "Claim evidence refs must keep the same role/rank context as their claim.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  if (
    evidenceRef.tenant_id !== claim.tenant_id ||
    evidenceRef.user_id !== claim.user_id ||
    evidenceRef.finding_id !== claim.finding_id ||
    evidenceRef.claim_id !== claim.id
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L0-CT-025",
        error_code: "claim_evidence_ref_scope_mismatch",
        reason: "Claim evidence refs must stay in the same tenant, user, finding, and claim scope.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  if (
    evidenceRef.source_deleted_at !== null ||
    !evidenceRef.retrieval_allowed ||
    !evidenceRef.model_context_allowed
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L0-CT-025",
        error_code: "claim_evidence_ref_source_disabled",
        reason: "Deleted or retrieval-disabled evidence cannot support a published claim.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  if (
    evidenceRef.support_label !== claim.support_label ||
    evidenceRef.support_label !== evidenceRef.compatibility.support_label ||
    evidenceRef.evidence_scope !== evidenceRef.compatibility.evidence_scope
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L0-CT-025",
        error_code: "claim_evidence_ref_compatibility_mismatch",
        reason:
          "Claim evidence refs must keep support labels and evidence scopes aligned with compatibility results.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  if (
    evidenceRef.compatibility.player_pov_required &&
    !evidenceScopeHasPlayerPov(evidenceRef.evidence_scope)
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidenceRef.evidence_item_id,
        check_id: "T-L0-CT-025",
        error_code: "player_pov_required_but_unavailable",
        reason: "Replay-world VOD cannot satisfy player-POV evidence requirements.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  return errors;
}

export function validateVodConfirmedClaimEvidence(
  finding: CoachingFinding,
  claim: CoachingClaim,
  evidenceItems: readonly EvidenceItem[]
): VodConfirmedClaimEvidenceValidationResult {
  const errors: QualityCheck[] = [];

  if (claim.support_label !== "vod_confirmed") {
    return {
      ok: true,
      errors,
      effective_support_label: claim.support_label
    };
  }

  if (!finding.claims.some((findingClaim) => findingClaim.id === claim.id)) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L3B-UT-028",
        error_code: "vod_confirmed_claim_not_on_finding",
        reason: "vod_confirmed claims must be canonical coaching_claims under coaching_findings.",
        blocked_resource: "coaching_claims"
      })
    );
  }

  const primaryEvidenceRefs = claim.evidence_refs.filter(
    (evidenceRef) => evidenceRef.ref_role === "primary"
  );
  if (primaryEvidenceRefs.length === 0) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        check_id: "T-L0-SEC-023",
        error_code: "vod_confirmed_without_primary_evidence",
        reason: "vod_confirmed claims require at least one primary VOD evidence item.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  for (const evidenceRef of primaryEvidenceRefs) {
    const evidence = evidenceItems.find((item) => item.id === evidenceRef.evidence_item_id);

    if (evidence === undefined) {
      errors.push(
        createQualityCheck(finding, {
          claim_id: claim.id,
          evidence_item_id: evidenceRef.evidence_item_id,
          check_id: "T-L0-SEC-023",
          error_code: "vod_confirmed_primary_evidence_missing",
          reason: "vod_confirmed primary evidence refs must resolve to durable evidence items.",
          blocked_resource: "evidence_items"
        })
      );
      continue;
    }

    errors.push(...validateResolvedVodConfirmedEvidence(finding, claim, evidenceRef, evidence));
  }

  return {
    ok: errors.length === 0,
    errors,
    effective_support_label: errors.length === 0 ? "vod_confirmed" : "limited_data"
  };
}

function validateResolvedVodConfirmedEvidence(
  finding: CoachingFinding,
  claim: CoachingClaim,
  evidenceRef: ClaimEvidenceRef,
  evidence: EvidenceItem
): QualityCheck[] {
  const errors: QualityCheck[] = [];

  if (!vodConfirmedEvidenceItemHasAllowedSourceType(evidence)) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidence.id,
        check_id: "T-L0-SEC-023",
        error_code: "vod_confirmed_invalid_source_type",
        reason: "vod_confirmed primary evidence must use vod_segment or vod_observation source types.",
        blocked_resource: "evidence_items"
      })
    );
  }

  if (
    evidence.source_deleted_at !== null ||
    !evidence.retrieval_allowed ||
    !evidence.model_context_allowed
  ) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidence.id,
        check_id: "T-L0-SEC-023",
        error_code: "vod_confirmed_source_deleted",
        reason: "vod_confirmed primary evidence must come from a non-deleted source.",
        blocked_resource: "evidence_items"
      })
    );
  }

  if (!renderedVodEvidenceHasIntegrityForVodConfirmed(evidence)) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidence.id,
        check_id: "T-L3B-IT-038",
        error_code: "vod_confirmed_render_integrity_too_low",
        reason:
          "Rendered replay VOD needs checksum, visible clip, and sufficient alignment confidence before it can support vod_confirmed.",
        blocked_resource: "evidence_items"
      })
    );
  }

  if (evidenceRef.compatibility.player_pov_required && !evidenceScopeHasPlayerPov(evidence.evidence_scope)) {
    errors.push(
      createQualityCheck(finding, {
        claim_id: claim.id,
        evidence_item_id: evidence.id,
        check_id: "T-L3B-CC-900",
        error_code: "replay_world_vod_not_player_pov",
        reason:
          "Replay-world VOD cannot uphold vod_confirmed for camera, cursor, screen-attention, original UI, comms, or intent claims.",
        blocked_resource: "claim_evidence_refs"
      })
    );
  }

  return errors;
}

export function claimHasPrimaryEvidenceOrLimitedDataException(claim: CoachingClaim): boolean {
  if (claim.evidence_refs.some((ref) => ref.ref_role === "primary")) {
    return true;
  }

  return claim.support_label === "limited_data" && claim.claim_role === "limitation";
}

export function vodConfirmedEvidenceItemHasAllowedSourceType(
  evidence: EvidenceItem
): evidence is EvidenceItem & { source_type: VodConfirmedPrimaryEvidenceSourceType } {
  return vodConfirmedPrimaryEvidenceSourceTypes.includes(
    evidence.source_type as VodConfirmedPrimaryEvidenceSourceType
  );
}

export function renderedVodEvidenceHasIntegrityForVodConfirmed(evidence: EvidenceItem): boolean {
  if (
    evidence.evidence_scope !== "replay_world_vod" &&
    evidence.evidence_scope !== "replay_player_fog_vod"
  ) {
    return true;
  }

  return (
    typeof evidence.metadata.render_asset_sha256 === "string" &&
    evidence.metadata.render_asset_sha256.trim() !== "" &&
    evidence.metadata.visible_clip === true &&
    typeof evidence.metadata.render_alignment_confidence === "number" &&
    evidence.metadata.render_alignment_confidence >= vodConfirmedMinimumAlignmentConfidence
  );
}

function createQualityCheck(
  finding: CoachingFinding,
  values: {
    check_id: string;
    error_code: string;
    reason: string;
    blocked_resource: string;
    claim_id?: string;
    evidence_item_id?: string;
  }
): QualityCheck {
  return {
    id: `${values.check_id}:${values.error_code}:${values.claim_id ?? finding.id}`,
    tenant_id: finding.tenant_id,
    user_id: finding.user_id,
    check_id: values.check_id,
    quality_check_schema_version: "quality_check.v1",
    generator_version: "deterministic-validator.v1",
    status: "blocked",
    error_code: values.error_code,
    reason: values.reason,
    blocking: true,
    blocked_resource: values.blocked_resource,
    report_id: null,
    finding_id: finding.id,
    claim_id: values.claim_id ?? null,
    evidence_item_id: values.evidence_item_id ?? null,
    source_deleted_at: null
  };
}

function createReportQualityCheck(
  report: ReportEnvelope,
  values: {
    check_id: string;
    error_code: string;
    reason: string;
    blocked_resource: string;
    finding_id?: string;
    evidence_item_id?: string;
  }
): QualityCheck {
  return {
    id: `${values.check_id}:${values.error_code}:${values.finding_id ?? report.id}`,
    tenant_id: report.tenant_id,
    user_id: report.user_id,
    check_id: values.check_id,
    quality_check_schema_version: report.quality_check_schema_version,
    generator_version: "deterministic-validator.v1",
    status: "blocked",
    error_code: values.error_code,
    reason: values.reason,
    blocking: true,
    blocked_resource: values.blocked_resource,
    report_id: report.id,
    finding_id: values.finding_id ?? null,
    claim_id: null,
    evidence_item_id: values.evidence_item_id ?? null,
    source_deleted_at: report.source_deleted_at
  };
}

function defaultPublicationQualityGateProbe(
  stage: PublicationQualityGateStage,
  firstCoachCardResult: EvidenceSpineValidationResult
): PublicationQualityGateProbe {
  if (stage.gate_id === "publication" && firstCoachCardResult.errors.length > 0) {
    const firstError = firstCoachCardResult.errors[0];
    const probe: PublicationQualityGateProbe = {
      status: "blocked",
      error_code: firstError?.error_code ?? "publication_quality_gate_failed",
      reason: firstError?.reason ?? "Publication blocked by the first Coach Card quality gate.",
      blocked_resource: firstError?.blocked_resource ?? stage.blocked_resource,
      recovery_action: stage.default_recovery_action
    };

    if (firstError?.finding_id !== null && firstError?.finding_id !== undefined) {
      probe.finding_id = firstError.finding_id;
    }

    if (firstError?.evidence_item_id !== null && firstError?.evidence_item_id !== undefined) {
      probe.evidence_item_id = firstError.evidence_item_id;
    }

    return probe;
  }

  return {
    status: "pass",
    error_code: null,
    reason: `${stage.gate_id} passed deterministic publication validation.`
  };
}

function createPublicationQualityGateCheck(
  report: ReportEnvelope,
  stage: PublicationQualityGateStage,
  probe: PublicationQualityGateProbe
): QualityCheck {
  const blocking = probe.blocking ?? probe.status === "blocked";

  return {
    id: `${stage.test_id}:${stage.gate_id}:${report.id}`,
    tenant_id: report.tenant_id,
    user_id: report.user_id,
    check_id: stage.test_id,
    quality_check_schema_version: report.quality_check_schema_version,
    generator_version: "deterministic-validator.v1",
    status: probe.status,
    error_code: probe.error_code,
    reason: probe.reason,
    blocking,
    blocked_resource: blocking ? probe.blocked_resource ?? stage.blocked_resource : null,
    report_id: report.id,
    finding_id: probe.finding_id ?? null,
    claim_id: null,
    evidence_item_id: probe.evidence_item_id ?? null,
    source_deleted_at: report.source_deleted_at
  };
}

const stringSchema = { type: "string" } as const;
const nullableStringSchema = { type: ["string", "null"] } as const;
const numberSchema = { type: "number" } as const;
const booleanSchema = { type: "boolean" } as const;
const stringArraySchema = { type: "array", items: stringSchema } as const;

export const roleRankContextJsonSchema = {
  $id: "https://schemas.lolcoach.local/role-rank-context.schema.json",
  title: "RoleRankContext",
  type: "object",
  additionalProperties: false,
  required: [
    "role",
    "rank_band",
    "rank_context_source",
    "rank_tier",
    "coaching_depth",
    "visible_limits"
  ],
  properties: {
    role: { type: "string", enum: roleKeys },
    rank_band: { type: "string", enum: rankBandKeys },
    rank_context_source: { type: "string", enum: rankContextSources },
    rank_tier: nullableStringSchema,
    coaching_depth: {
      type: "object",
      required: [
        "profile_key",
        "rank_band",
        "candidate_selection",
        "model_context",
        "validation",
        "final_prose",
        "habit_generation",
        "memory_matching"
      ],
      properties: {
        profile_key: { type: "string", enum: coachingDepthProfileKeys },
        rank_band: { type: "string", enum: rankBandKeys },
        candidate_selection: stringSchema,
        model_context: stringSchema,
        validation: stringSchema,
        final_prose: stringSchema,
        habit_generation: stringSchema,
        memory_matching: stringSchema
      }
    },
    visible_limits: stringArraySchema
  }
} as const;

export const evidenceItemJsonSchema = {
  $id: "https://schemas.lolcoach.local/evidence-item.schema.json",
  title: "EvidenceItem",
  type: "object",
  additionalProperties: false,
  required: [
    "id",
    "tenant_id",
    "user_id",
    "source_session_id",
    "source_object_id",
    "evidence_scope",
    "source_type",
    "citation_label",
    "summary",
    "source_uri",
    "source_hash",
    "source_lifecycle_status",
    "player_visibility",
    "camera_perspective",
    "game_time_start_ms",
    "game_time_end_ms",
    "video_time_start_ms",
    "video_time_end_ms",
    "retrieval_allowed",
    "model_context_allowed",
    "source_deleted_at",
    "metadata"
  ],
  properties: {
    id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    source_session_id: stringSchema,
    source_object_id: stringSchema,
    evidence_scope: { type: "string", enum: evidenceScopes },
    source_type: { type: "string", enum: evidenceSourceTypes },
    citation_label: stringSchema,
    summary: stringSchema,
    source_uri: nullableStringSchema,
    source_hash: nullableStringSchema,
    source_lifecycle_status: { type: "string", enum: sourceObjectLifecycleStatuses },
    player_visibility: { type: "string", enum: playerVisibilityScopes },
    camera_perspective: { type: "string", enum: cameraPerspectives },
    game_time_start_ms: { type: ["number", "null"] },
    game_time_end_ms: { type: ["number", "null"] },
    video_time_start_ms: { type: ["number", "null"] },
    video_time_end_ms: { type: ["number", "null"] },
    retrieval_allowed: booleanSchema,
    model_context_allowed: booleanSchema,
    source_deleted_at: nullableStringSchema,
    metadata: { type: "object" }
  }
} as const;

export const claimEvidenceRefJsonSchema = {
  $id: "https://schemas.lolcoach.local/claim-evidence-ref.schema.json",
  title: "ClaimEvidenceRef",
  type: "object",
  additionalProperties: false,
  required: [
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
  ],
  properties: {
    id: stringSchema,
    claim_id: stringSchema,
    finding_id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    source_session_id: stringSchema,
    evidence_item_id: stringSchema,
    evidence_item_source_object_id: stringSchema,
    ref_role: { type: "string", enum: evidenceRefRoles },
    evidence_scope: { type: "string", enum: evidenceScopes },
    support_label: { type: "string", enum: supportLabels },
    compatibility: { type: "object" },
    retrieval_allowed: booleanSchema,
    model_context_allowed: booleanSchema,
    source_deleted_at: nullableStringSchema,
    role_rank_context: roleRankContextJsonSchema
  }
} as const;

export const coachingClaimJsonSchema = {
  $id: "https://schemas.lolcoach.local/coaching-claim.schema.json",
  title: "CoachingClaim",
  type: "object",
  additionalProperties: false,
  required: [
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
  ],
  properties: {
    id: stringSchema,
    finding_id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    match_id: nullableStringSchema,
    claim_order: numberSchema,
    claim_role: { type: "string", enum: claimRoles },
    claim_type: { type: "string", enum: claimTypes },
    claim_text: stringSchema,
    support_label: { type: "string", enum: supportLabels },
    confidence: numberSchema,
    confidence_reason: nullableStringSchema,
    limits: { type: "object" },
    evidence_refs: { type: "array", items: claimEvidenceRefJsonSchema },
    role_rank_context: roleRankContextJsonSchema,
    role_taxonomy_key: stringSchema,
    habit_pattern_key: nullableStringSchema,
    evidence_requirement: { type: "string", enum: evidenceRequirements },
    requires_vod: booleanSchema,
    requires_local_log: booleanSchema,
    hidden_information_risk: booleanSchema,
    source_deleted_at: nullableStringSchema,
    quality_status: { type: "string", enum: qualityStatuses },
    publication_status: { type: "string", enum: publicationStatuses }
  }
} as const;

export const coachingFindingJsonSchema = {
  $id: "https://schemas.lolcoach.local/coaching-finding.schema.json",
  title: "CoachingFinding",
  type: "object",
  additionalProperties: false,
  required: [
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
  ],
  properties: {
    id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    match_id: stringSchema,
    reviewed_moment_id: nullableStringSchema,
    category: stringSchema,
    severity: { type: "string", enum: ["low", "medium", "high"] },
    title: stringSchema,
    what_happened: stringSchema,
    why_it_matters: stringSchema,
    better_play: nullableStringSchema,
    positive_feedback: nullableStringSchema,
    repeatable_cue: nullableStringSchema,
    data_limitations: stringArraySchema,
    claims: { type: "array", items: coachingClaimJsonSchema },
    primary_claim_id: nullableStringSchema,
    role_rank_context: roleRankContextJsonSchema,
    role_taxonomy_key: stringSchema,
    overall_support_label: { type: "string", enum: supportLabels },
    confidence: numberSchema,
    quality_status: { type: "string", enum: qualityStatuses },
    publication_status: { type: "string", enum: publicationStatuses }
  }
} as const;

export const reportEnvelopeJsonSchema = {
  $id: "https://schemas.lolcoach.local/report-envelope.schema.json",
  title: "ReportEnvelope",
  type: "object",
  additionalProperties: false,
  required: [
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
  ],
  properties: {
    id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    match_id: stringSchema,
    source_session_id: stringSchema,
    report_schema_version: stringSchema,
    finding_schema_version: stringSchema,
    evidence_schema_version: stringSchema,
    quality_check_schema_version: stringSchema,
    generator_version: stringSchema,
    input_digest: stringSchema,
    supersedes_report_id: nullableStringSchema,
    analysis_level: { type: "string", enum: analysisLevels },
    reviewed_moment: { type: "object" },
    findings: { type: "array", items: coachingFindingJsonSchema },
    primary_finding_id: stringSchema,
    role_rank_context: roleRankContextJsonSchema,
    data_receipt: { type: "object" },
    primary_next_game_habit: { type: "object" },
    positive_behavior_status: { type: "string", enum: positiveBehaviorStatuses },
    quality_status: { type: "string", enum: qualityStatuses },
    publication_status: { type: "string", enum: publicationStatuses },
    quality_checks: { type: "array", items: { type: "object" } },
    source_deleted_at: nullableStringSchema
  }
} as const;

export const qualityCheckJsonSchema = {
  $id: "https://schemas.lolcoach.local/quality-check.schema.json",
  title: "QualityCheck",
  type: "object",
  additionalProperties: false,
  required: [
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
  ],
  properties: {
    id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    check_id: stringSchema,
    quality_check_schema_version: stringSchema,
    generator_version: stringSchema,
    status: { type: "string", enum: qualityCheckStatuses },
    error_code: nullableStringSchema,
    reason: stringSchema,
    blocking: booleanSchema,
    blocked_resource: nullableStringSchema,
    report_id: nullableStringSchema,
    finding_id: nullableStringSchema,
    claim_id: nullableStringSchema,
    evidence_item_id: nullableStringSchema,
    source_deleted_at: nullableStringSchema
  }
} as const;

export const timelineCoachCardSchemaVersionContractJsonSchema = {
  $id: "https://schemas.lolcoach.local/timeline-coach-card-schema-version-contract.schema.json",
  title: "TimelineCoachCardSchemaVersionContract",
  type: "object",
  additionalProperties: false,
  required: [
    "report_schema_version",
    "finding_schema_version",
    "evidence_schema_version",
    "quality_check_schema_version",
    "generator_version",
    "input_digest_required",
    "supersedes_report_id_required",
    "revision_policy"
  ],
  properties: {
    report_schema_version: { const: timelineCoachCardReportSchemaVersion },
    finding_schema_version: { const: timelineCoachCardFindingSchemaVersion },
    evidence_schema_version: { const: timelineCoachCardEvidenceSchemaVersion },
    quality_check_schema_version: { const: timelineCoachCardQualityCheckSchemaVersion },
    generator_version: { const: timelineCoachCardReportGeneratorVersion },
    input_digest_required: { const: true },
    supersedes_report_id_required: { const: true },
    revision_policy: { const: "new_revision_for_vod_or_local_log_enrichment" }
  }
} as const;

export const rawSourceSnapshotJsonSchema = {
  $id: "https://schemas.lolcoach.local/raw-source-snapshot.schema.json",
  title: "RawSourceSnapshot",
  type: "object",
  additionalProperties: false,
  required: [
    "id",
    "tenant_id",
    "user_id",
    "source_session_id",
    "source_type",
    "source_uri",
    "payload_sha256",
    "captured_at",
    "retention_allowed",
    "source_deleted_at",
    "payload"
  ],
  properties: {
    id: stringSchema,
    tenant_id: stringSchema,
    user_id: stringSchema,
    source_session_id: stringSchema,
    source_type: { type: "string", enum: evidenceSourceTypes },
    source_uri: stringSchema,
    payload_sha256: stringSchema,
    captured_at: stringSchema,
    retention_allowed: booleanSchema,
    source_deleted_at: nullableStringSchema,
    payload: { type: "object" }
  }
} as const;

export const citationShapeContractJsonSchema = {
  $id: "https://schemas.lolcoach.local/citation-shape-contract.schema.json",
  title: "CitationShapeContract",
  type: "object",
  additionalProperties: false,
  required: [
    "kind",
    "required_fields",
    "tenant_scoped",
    "source_scoped",
    "deletion_aware",
    "production_table_allowed_in_l0"
  ],
  properties: {
    kind: { type: "string", enum: citationShapeKinds },
    required_fields: stringArraySchema,
    tenant_scoped: booleanSchema,
    source_scoped: booleanSchema,
    deletion_aware: booleanSchema,
    production_table_allowed_in_l0: booleanSchema
  }
} as const;

export const futureLayerSchemaStubJsonSchema = {
  $id: "https://schemas.lolcoach.local/future-layer-schema-stub.schema.json",
  title: "FutureLayerSchemaStub",
  type: "object",
  additionalProperties: false,
  required: [
    "kind",
    "target_layer",
    "schema_only",
    "migration_allowed_in_l0",
    "citation_shape",
    "required_contract_fields",
    "forbidden_l0_tables"
  ],
  properties: {
    kind: { type: "string", enum: futureLayerSchemaStubKinds },
    target_layer: stringSchema,
    schema_only: booleanSchema,
    migration_allowed_in_l0: booleanSchema,
    citation_shape: { anyOf: [{ type: "string", enum: citationShapeKinds }, { type: "null" }] },
    required_contract_fields: stringArraySchema,
    forbidden_l0_tables: {
      type: "array",
      items: { type: "string", enum: l0ForbiddenFutureProductionTables }
    }
  }
} as const;

export const coachingSchemaJsonSchemas = {
  supportLabel: supportLabelJsonSchema,
  roleRankContext: roleRankContextJsonSchema,
  rawSourceSnapshot: rawSourceSnapshotJsonSchema,
  evidenceItem: evidenceItemJsonSchema,
  claimEvidenceRef: claimEvidenceRefJsonSchema,
  coachingClaim: coachingClaimJsonSchema,
  coachingFinding: coachingFindingJsonSchema,
  reportEnvelope: reportEnvelopeJsonSchema,
  qualityCheck: qualityCheckJsonSchema,
  timelineCoachCardSchemaVersionContract: timelineCoachCardSchemaVersionContractJsonSchema,
  citationShapeContract: citationShapeContractJsonSchema,
  futureLayerSchemaStub: futureLayerSchemaStubJsonSchema
} as const;
