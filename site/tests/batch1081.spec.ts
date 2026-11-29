import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Page 171 preserves all 46 printed rows, each with a saved review", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 171));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 171))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Glass's Army depot is the immediate predecessor, not a civilian employer", async ({ page }) => {
  const id = "532695e0-b6c3-5e60-9223-e8927b8af0d6";
  expect(person(id)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", organization_name_as_found: "Replacement Depot in Italy",
  }));
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Replacement Depot in Italy");
});

test("Gleason's Amherst appointment is a civilian employer, not an OSS transfer", async ({ page }) => {
  const id = "08827b11-60dd-5b93-b92c-c3b77b4be8be";
  expect(person(id)?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Amherst College",
  }));
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Amherst College");
});

test("Student, independent work, and faculty affiliation are not conflated", () => {
  for (const [id, relation, organization] of [
    ["3248a71f-c8b0-5240-a27c-64f9f2930f03", "student", "Princeton University"],
    ["9b21ebbb-4898-5213-97d9-dd7acebf2335", "professional_affiliation", "Institute for Advanced Study"],
  ]) {
    expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: relation, organization_name_as_found: organization,
    }));
    expect(person(id)?.last_civilian_pre_service).toEqual([]);
  }
  expect(person("9e5bb65e-9dc4-53cc-8ad7-eaf746dabaa5")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "self_employment", role_title: "independent Western fiction writer",
  }));
});

test("The Glavin filings and the out-of-period Gleize entry do not acquire occupations", () => {
  for (const id of ["f22e088d-419b-5875-9483-cb23aaf19b70", "c35f3a9a-b7b8-5c92-962f-e8a6a211edd7",
                    "fcaf04a4-9dbf-5f27-9d6a-681bf9c7325d", "40f20756-27d1-56c1-8e0f-5709460586ca"]) {
    expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});
