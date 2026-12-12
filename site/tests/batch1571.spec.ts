import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "834"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Whitney keeps Millbrook teaching separate from the Coordinator of Information", async ({ page }) => {
  expect(box).toHaveLength(22);
  const p = filing("Thomas P Whitney");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Office of the Coordinator of Information",
    organization_name_as_found: "Coordinator of Information",
    relationship_type: "government_assignment",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Bennett Junior College", relationship_type: "employment",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Thomas P Whitney" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Bennett Junior College", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Among the Deep Sea Fishers/ }).first()).toBeVisible();
});

test("Only the unranked Stephen Whitney has the faculty and Army assignments", async ({ page }) => {
  const twins = box.filter(p => p.display_name === "Stephen Whitney");
  expect(twins).toHaveLength(2);
  const documented = twins.find(p => p.last_civilian_pre_service.length === 1)!;
  const ranked = twins.find(p => p.person_id !== documented.person_id)!;
  expect(documented.last_civilian_pre_service[0]).toMatchObject({ canonical_organization: "Phillips Academy" });
  expect(documented.immediate_pre_oss_affiliations[0]).toMatchObject({ canonical_organization: "156th Armored Signal Company" });
  expect(ranked.other_pre_oss_affiliations).toHaveLength(0);
  expect(ranked.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${ranked.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Stephen Whitney" })).toBeVisible();
  await expect(page.getByText("No reliable pre-OSS employer has yet been identified", { exact: false })).toBeVisible();
});

test("Civilian jobs with unknown order do not acquire a last employer or invented end date", () => {
  for (const name of ["Robert B Whittinghill", "George D Whittinghill"]) {
    const p = filing(name);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations.filter(a => a.relationship_type === "employment").length).toBeGreaterThan(0);
    expect(p.other_pre_oss_affiliations.filter(a => a.relationship_type === "employment")
      .every(a => a.end_date === null)).toBe(true);
  }
});
