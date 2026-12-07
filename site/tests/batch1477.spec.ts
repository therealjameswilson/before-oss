import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stees has a confirmed military predecessor, not an inferred civilian employer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Ernest W Stees")!;
  expect(p.commissioned_officer).toBe(true);
  expect(p.identity_status).toBe("confirmed");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "North Africa Replacement Pool (U.S. Army)",
    relationship_type: "military_assignment", end_date: "1944-01",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: /Interim Report of the Board of Officers/ }).first()).toBeVisible();
});

test("dated earlier study and publishing are not silently converted into employment or immediacy", () => {
  const profiles = people();
  const philip = profiles.find(p => p.display_name === "Philip O Stearns")!;
  const francis = profiles.find(p => p.display_name === "Francis J Steegmuller")!;
  expect(philip.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(philip.other_pre_oss_affiliations.some(a => a.relationship_type === "student")).toBe(true);
  expect(francis.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "The New Yorker", relationship_type: "professional_affiliation",
  }));
  expect(francis.last_civilian_pre_service).toHaveLength(0);
});
