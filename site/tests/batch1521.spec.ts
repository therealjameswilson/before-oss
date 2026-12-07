import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filing(name: string) {
  const hits = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "785"));
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("Trezise’s Navy transfer is separate from his civilian analyst appointment", async ({ page }) => {
  const p = filing("Philip Trezise");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "Navy", relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate", end_date: null,
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Office of Defense Transportation", relationship_type: "employment",
    start_date: "1942",
  })]);
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Analyst");
  await expect(page.locator('a[href*="trumanlibrary.gov/library/oral-histories/trezise"]').first()).toBeVisible();
});

test("Tressler’s Maryland leave follows Buffalo teaching and does not imply USGS employment", async ({ page }) => {
  const p = filing("Willis L Tressler");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "University of Maryland", temporal_basis: "explicit_immediate", end_date: null,
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({ canonical_organization: "University of Maryland" })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    canonical_organization: "University of Buffalo", start_date: "1930", end_date: "1940",
  })]));
  expect(p.other_pre_oss_affiliations.filter(a => a.relationship_type === "employment")).toHaveLength(1);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Assistant professor of zoology");
});

test("variant and contextual evidence do not resolve the disputed printed filings", () => {
  const t = filing("Athenesios P Traintos");
  expect(t.identity_status).toBe("probable");
  expect(t.name_variants).not.toContain("Athenesios P Triantos");
  expect(t.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(filing("Samuel L Trifiletti").identity_status).toBe("conflicting");
  expect(filing("Vincent J Trifletti").identity_status).toBe("confirmed");
  expect(filing("Glenn T Trewartha").identity_status).toBe("probable");
  expect(filing("Arthur G Trevor Wilson").immediate_pre_oss_affiliations).toHaveLength(0);
});
