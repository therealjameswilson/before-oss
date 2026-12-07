import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const person = (name: string): PersonProfile =>
  (JSON.parse(readPeopleSnapshotText()) as PersonProfile[]).find(x => x.display_name === name)!;

test("Telberg's original leave record establishes Ohio State as immediate affiliation, not a termination", async ({ page }) => {
  const p = person("Ina Telberg");
  expect(p.identity_status).toBe("confirmed");
  expect(p.research_status).toBe("verified_employer_found");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "The Ohio State University", role_title: "Instructor in the Department of Sociology",
    relationship_type: "employment", claim_confidence: "confirmed", end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Graduate assistant in sociology", start_date: "1937-10-01" }),
    expect.objectContaining({ organization_name_as_found: "Western Reserve University", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="archived_minutes_1940-1943.pdf#page=718"]').first()).toBeVisible();
});

test("Teilhet's named advertising employer does not replace his separate Stanford role", async ({ page }) => {
  const p = person("Darwin L Teilhet");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "N. W. Ayer & Son, Inc.", relationship_type: "employment", end_date: null }),
    expect.objectContaining({ role_title: "Instructor; Procedures in Advertising", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "The Forum", relationship_type: "professional_affiliation" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="1936-06-01-BC.pdf"]').first()).toBeVisible();
});

test("Teeter's student status is separated from his Army accession", async ({ page }) => {
  const p = person("William S Teeter");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "student", start_date: null, end_date: null }),
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1943-03-17" }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("William S Teeter");
});

test("a discrepant protected-field match does not attach Army work to Techtmann", async ({ page }) => {
  const p = person("William J Techtmann");
  expect(p.identity_status).toBe("conflicting");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("William J Techtmann");
});
