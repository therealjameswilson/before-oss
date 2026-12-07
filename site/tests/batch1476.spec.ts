import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stavanja's documented work and Army career are separate on the profile", async ({ page }) => {
  const p = people().find(x => x.display_name === "Lewis C Stavanja")!;
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1940-10", end_date: "1943-10",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "White Motor Car Company", relationship_type: "employment", end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Officer Candidate School; commissioned in June 1942", { exact: true }).first()).toBeVisible();
});

test("later Army coding does not publish an earlier employer or school", () => {
  const profiles = people();
  for (const name of ["John G Stary", "John M Stavrou", "Mason B Starring"]) {
    const p = profiles.find(x => x.display_name === name)!;
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations.every(a => a.relationship_type === "military_assignment")).toBe(true);
  }
});
