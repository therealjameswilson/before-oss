import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "835"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wickes's Army assignment and university study are not civilian employment", async ({ page }) => {
  expect(box).toHaveLength(25);
  const p = filing("George A Wickes");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", temporal_basis: "explicit_immediate",
    organization_name_as_found: "Army Specialized Training Program",
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    canonical_organization: "University of California, Berkeley", relationship_type: "student",
  })]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "George A Wickes" })).toBeVisible();
  await expect(page.getByRole("link", { name: "The Spy Who Taught Me" }).first()).toBeVisible();
});

test("Wiedemann's affiliation is cited without inventing a job or transfer", async ({ page }) => {
  const p = filing("Howard Wiedemann");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toHaveLength(3);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    canonical_organization: "Institute of Current World Affairs", relationship_type: "professional_affiliation",
  })]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Letter to Kenneth May" }).first()).toBeVisible();
});

test("The padded match and post-OSS conflict do not assign mismatched jobs", () => {
  for (const name of ["Frederick J Widmayer", "Henry W Wieringa"]) {
    const p = filing(name);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
});
