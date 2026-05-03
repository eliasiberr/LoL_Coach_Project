import { describe, expect, it } from "vitest";
import {
  type ClaimEvidenceRef,
  type CoachingClaim,
  type CoachingFinding,
  type EvidenceItem,
  type RawSourceSnapshot,
  coachingSchemaJsonSchemas,
  evidenceScopeHasPlayerPov,
  supportLabels,
  validateEvidenceSpineFinding
} from "../src";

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
  source_deleted_at: null
};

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
    overall_support_label: "timeline_supported",
    confidence: 0.82,
    quality_status: "pass",
    publication_status: "published",
    ...overrides
  };
}

describe("T-L0-CT-024/T-L0-CT-025/T-L0-CT-028 evidence spine schemas", () => {
  it("exports JSON Schema descriptors for Python-side validators", () => {
    expect(coachingSchemaJsonSchemas.evidenceItem.required).toContain("source_session_id");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("support_label");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("evidence_refs");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("claim_order");
    expect(coachingSchemaJsonSchemas.coachingClaim.required).toContain("source_deleted_at");
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toContain("claims");
    expect(coachingSchemaJsonSchemas.coachingFinding.required).toContain("primary_claim_id");
    expect(coachingSchemaJsonSchemas.reportEnvelope.required).toContain("data_receipt");
    expect(coachingSchemaJsonSchemas.qualityCheck.required).toContain("check_id");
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
      "source_deleted_at"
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
    expect(supportLabels).not.toContain("confirmed_from_vod");
    expect(coachingSchemaJsonSchemas.coachingClaim.properties.support_label.enum).toEqual(
      supportLabels
    );
  });
});
