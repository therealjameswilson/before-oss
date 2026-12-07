import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Steinberg has a dated OWI assignment and distinct magazine contributions", async ({ page }) => {
  const saul = people().find(p => p.display_name === "Saul Steinberg")!;
  expect(saul.last_civilian_pre_service).toHaveLength(0);
  expect(saul.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Office of War Information",
    relationship_type: "government_assignment", start_date: "1942-11",
  }));
  for (const title of ["The New Yorker", "Bertoldo", "Settebello"]) {
    expect(saul.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: title, relationship_type: "professional_affiliation",
    }));
  }
  await page.goto(`./people/${saul.person_id}/`);
  await expect(page.getByText("Civilian graphics consultant", { exact: true }).first()).toBeVisible();
});

test("the exact Reserve cards are not a work-end or active-duty date", () => {
  for (const name of ["Jack A Stein", "Robert L Stein", "Frederick E Steinbach"]) {
    const p = people().find(x => x.display_name === name)!;
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      role_title: "Enlisted Reserve Corps intake", end_date: null, relationship_type: "military_assignment",
    }));
  }
});
