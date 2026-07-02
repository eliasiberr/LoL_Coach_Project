// Riot platform routes supported by the review lookup flow. Kept in a
// standalone module so client components can render the platform picker
// without importing the server-only coach API client.

export const reviewPlatformRoutes = [
  "na1",
  "br1",
  "la1",
  "la2",
  "oc1",
  "sg2",
  "th2",
  "tw2",
  "vn2",
  "eun1",
  "euw1",
  "ru",
  "tr1",
  "jp1",
  "kr"
] as const;

export type ReviewPlatformRoute = (typeof reviewPlatformRoutes)[number];

export function isReviewPlatformRoute(value: string): value is ReviewPlatformRoute {
  return reviewPlatformRoutes.includes(value as ReviewPlatformRoute);
}
