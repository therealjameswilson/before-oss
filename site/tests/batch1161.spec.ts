import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 251));
  return entries;
}
function profile(name: string) {
  const found = cohort().find((p) => p.display_name === name);
  if (!found) throw new Error(`Missing page 251 profile for ${name}`);
  return found;
}

test("page 251 discovery outcomes have been reviewed without merging the Kirouac filings", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 251))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 2 &&
    !["candidate_found","in_progress","not_started"].includes(p.research_status))).toBe(true);
  for (const name of ["Victor A Kirouac","Victor E Kirouac","Gladys Kirton","Karl E Kirk"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
  expect(profile("Karl F Kirk").other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "student", claim_confidence: "medium" }),
  ]);
});

test("George Kiss's university appointment and study are separate", async ({ page }) => {
  const p = profile("George Kiss");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Michigan", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "University of Budapest", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Association of Hungarian Textile Industries", claim_confidence: "medium" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/held an early geography appointment/).first()).toBeVisible();
});

test("Kishinami's military posting, civilian category and founder lead are not named employment", async ({ page }) => {
  const p = profile("Wilbert H Kishinami");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "442nd Regimental Combat Team", relationship_type: "military_assignment" }),
    expect.objectContaining({ canonical_organization: "Waialua Federal Credit Union", relationship_type: "professional_affiliation", claim_confidence: "medium" }),
  ]));
  expect(p.other_pre_oss_affiliations.some((a) => a.relationship_type === "employment")).toBe(false);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/general office clerk/i).first()).toBeVisible();
});
