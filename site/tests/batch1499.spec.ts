import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Tadao Takayanagi's concurrent jobs do not imply a single immediate employer", async ({ page }) => {
  const profiles = people();
  const son = profiles.find(p => p.display_name === "Tadao T Takayanagi")!;
  const father = profiles.find(p => p.display_name === "Tokutaro Takayanagi")!;
  expect(son.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University Hospital (Ann Arbor)", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Weber's Tavern", relationship_type: "employment" }),
  ]));
  expect(son.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(son.last_civilian_pre_service).toHaveLength(0);
  expect(father.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Taka Nursery", relationship_type: "self_employment",
  }));
  await page.goto(`./people/${son.person_id}/`);
  await expect(page.locator("main")).toContainText("University Hospital");
  await expect(page.locator("main")).toContainText("Weber's Tavern");
});

test("a dated Poston observation is not an employment interval", async ({ page }) => {
  const p = people().find(x => x.display_name === "Tadami Tachino")!;
  expect(p.identity_status).toBe("probable");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment", role_title: "Translator",
    start_date: null, end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Adult Education Department");
});

test("dated enlistment for one William Takala does not transfer to the other", async ({ page }) => {
  const matches = people().filter(p => p.display_name === "William A Takala");
  expect(matches).toHaveLength(2);
  const p = matches.find(x => x.identity_status === "high_confidence")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1942-12-31",
  }));
  expect(matches.find(x => x.person_id !== p.person_id)!.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("December 31, 1942");
});

test("Taggart's Berkeley studies and Justice assignment are distinct", async ({ page }) => {
  const p = people().find(x => x.display_name === "Spencer L Taggart")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of California, Berkeley", relationship_type: "student",
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "U.S. Department of Justice", relationship_type: "government_assignment",
    end_date: null, temporal_basis: "probable_immediate",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Graduate student in history");
});
