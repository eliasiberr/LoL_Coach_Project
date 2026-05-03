export enum LayerZeroScope {
  PostGameOnly = "post-game only",
  ReviewedMoment = "reviewed moment",
  OneHabit = "one habit"
}

export const forbiddenEarlySurfaces = [
  "live_coaching",
  "native_capture",
  "full_game_vod",
  "broad_dashboard",
  "generic_chat",
  "role_expansion"
] as const;

export type ForbiddenEarlySurface = (typeof forbiddenEarlySurfaces)[number];
