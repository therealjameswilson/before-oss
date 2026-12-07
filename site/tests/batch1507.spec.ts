import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people.find(row => row.display_name === name)!;

test("Thayer’s London and Kabul postings are dated evidence, not an immediate OSS transfer", async ({ page }) => {
  const p = person("Charles W Thayer");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      city: "Kabul", relationship_type: "government_assignment", end_date: "1942-07-02",
    }),
    expect.objectContaining({
      city: "London", relationship_type: "government_assignment", start_date: null, end_date: null,
      temporal_basis: "temporal_relation_uncertain",
    }),
    expect.objectContaining({ relationship_type: "student", end_date: "1933" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="frus1943v01/d720"]').first()).toBeVisible();
});

test("shared Army field and matching name do not merge two William A Thayer filings", async ({ page }) => {
  const candidates = people.filter(row => row.display_name === "William A Thayer");
  expect(candidates).toHaveLength(2);
  expect(new Set(candidates.map(p => p.identity_status))).toEqual(new Set(["ambiguous", "conflicting"]));
  expect(candidates.every(p => p.other_pre_oss_affiliations.length === 0)).toBe(true);
  await page.goto(`./people/${candidates[0].person_id}/`);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("William A Thayer");
});

test("Theodorou has an immediate military affiliation, but no named civilian employer", async ({ page }) => {
  const p = person("Sotiris Theodorou");
  expect(p.research_status).toBe("occupation_only_found");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1942-10", end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    occupation: "lawyer and contractor", organization_name_as_found: null, end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/331573/full#page=59"]').first()).toBeVisible();
});

test("Costas and Terry Theodorou have separate corrected Army accession dates", () => {
  for (const [name, date] of [["Costas A Theodorou", "1942-11-06"], ["Terry Theodorou", "1942-10-08"]]) {
    const p = person(name);
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: "military_assignment", start_date: date,
    }));
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: "unknown", start_date: null, end_date: null,
    }));
  }
});
