import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const profiles = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = profiles().find((row) => row.person_id === id);
  if (!profile) throw new Error(`Missing person: ${id}`);
  return profile;
}

test("all 46 page-222 rows have saved first reviews", () => {
  const group = profiles().flatMap((p) => p.source_records
    .filter((r) => r.pdf_page === 222).map(() => p));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hussey has a cited earlier insurer, not an immediate or last civilian employer", async ({ page }) => {
  const profile = person("6b3019fb-f45c-53d7-bec8-9333e2af04ba");
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.last_civilian_pre_service).toEqual([]);
  expect(profile.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Boit, Dalton & Church", relationship_type: "employment",
    temporal_basis: "documented_prewar", claim_confidence: "high",
  })]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: "Boit, Dalton & Church", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /Polk's Providence city directory, 1940/ })).toBeVisible();
});

test("Huus keeps the indexed spelling and receives a military pathway, not a civilian job", async ({ page }) => {
  const profile = person("5f46776e-f4d4-59b4-8f4a-095d8b663018");
  expect(profile.display_name).toBe("Wils Huus");
  expect(profile.name_variants).toContain("Nels Huus");
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army, 99th Infantry Battalion (Separate)", relationship_type: "military_assignment",
  })]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("heading", { name: "Wils Huus" })).toBeVisible();
  await expect(page.getByRole("link", { name: /Among the Firsts/ })).toBeVisible();
});

test("source code 703 denotes aircraft construction, and different-record matches do not transfer a career", () => {
  const hurr = person("e9d48e16-df34-55da-a671-8f02a9c8125f");
  expect(hurr.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    occupation: "Semiskilled occupation in aircraft construction", organization_id: null,
  })]);
  const hurley = person("d81f3768-8dfa-5f5a-8b9d-121739f31a19");
  expect(hurley.research_status).toBe("conflicting_sources");
  expect(hurley.other_pre_oss_affiliations).toEqual([]);
  const hurewitz = person("8f40ccea-3be6-5175-a5c3-de961774a37e");
  expect(hurewitz.other_pre_oss_affiliations.map((a) => a.relationship_type).sort()).toEqual(["military_assignment", "student"]);
});
