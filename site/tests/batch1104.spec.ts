import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function person(id: string) {
  const found = people().find((p) => p.person_id === id);
  if (!found) throw new Error(`Missing profile ${id}`);
  return found;
}

test("Page 194 has 46 explicitly reviewed filings, with the duplicate Simons still separate", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 194));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 194))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && !["in_progress", "not_started"].includes(p.research_status))).toBe(true);
  const simons = [person("4d40aeef-3e60-5b82-a878-34660f727675"), person("dba8b70e-ef25-5f39-bf15-102d6d4d7440")];
  expect(simons[0].claims.some((c) => c.claim_type === "occupation")).toBe(true);
  expect(simons[1].claims.some((c) => c.claim_type === "occupation")).toBe(false);
});

test("Harry Harper's earlier civilian employer is distinct from his immediate Army assignment", async ({ page }) => {
  const p = person("5cf081c4-2051-5666-a8ab-31a8eb2bd101");
  expect(p.personnel_category).toBe("commissioned_marine_corps_officer");
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Reader's Digest", relationship_type: "employment", start_date: "1934",
  })]);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment", start_date: "1942-11",
  })]);
  expect(p.other_pre_oss_affiliations.some((a) => a.relationship_type === "student" && a.canonical_organization === "Yale University")).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Reader's Digest");
  await expect(page.locator("main")).toContainText("Fort Ord");
});

test("A qualified Brazilian assignment and earlier Shanghai employment remain separate", () => {
  const p = person("3e1c3c20-dc67-55b4-9fa0-7251a3220497");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "professional_affiliation", claim_confidence: "medium", temporal_basis: "probable_immediate",
  })]);
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Henningsen Produce Company", relationship_type: "employment", end_date: "1941-11",
  })]);
});

test("Harr's elected role is not paid work, and unsupported leads remain private", async ({ page }) => {
  const harr = person("6ae947a8-609c-5e48-867e-c8ea637664c4");
  expect(harr.other_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["professional_affiliation", "professional_affiliation"]);
  expect(JSON.stringify(harr)).not.toMatch(/postal|censor/i);
  const harmer = person("34d4ae91-f279-5af8-96ed-3983bf58ebba");
  expect(harmer.immediate_pre_oss_affiliations).toEqual([]);
  expect(JSON.stringify(harmer)).not.toContain("Hedley");
  const harrington = person("2379439a-3135-5dbe-8a09-fb828d714028");
  expect(harrington.other_pre_oss_affiliations).toEqual([]);
  expect(JSON.stringify(harrington)).not.toContain("198th Coast Artillery");
  await page.goto(`./people/${harr.person_id}/`);
  await expect(page.locator("main")).toContainText("Elected branch secretary");
});
