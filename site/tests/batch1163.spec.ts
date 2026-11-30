import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 253));
  return entries;
}
function profile(name: string) {
  const found = cohort().find((p) => p.display_name === name);
  if (!found) throw new Error(`Missing page 253 profile for ${name}`);
  return found;
}

test("all printed page 253 entries have saved outcomes", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 253))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "candidate_found", "in_progress"].includes(p.research_status))).toBe(true);
  for (const name of ["William B Klingensmith", "Harold W Knight", "Jule D Knapp"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Klinger has distinct Army and civilian employer sections", async ({ page }) => {
  const p = profile("Walter Klinger");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "high" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "Warner Bros." }),
  ]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/Fort MacArthur/).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Warner Bros.", exact: true }).first()).toBeVisible();
});

test("Klosson's aircraft firm is unnamed; art training is not Klots's employment", async ({ page }) => {
  const p = profile("Boris H Klosson");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Analyst at an aircraft company", employer_name_status: "unnamed" }),
    expect.objectContaining({ relationship_type: "student", canonical_organization: "Hamilton College" }),
  ]));
  expect(profile("Trafford Klots").other_pre_oss_affiliations.filter((a) => a.relationship_type === "student")).toHaveLength(2);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Employer not identified by the source.").first()).toBeVisible();
});

test("Kortryc's prewar work stays qualified and Knerly's course stays military", () => {
  expect(profile("Kortryc M Knapp").other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ role_title: "Inn worker", identity_confidence: "probable", claim_confidence: "medium" }),
  ]);
  expect(profile("Stephen J Knerly").other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ role_title: "Officer candidate", relationship_type: "military_assignment" }),
  ]);
  expect(profile("Stephen J Knerly").immediate_pre_oss_affiliations).toHaveLength(0);
});
