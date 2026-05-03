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

export const legacySupportLabels = [
  "confirmed_from_vod",
  "supported_by_timeline",
  "inferred_from_stats"
] as const;

export type LegacySupportLabel = (typeof legacySupportLabels)[number];

export const legacySupportLabelMap = {
  confirmed_from_vod: "vod_confirmed",
  supported_by_timeline: "timeline_supported",
  inferred_from_stats: "stat_inferred"
} as const satisfies Record<LegacySupportLabel, SupportLabel>;

export function isSupportLabel(value: string): value is SupportLabel {
  return supportLabels.includes(value as SupportLabel);
}

export function isLegacySupportLabel(value: string): value is LegacySupportLabel {
  return legacySupportLabels.includes(value as LegacySupportLabel);
}

export function canonicalizeDraftSupportLabel(value: string): SupportLabel {
  if (isSupportLabel(value)) {
    return value;
  }

  if (isLegacySupportLabel(value)) {
    return legacySupportLabelMap[value];
  }

  throw new Error(`Invalid support label: ${value}`);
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
