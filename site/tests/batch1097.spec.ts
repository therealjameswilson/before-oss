import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((profile) => profile.person_id === id);

test("All 46 page 187 filings remain separate and have a saved disposition", () => {
  const cohort = all().filter((profile) => profile.source_records.some((source) => source.pdf_page === 187));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((profile) => profile.source_records.filter((source) => source.pdf_page === 187))).toHaveLength(46);
  expect(cohort.some((profile) => ["not_started", "in_progress"].includes(profile.research_status))).toBe(false);
});

test("Hadary's civilian employment is not the Army pathway", async ({ page }) => {
  const id = "8dde95c9-5df4-5198-9865-55fa1c8e9691";
  expect(person(id)?.last_civilian_pre_service).toContainEqual(expect.objectContaining({ organization_name_as_found: "Department of Agriculture", relationship_type: "employment" }));
  expect(person(id)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "United States Army", relationship_type: "military_assignment" }));
  await page.goto("./people/" + id + "/");
  await expect(page.locator("main")).toContainText("National Affairs Council");
  await expect(page.getByRole("link", { name: /Congressional Record, Senate/ }).first()).toBeVisible();
});

test("Eleanor Hadley has a student predecessor and Hagen a dated earlier appointment", async ({ page }) => {
  const eleanor = "39fb2bb3-2a92-57c7-b27c-b2e4b96218d4";
  expect(person(eleanor)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "Radcliffe College", relationship_type: "student" }));
  expect(person(eleanor)?.last_civilian_pre_service).toEqual([]);
  const hagen = "82c8604c-a2fa-538f-8281-cb7918393a6c";
  expect(person(hagen)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(hagen)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "Michigan State College", relationship_type: "employment" }));
  await page.goto("./people/" + eleanor + "/");
  await expect(page.locator("main")).toContainText("Radcliffe College");
  await expect(page.getByRole("link", { name: /Memoir of a Trustbuster/ }).first()).toBeVisible();
});
