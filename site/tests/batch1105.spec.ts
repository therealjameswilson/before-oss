import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function person(id: string) {
  const value = people().find((p) => p.person_id === id);
  if (!value) throw new Error(`Missing profile ${id}`);
  return value;
}

test("All 46 page 195 filings have an individually saved first disposition", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 195));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 195))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && !["in_progress", "not_started"].includes(p.research_status))).toBe(true);
});

test("Whitney Harris's civilian partnership and immediate Navy service stay separate", async ({ page }) => {
  const p = person("0d1bda83-f9d1-5fa0-ac2b-93a16f6f9be4");
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Goodspeed, McGuire, Harris, and Pfaff", relationship_type: "employment", end_date: "1942",
  })]);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Navy", relationship_type: "military_assignment", temporal_basis: "explicit_immediate",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Goodspeed, McGuire, Harris, and Pfaff");
  await expect(page.locator("main")).toContainText("Naval line officer");
});

test("Only supported dates establish which occupation preceded OSS", async ({ page }) => {
  const homer = person("b0a4f0fd-f50c-5d91-9b93-80978eb80348");
  expect(homer.other_pre_oss_affiliations.map((a) => a.temporal_basis)).toEqual(["documented_prewar"]);
  const student = person("97770df9-b0fa-5fae-bccb-af458c285414");
  expect(student.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "student", temporal_basis: "temporal_relation_uncertain", organization_id: null,
  })]);
  expect(student.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${student.person_id}/`);
  await expect(page.getByRole("heading", { name: "Other documented affiliations and occupations" })).toBeVisible();
});

test("The late Army and namesake records do not become facts on the public page", () => {
  const cases = [
    "19e39820-783d-5131-ba73-07b4f14146d2", "05eb008a-5478-5d07-a3eb-ce158db68d62",
    "875c1b7f-1f0b-5896-8649-563c44118a13", "e79545d0-e311-5fbf-a264-6698528a4ffa",
    "0246fda4-41b2-5f07-bc50-f2e3ff6a71b8", "de82156c-9397-51f5-8cfe-57678285b044",
  ];
  expect(new Set(cases.map((id) => person(id).person_id)).size).toBe(cases.length);
  for (const id of cases) {
    expect(person(id).other_pre_oss_affiliations).toEqual([]);
    expect(person(id).claims).toEqual([]);
  }
});
