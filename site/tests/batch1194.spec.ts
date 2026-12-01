import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 284));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("all 46 originals have a reviewed outcome and the two Albert Lowes remain separate", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 284))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count >= 1)).toBe(true);
  expect(cohort().every(p => !["in_progress", "candidate_found", "not_started"].includes(p.research_status))).toBe(true);
  const pair = ["Albert L Lowe", "Albert L Lowe Jr."].map(named);
  expect(new Set(pair.map(p => p.person_id)).size).toBe(2);
  expect(pair.every(p => p.claims.length === 0 && p.research_status === "needs_identity_review")).toBe(true);
});

test("Lowe’s last identifiable civilian employer is distinct from OSS and education", async ({ page }) => {
  const p = named("Pardee Lowe");
  expect(p.research_attempt_count).toBe(2);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Wah Chang Trading Corporation", relationship_type: "employment", claim_confidence: "high",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Stanford University", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Wah Chang Trading Corporation", exact: true }).first()).toBeVisible();
});

test("Lowenstein's work and school remain separate, and a namesake does not gain a job", () => {
  const p = named("Dyno Lowenstein");
  expect(p.research_attempt_count).toBe(2);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Emergency Rescue Committee", relationship_type: "professional_affiliation",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(named("Leo Loxterkamp").claims).toHaveLength(0);
});
