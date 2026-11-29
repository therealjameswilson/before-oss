import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed entries on page 174 remain visible with a saved outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 174));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 174))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Goodpasture's transferring agency is displayed separately from her last civilian firm", async ({ page }) => {
  const id = "9a2c2096-4845-5336-be62-89d233f1a2b5";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "War Relocation Authority", relationship_type: "government_assignment", temporal_basis: "explicit_immediate",
  }));
  expect(p?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Elko Photographic Finishing Co.", relationship_type: "employment", end_date: null,
  }));
  const university = p?.other_pre_oss_affiliations.filter(a => a.canonical_organization === "University of Oklahoma");
  expect(university?.map(a => a.relationship_type).sort()).toEqual(["employment", "student"]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("War Relocation Authority");
  await expect(page.locator("main")).toContainText("Elko Photographic Finishing Co.");
  await expect(page.locator('main a[href*="104-10193-10079.pdf#page=253"]').first()).toBeVisible();
});

test("Unlinked patent assignment does not become a verified oil employer", () => {
  const p = person("41b45790-527d-5948-afcd-50e8e02a58ee");
  expect(p?.other_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toEqual([]);
});

test("Postwar and unresolved Army identity leads do not supply earlier employment", () => {
  for (const id of ["426c5f91-777a-5f05-86b5-85fbf1a4b1f0", "5cd64f4b-ceaa-5eec-a956-542e0c153ce7",
                    "e657ff74-bef0-5adc-908a-19eed114c82c", "cd92496e-c884-5e39-ab97-04812a1ea3ec"]) {
    const p = person(id);
    expect(p?.immediate_pre_oss_affiliations).toEqual([]);
    expect(p?.other_pre_oss_affiliations).toEqual([]);
  }
});
