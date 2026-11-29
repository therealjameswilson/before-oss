import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Every printed page 162 entry has a saved outcome", () => {
  const roster = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 162));
  expect(roster).toHaveLength(46);
  expect(roster.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 162))).toHaveLength(46);
  for (const { research_status } of roster) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Garnett has a dated student affiliation and separately qualified Navy service", async ({ page }) => {
  const id = "57f98b8b-8b3f-5ef3-895a-9a7d56ebb83d";
  const profile = person(id);
  expect(profile?.name_variants).toContain("John Ryland Garnett");
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Virginia", relationship_type: "student", end_date: "1936",
  }));
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Navy", relationship_type: "military_assignment",
    temporal_basis: "temporal_relation_uncertain",
  }));
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("John Ryland Garnett");
  await expect(page.locator("main")).toContainText("University of Virginia");
});

test("Garoute's wartime network does not appear as a pre-OSS affiliation", async ({ page }) => {
  const id = "08b93288-0a5e-5979-bf7c-30fc1402a690";
  const profile = person(id);
  expect(profile?.name_variants).toContain("Henri Félix Garoute");
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toEqual([]);
  expect(profile?.claims.some((claim) => claim.claim_type === "identity" && claim.claim_text.includes("Wi-Wi"))).toBeTruthy();
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="evidence"]')).toContainText("OSS-linked Wi-Wi network");
});

test("Gardulski's source variant is preserved without renaming the printed row", () => {
  const id = "3b30be16-26fa-542d-b3bd-1a5540758238";
  const profile = person(id);
  expect(profile?.source_records).toContainEqual(expect.objectContaining({ indexed_last_name: "Garduluski" }));
  expect(profile?.name_variants).toContain("Francis M. Gardulski");
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", organization_id: null, role_title: expect.stringContaining("repair occupation"),
  }));
  expect(person("83721423-fa39-51b2-8b91-9f1ec3234269")?.other_pre_oss_affiliations).toEqual([]);
});
