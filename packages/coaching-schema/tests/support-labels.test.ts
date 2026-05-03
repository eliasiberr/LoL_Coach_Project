import { describe, expect, it } from "vitest";
import {
  assertSupportLabel,
  legacySupportLabels,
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

  it("exports a JSON Schema enum for downstream validators", () => {
    expect(supportLabelJsonSchema.enum).toEqual(supportLabels);
  });
});
