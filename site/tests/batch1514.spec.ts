import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(s => s.box === "778"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Timoshenko's Stanford appointment does not imply a transfer or the end of civilian employment", async ({ page }) => {
  const p = person("Vladimir Tinmoshenko");
  expect(p.name_variants).toContain("Vladimir P. Timoshenko");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "Stanford University", relationship_type: "employment", start_date: "1936",
    }),
    expect.objectContaining({
      canonical_organization: "Bureau of Agricultural Economics", relationship_type: "employment",
      start_date: "1934", end_date: "1936",
    }),
    expect.objectContaining({ canonical_organization: "Cornell University", relationship_type: "student", end_date: "1927" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="wheat-1945-001.pdf"]').first()).toBeVisible();
});

test("two Tierney index rows keep one Army accession and no inferred activation", async ({ page }) => {
  const p = person("Philip D Tierney");
  expect(p.source_records.filter(r => r.box === "778" && r.pdf_page === 468)).toHaveLength(2);
  expect(p.other_pre_oss_affiliations.filter(a => a.relationship_type === "military_assignment")).toEqual([
    expect.objectContaining({ start_date: "1942-09-08", role_title: "Army reserve accession; activation unknown" }),
  ]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("activation unknown");
});

test("the Cornelius Tiers name disagreement no longer yields a published aviation occupation", async ({ page }) => {
  const p = person("Cornelius Tiers");
  expect(p.identity_status).toBe("conflicting");
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Other documented affiliations and occupations" })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Evidence conflicts" }).getByText(/TIERS CORNELI S/).first()).toBeVisible();
});

test("Tihany's dated education is not a Harvard job, and Tikander's 1940 role has no end date", () => {
  const tihany = person("Leslie C Tihany");
  expect(tihany.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Northwestern University", relationship_type: "student", end_date: "1936" }),
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "professional_affiliation" }),
  ]));
  expect(tihany.last_civilian_pre_service).toHaveLength(0);
  const tikander = person("Wilho Tikander");
  expect(tikander.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "U.S. Department of Justice", relationship_type: "government_assignment", end_date: null }),
    expect.objectContaining({ canonical_organization: "DePaul University", relationship_type: "professional_affiliation" }),
  ]));
  expect(tikander.immediate_pre_oss_affiliations).toHaveLength(0);
});
