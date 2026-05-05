import { describe, expect, it } from "vitest";

import {
  AuthPlaceholder,
  EvidenceList,
  LayerZeroPanel,
  MatchDetailDrawer,
  PrivacyControlList,
  RiotDisclaimer,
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
      "settings_privacy",
      "riot_disclaimer"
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

  it("renders selected-window VOD evidence metadata as private by default", () => {
    const serialized = serializeElement(
      EvidenceList({
        items: [
          {
            label: "vod_confirmed",
            description: "Visible selected-window clip evidence.",
            clipTimestamp: "18:20-19:05",
            alignmentCopy: "Video 00:00:04-00:00:49 maps to game time 18:20-19:05.",
            limitationCopy: "Camera awareness requires uploaded player-POV evidence.",
            visibility: "private",
            privacyControls: [
              {
                label: "Private by default",
                status: "active",
                description: "Clip evidence stays scoped to this reviewed moment."
              }
            ]
          }
        ]
      })
    );

    expect(serialized).toContain("evidence-clip-timestamp");
    expect(serialized).toContain("evidence-alignment-copy");
    expect(serialized).toContain("evidence-limitation-copy");
    expect(serialized).toContain("evidence-private-controls");
    expect(serialized).toContain("18:20-19:05");
    expect(serialized).toContain("private");
    expect(serialized).not.toMatch(forbiddenFutureSurfaces);
    expect(serialized).not.toMatch(forbiddenSecretNames);
  });

  it("renders privacy controls and Riot boilerplate without future-layer affordances", () => {
    const privacyControls = serializeElement(
      PrivacyControlList({
        items: [
          {
            label: "Delete reviewed sources",
            status: "available",
            description: "Disable retrieval before cleanup finishes."
          },
          {
            label: "Request report export",
            status: "queued",
            description: "Prepare generated report data for account review."
          }
        ]
      })
    );
    const riotDisclaimer = serializeElement(RiotDisclaimer({}));

    expect(privacyControls).toContain("settings-privacy");
    expect(privacyControls).toContain("Delete reviewed sources");
    expect(privacyControls).toContain("Request report export");
    expect(privacyControls).not.toMatch(forbiddenFutureSurfaces);
    expect(privacyControls).not.toMatch(forbiddenSecretNames);
    expect(riotDisclaimer).toContain("riot-disclaimer");
    expect(riotDisclaimer).toContain("Riot legal disclaimer");
    expect(riotDisclaimer).toContain("not endorsed by Riot Games");
    expect(riotDisclaimer).toContain("does not reflect Riot Games");
    expect(riotDisclaimer).not.toMatch(forbiddenSecretNames);
  });
});

describe("T-L1-UX-018 supporting match detail drawer", () => {
  it("renders selected-window match facts without broad future surfaces", () => {
    const serialized = serializeElement(
      MatchDetailDrawer({
        title: "Match details for selected window",
        summary: "Only the facts that explain the selected review window are shown.",
        facts: [
          { label: "Resolved Riot ID", value: "ArcBolt#NA1" },
          { label: "PUUID status", value: "Resolved server-side for this import" },
          { label: "Review window", value: "death_before_objective at 10:20" }
        ]
      })
    );

    expect(serialized).toContain("match-detail-drawer");
    expect(serialized).toContain("Supporting match detail drawer");
    expect(serialized).toContain("Resolved server-side for this import");
    expect(serialized).toContain("death_before_objective");
    expect(serialized).not.toMatch(forbiddenFutureSurfaces);
    expect(serialized).not.toMatch(forbiddenSecretNames);
  });
});
