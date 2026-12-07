import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Grace Anne Stewart's dated Ohio State leave supports the immediate employer", async ({ page }) => {
  const p = people().find(p => p.display_name === "Grace A Stewart")!;
  expect(p.name_variants).toContain("Grace Anne Stewart");
  const ohio = expect.objectContaining({
    canonical_organization: "The Ohio State University",
    role_title: "Associate Professor of Geology", relationship_type: "employment",
    temporal_basis: "explicit_immediate", start_date: "1923", end_date: null,
  });
  expect(p.immediate_pre_oss_affiliations).toEqual([ohio]);
  expect(p.last_civilian_pre_service).toEqual([ohio]);
  const alberta = p.other_pre_oss_affiliations.find(a => a.role_title === "Summer geological research in Alberta");
  expect(alberta).toMatchObject({
    canonical_organization: null, relationship_type: "professional_affiliation", claim_confidence: "medium",
  });
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Geological Survey of Canada", relationship_type: "government_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("October 1, 1944");
  await expect(page.getByRole("link", { name: /Board of Trustees, Record of Proceedings/ }).first()).toBeVisible();
});

test("Arthur Stewart's college, Army intake and reported painting role stay separate", () => {
  const p = people().find(p => p.display_name === "Arthur W Stewart")!;
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Marion Military Institute", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Army intake; first posting not established", start_date: "1941-07-17" }),
    expect.objectContaining({
      role_title: "Painter in the Army ordnance department", claim_confidence: "medium", end_date: null,
    }),
  ]));
});
