import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 151));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("all 46 originals have first reviews and unlinked leads are not claims", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 151))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0)).toBe(true);
  for (const n of ["Reuben Ford", "Jerry Formanek", "William J Formeca", "Robert H Forsyth", "Theodore S Fornowski"]) {
    expect(named(n).claims).toHaveLength(0);
    expect(named(n).archival_file.review_priority).not.toBe("unassessed");
  }
  expect(named("George Forney").personnel_category).toBe("commissioned_naval_officer");
});

test("Forman's Paris trade and military roles do not imply an OSS handoff", async ({ page }) => {
  const forman = named("Jean Forman");
  expect(forman.commissioned_officer).toBe(true);
  expect(forman.last_civilian_pre_service).toHaveLength(0);
  expect(forman.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(forman.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Leather-goods worker", relationship_type: "employment", employer_name_status: "unnamed",
  }));
  for (const org of ["French Navy", "Free French Forces"]) {
    expect(forman.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: org, relationship_type: "military_assignment",
    }));
  }
  await page.goto(`./people/${forman.person_id}/`);
  await expect(page.getByRole("heading", { name: "Jean Forman", exact: true, level: 1 })).toBeVisible();
});

test("Formichelli's branch and earlier military schooling stay distinct", async ({ page }) => {
  const person = named("Michael Formichelli");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  }));
  expect(person.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Corps of Engineers", end_date: "1942-11",
  }));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("heading", { name: "Michael Formichelli", exact: true, level: 1 })).toBeVisible();
});
