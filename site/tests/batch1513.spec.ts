import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(s => s.box === "777"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Arthur Thurston's Navy predecessor is distinct from the FBI civilian employer", async ({ page }) => {
  const p = person("Arthur M Thurston");
  expect(p.research_status).toBe("verified_employer_found");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Navy", relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate", start_date: "1944-01",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Federal Bureau of Investigation", relationship_type: "employment",
    start_date: "1942-11", end_date: "1944-01",
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Indiana University", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Work in the Indianapolis bond business", organization_id: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="FBI-Grapeview-Thurston-OCT2017.pdf"]').first()).toBeVisible();
});

test("Margaret Tibbetts's qualified graduate study is not employment", async ({ page }) => {
  const p = person("Margaret J Tibbetts");
  expect(p.identity_status).toBe("probable");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Bryn Mawr College", relationship_type: "student", end_date: "1944",
    claim_confidence: "medium", publication_status: "publish_qualified",
  })]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Wheaton College", relationship_type: "student", state_or_region: "Massachusetts", end_date: "1941",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="2004tib01.pdf"]').first()).toBeVisible();
});

test("the open Howard Tige archival note does not move the source filing", async ({ page }) => {
  const p = person("Howard Tige");
  expect(p.archival_file).toMatchObject({ box: "777", location: "230/86/42/01" });
  expect(p.source_records).toContainEqual(expect.objectContaining({
    box: "777", pdf_page: 468, notes_as_indexed: "? Move",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("? Move");
});

test("the unlinked Fredrick Thrower and Robert Tibbetts leads do not become assignments", () => {
  for (const name of ["Fredrick M Thrower", "Robert W Tibbetts"]) {
    const p = person(name);
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.claims.some(c => ["rejected", "withheld_low_confidence"].includes(c.publication_status))).toBe(false);
  }
});
