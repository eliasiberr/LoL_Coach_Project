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
