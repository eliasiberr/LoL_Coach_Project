import { describe, expect, it } from "vitest";
import {
  assertSupportLabel,
  evidenceScopeSupportsLabel,
  supportLabelPolicies,
  supportLabelJsonSchema,
  supportLabels
} from "../src";

const forbiddenSupportLabels = [
  ["confirmed", "from", "vod"],
  ["supported", "by", "timeline"],
  ["inferred", "from", "stats"]
].map((parts) => parts.join("_"));

describe("T-L0-CT-902 support label scaffold", () => {
  it("accepts only canonical support labels", () => {
    for (const label of supportLabels) {
      expect(assertSupportLabel(label)).toBe(label);
    }
  });

  it("rejects legacy support label names", () => {
    for (const label of forbiddenSupportLabels) {
      expect(() => assertSupportLabel(label)).toThrow(/Invalid support label/);
    }
  });

  it("exports a JSON Schema enum for downstream validators", () => {
    expect(supportLabelJsonSchema.enum).toEqual(supportLabels);
    for (const label of forbiddenSupportLabels) {
      expect(supportLabelJsonSchema.enum).not.toContain(label);
    }
  });

  it("documents canonical support-label evidence policy", () => {
    expect(Object.keys(supportLabelPolicies)).toEqual([...supportLabels]);
    expect(evidenceScopeSupportsLabel("vod_confirmed", "replay_world_vod")).toBe(true);
    expect(evidenceScopeSupportsLabel("vod_confirmed", "timeline")).toBe(false);
    expect(supportLabelPolicies.limited_data.critical_finding_allowed).toBe(false);
    expect(supportLabelPolicies.stat_inferred.requires_missing_evidence_note).toBe(true);
  });
});
