import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "782"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Torrielli's Fordham job, Harvard studies, reserve service and G-2 predecessor are distinct", async ({ page }) => {
  const p = person("Andrew J Torrielli");
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Fordham University", role_title: "Professor of Romance Languages", claim_confidence: "confirmed",
  })]);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "War Department General Staff, G-2", relationship_type: "military_assignment",
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Field Artillery Reserve; entered active Army service in 1942" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("Fordham University");
  await expect(page.locator('a[href*="dispatcher/331573/full"]').first()).toBeVisible();
});

test("Toulmin's verified bank role survives without a speculative wartime departure", () => {
  const p = person("John E Toulmin");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "First National Bank of Boston", role_title: "Vice president",
    start_date: null, end_date: null, relationship_type: "employment",
  }));
});

test("Tottori's volunteer affiliation and military language schooling are not civilian employment", async ({ page }) => {
  const p = person("Calvin A Tottori");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Varsity Victory Volunteers", relationship_type: "volunteer", claim_confidence: "medium" }),
    expect.objectContaining({ canonical_organization: "Military Intelligence Service Language School", relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Camp Savage");
});

test("Tovar's degree date is distinct from activation, and the Box 783 move note stays on its own row", () => {
  const p = person("Bernardo H Tovar");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1943-06", end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "student", end_date: "1944",
  }));
  const elsie = people.filter(q => q.display_name === "Elsie S Townlsey");
  expect(elsie).toHaveLength(1);
  expect(elsie[0].source_records).toContainEqual(expect.objectContaining({ box: "783", notes_as_indexed: "? Move t" }));
});
