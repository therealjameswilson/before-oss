import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people().find(x => x.display_name === name)!;

test("Čok's 1942 committee presidency is separate from broadcasting and legal work", async ({ page }) => {
  const p = person("Ivan M Tchok");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Committee of the Yugoslavs from Italy", relationship_type: "professional_affiliation", end_date: null }),
    expect.objectContaining({ organization_name_as_found: "radijska postaja Triglav", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ start_date: "1920", end_date: "1928", occupation: "attorney" }),
    expect.objectContaining({ role_title: "Ethnographic section member", relationship_type: "government_assignment" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="memurandum_committee_from_Italy.pdf"]').first()).toBeVisible();
});

test("Jeanne Taylor's WPA role is qualified and art schooling is not employment", async ({ page }) => {
  const p = person("Jeanne H Taylor");
  expect(p.identity_status).toBe("probable");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", claim_confidence: "medium", end_date: null }),
    expect.objectContaining({ organization_name_as_found: "St. Paul School of Art", relationship_type: "student" }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="glorious-amateurs-of-oss-sisterhood"]').first()).toBeVisible();
});

test("John H Taylor's Army date does not date enrollment", async ({ page }) => {
  const p = person("John H Taylor");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1943-02-15" }),
    expect.objectContaining({ relationship_type: "student", start_date: null, end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("John H Taylor");
});

test("John G Taylor duplicates remain distinct and unassigned", async ({ page }) => {
  const filings = people().filter(x => x.display_name === "John G Taylor");
  const box = filings.filter(x => x.archival_file.box === "767");
  expect(box).toHaveLength(2);
  expect(new Set(box.map(x => x.person_id)).size).toBe(2);
  for (const p of box) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("h1")).toContainText("John G Taylor");
  }
});
