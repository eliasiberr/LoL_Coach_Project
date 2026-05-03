import { describe, expect, it } from "vitest";

import {
  AuthPlaceholder,
  EvidenceList,
  LayerZeroPanel,
  layerZeroUiPrimitiveNames
} from "../src/index";

function serializeElement(value: unknown) {
  return JSON.stringify(value, (_key, nested) => {
    if (typeof nested === "symbol") {
      return nested.toString();
    }

    if (typeof nested === "function") {
      return "[function]";
    }

    return nested;
  });
}

const forbiddenFutureSurfaces = /live coaching|native capture|full-game vod|dashboard/i;
const forbiddenSecretNames = /RIOT_API_KEY|SUPABASE_SERVICE_ROLE_KEY|OPENAI_API_KEY/;

describe("T-L0-UT-150 basic auth placeholder", () => {
  it("renders a local placeholder state without server-side secret names", () => {
    const serialized = serializeElement(AuthPlaceholder({ status: "signed_out" }));

    expect(serialized).toContain("auth-placeholder");
    expect(serialized).toContain("signed_out");
    expect(serialized).toContain("Private beta account");
    expect(serialized).not.toMatch(forbiddenSecretNames);
  });
});

describe("T-L0-SEC-044 layer 0 UI primitives", () => {
  it("keeps the primitive inventory scoped to the reviewed-moment loop", () => {
    expect(layerZeroUiPrimitiveNames).toEqual([
      "auth_placeholder",
      "review_action",
      "coach_card",
      "current_habit",
      "evidence_drawer",
      "settings_privacy"
    ]);
  });

  it("mounts each primitive as an explicit local surface contract", () => {
    for (const primitive of layerZeroUiPrimitiveNames) {
      const serialized = serializeElement(
        LayerZeroPanel({
          primitive,
          title: primitive,
          children: "Layer 0 local primitive"
        })
      );

      expect(serialized).toContain(primitive);
      expect(serialized).not.toMatch(forbiddenFutureSurfaces);
      expect(serialized).not.toMatch(forbiddenSecretNames);
    }
  });

  it("renders evidence drawer items without future-layer affordances", () => {
    const serialized = serializeElement(
      EvidenceList({
        items: [
          {
            label: "timeline_supported",
            description: "Recall, death, objective, and lane event timing."
          }
        ]
      })
    );

    expect(serialized).toContain("evidence-drawer");
    expect(serialized).toContain("timeline_supported");
    expect(serialized).not.toMatch(forbiddenFutureSurfaces);
    expect(serialized).not.toMatch(forbiddenSecretNames);
  });
});
