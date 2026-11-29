import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Page 172 preserves all 46 printed rows and their outcomes", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 172));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 172))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Goehr's broadcasts and film credit are not named employment", async ({ page }) => {
  const id = "36461795-41af-5bad-ac6c-fa50485bbce7";
  const p = person(id);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", organization_name_as_found: "Berlin radio",
  }));
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", organization_name_as_found: "Musical Pictures", claim_confidence: "medium",
  }));
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Musical Pictures");
  await expect(page.locator("main")).toContainText("Je chante");
});

test("Goergens's USDA listing is shown as a qualified identity lead", async ({ page }) => {
  const id = "f7f1e3f0-894f-5509-b17a-948d998c830e";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Department of Agriculture", publication_status: "publish_qualified",
  }));
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("the Box 278 match remains provisional");
});

test("Goiran's prewar finance work has no named employer", () => {
  const p = person("5a21cbf5-5612-528c-8692-c1f34219643c");
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", role_title: "finance worker", employer_name_status: "unnamed",
  }));
  expect(p?.last_civilian_pre_service).toEqual([]);
});

test("Name-conflicted and out-of-period Army entries do not gain prior jobs", () => {
  for (const id of ["c3d14504-268f-5d5a-ae24-1c3b2262e7f0", "d1518b6b-1558-588f-bd22-58d8aca5944c",
                    "3d21a554-42bf-5928-add8-71d9d4968073"]) {
    expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});
