import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed page 176 entries retain a reviewed outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 176));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 176))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Joseph Gould's Army, union, study and publicity roles stay separate", async ({ page }) => {
  const id = "5e83d28c-98e0-5412-af19-f634538a1d4e";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment", temporal_basis: "explicit_immediate",
  }));
  expect(p?.last_civilian_pre_service).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization: "United Artists", relationship_type: "employment"}),
    expect.objectContaining({canonical_organization: "Screen Publicists Guild", relationship_type: "professional_affiliation"}),
    expect.objectContaining({canonical_organization: "Columbia University", relationship_type: "student"}),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Camp Croft");
  await expect(page.locator('main a[href*="OSS-and-London-Germans.pdf#page=5"]').first()).toBeVisible();
});

test("Goubillon's wartime café is not shown as a proved pre-OSS employer", async ({ page }) => {
  const id = "155e505f-6678-59be-8fe5-1d5c03c4077b";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "café proprietor", claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("café proprietor");
});

test("Gotschall and foreign identity leads carry no speculative affiliates", () => {
  for (const id of ["eeda773b-c5d5-5ab9-a90b-85fc75da1e76", "0521e9e9-220b-5689-9aaa-19a1badce906",
                    "3b7f0a44-409d-5f38-a67c-ab7b37010bd4", "c2ced3b7-37d8-5dd0-8ec8-65427ce73caa"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});
