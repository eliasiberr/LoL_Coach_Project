import { describe, expect, it } from "vitest";
import {
  assertSupportLabel,
  canonicalizeDraftSupportLabel,
  evidenceScopeSupportsLabel,
  legacySupportLabelMap,
  legacySupportLabels,
  supportLabelPolicies,
  supportLabelJsonSchema,
  supportLabels
} from "../src";

describe("T-L0-CT-902 support label scaffold", () => {
  it("accepts only canonical support labels", () => {
    for (const label of supportLabels) {
      expect(assertSupportLabel(label)).toBe(label);
    }
  });

  it("rejects legacy support label names", () => {
    for (const label of legacySupportLabels) {
      expect(() => assertSupportLabel(label)).toThrow(/Invalid support label/);
    }
  });

  it("canonicalizes legacy draft labels before persistence", () => {
    expect(canonicalizeDraftSupportLabel("confirmed_from_vod")).toBe("vod_confirmed");
    expect(canonicalizeDraftSupportLabel("supported_by_timeline")).toBe("timeline_supported");
    expect(canonicalizeDraftSupportLabel("inferred_from_stats")).toBe("stat_inferred");
    expect(canonicalizeDraftSupportLabel("limited_data")).toBe("limited_data");
    expect(Object.keys(legacySupportLabelMap)).toEqual([...legacySupportLabels]);
  });

  it("exports a JSON Schema enum for downstream validators", () => {
    expect(supportLabelJsonSchema.enum).toEqual(supportLabels);
    expect(supportLabelJsonSchema.enum).not.toContain("confirmed_from_vod");
    expect(supportLabelJsonSchema.enum).not.toContain("supported_by_timeline");
    expect(supportLabelJsonSchema.enum).not.toContain("inferred_from_stats");
  });

  it("documents canonical support-label evidence policy", () => {
    expect(Object.keys(supportLabelPolicies)).toEqual([...supportLabels]);
    expect(evidenceScopeSupportsLabel("vod_confirmed", "replay_world_vod")).toBe(true);
    expect(evidenceScopeSupportsLabel("vod_confirmed", "timeline")).toBe(false);
    expect(supportLabelPolicies.limited_data.critical_finding_allowed).toBe(false);
    expect(supportLabelPolicies.stat_inferred.requires_missing_evidence_note).toBe(true);
  });
});
