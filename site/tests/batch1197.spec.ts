import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 287));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("all originals retain their own reviewed outcome including possible duplicates", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 287))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0)).toBe(true);
  expect(cohort().every(p => !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const mac = cohort().filter(p => ["John P Macaulay", "John P Macauley"].includes(p.display_name));
  expect(new Set(mac.map(p => p.person_id)).size).toBe(3);
  const aliases = mac.filter(p => p.possible_duplicate_group);
  expect(aliases).toHaveLength(2);
  expect(aliases[0].possible_duplicate_group).toBe(aliases[1].possible_duplicate_group);
  const warrant = mac.find(p => p.personnel_category === "warrant_officer")!;
  expect(warrant.commissioned_officer).toBe(false);
  expect(warrant.possible_duplicate_group).toBeNull();
  expect(named("Olga C MacDonald").other_pre_oss_affiliations).toHaveLength(0);
  expect(named("Charles J Lynn").claims).toHaveLength(0);
});

test("the consular clerkship links to an employer but not a transfer", async ({ page }) => {
  const macafee = named("Donald R Macafee");
  expect(macafee.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(macafee.last_civilian_pre_service).toHaveLength(0);
  expect(macafee.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Consulate General, Marseille",
    employer_name_status: "named", relationship_type: "employment", claim_confidence: "high",
  }));
  await page.goto(`./people/${macafee.person_id}/`);
  await expect(page.getByRole("link", { name: "United States Consulate General, Marseille", exact: true })).toBeVisible();
});

test("a chronology conflict is visible without a named employer assertion", async ({ page }) => {
  const lyon = named("Louise A. L. Lyon");
  expect(lyon.research_status).toBe("needs_temporal_review");
  expect(lyon.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    employer_name_status: "unnamed", relationship_type: "employment", publication_status: "publish_qualified",
  }));
  expect(lyon.other_pre_oss_affiliations.every(a => a.employer_name_status !== "named")).toBe(true);
  expect(lyon.claims).toContainEqual(expect.objectContaining({ publication_status: "conflicting", affiliation_id: null }));
  await page.goto(`./people/${lyon.person_id}/`);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByText(/date and National Housing Agency name conflict/)).toBeVisible();
});
