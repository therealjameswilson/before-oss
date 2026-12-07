import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people().find(x => x.display_name === name)!;

test("Tenenbaum's three educational institutions are not employers", async ({ page }) => {
  const p = person("Edward A Tenenbaum");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Stuyvesant High School", relationship_type: "student" }),
    expect.objectContaining({ organization_name_as_found: "Ecolint", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Yale University", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Yale Political Union", relationship_type: "professional_affiliation" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="9781009492829.003"]').first()).toBeVisible();
});

test("the corroborated Teper's 1938 role does not get copied to the second filing", async ({ page }) => {
  const rows = people().filter(x => x.display_name === "Lazare Teper");
  expect(rows).toHaveLength(2);
  const p = rows.find(x => x.identity_status === "high_confidence")!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "founding director of the Research Department", relationship_type: "employment", end_date: null }),
    expect.objectContaining({ role_title: "Student assistant in political economy", relationship_type: "professional_affiliation" }),
  ]));
  expect(rows.find(x => x.identity_status === "ambiguous")!.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="SERIALSET-10376"]').first()).toBeVisible();
});

test("Tenny's candidate employer is qualified without an asserted staffing period", async ({ page }) => {
  const p = person("Helen B Tenny");
  expect(p.identity_status).toBe("probable");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Short Wave Research, Inc.", claim_confidence: "medium", start_date: null, end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Short Wave Research");
});

test("Terek's corrected accession is not a manufacturing job date", async ({ page }) => {
  const p = person("Gabriel R Terek");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1943-04-10" }),
    expect.objectContaining({ relationship_type: "unknown", role_title: "Manufacture of miscellaneous products", end_date: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Gabriel R Terek");
});
