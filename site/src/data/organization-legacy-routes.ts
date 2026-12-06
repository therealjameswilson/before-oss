// Navigation only. These reviewed redirects do not change any affiliation,
// organization record, or employer count in the SQLite-derived dataset.
export const legacyOrganizationRoutes = {
  // Both IDs represented the historical Knox School in Cooperstown and
  // cited the same Marsales/Scheibe teaching job. Batch 1418 retained the
  // canonical Box 485 claim and suppressed the duplicate Box 682 claim.
  "652b594e-5830-51d0-8e23-284fb71ff482": "0e3bf9dc-d2d2-50c2-aac6-f27d28edd7f4",
} satisfies Record<string, string>;
