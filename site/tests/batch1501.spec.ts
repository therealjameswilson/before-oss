import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const person = (name: string): PersonProfile =>
  (JSON.parse(readPeopleSnapshotText()) as PersonProfile[]).find(x => x.display_name === name)!;

test("Tarasov's Commerce coauthorship is cited without inferred job dates", async ({ page }) => {
  const p = person("Helen Tarasov");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Industrial Economics Division; monograph coauthor", start_date: null, end_date: null,
    claim_confidence: "medium",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="CPRT-76SPRT299968.pdf"]').first()).toBeVisible();
});

test("the corrected Tarallo date belongs to Army entry, not student tenure", async ({ page }) => {
  const p = person("Carmine Tarallo");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1944-09-07" }),
    expect.objectContaining({ relationship_type: "student", start_date: null, end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Carmine Tarallo");
});

test("Tanz's education and earlier legal work do not establish self-employment", async ({ page }) => {
  const p = person("Alfred L Tanz");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "New York Law School", relationship_type: "student" }),
    expect.objectContaining({ organization_name_as_found: "International Labor Defense", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ relationship_type: "unknown", occupation: "attorney" }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("New York Law School");
});

test("Tape's candidate Board affiliation is not published as evidence", async ({ page }) => {
  const p = person("Ruby K Tape");
  expect(p.identity_status).toBe("conflicting");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Ruby K Tape");
  await expect(page.locator("main")).not.toContainText("Board work reported by veterans' account");
});
