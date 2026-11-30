import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
function profiles() {
  return snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const profile = profiles().find((p) => p.person_id === id);
  if (!profile) throw new Error(`Missing profile: ${id}`);
  return profile;
}

test("all page 237 rows retain individual review outcomes and indexed spelling", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 237));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 237))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(find("0d5fa7cc-a1a7-5fcc-acff-367d7384d3ec").source_records[0].indexed_first_name).toBe("Ricahrd");
  expect(find("142ea202-d95d-58b0-ad56-90ee60c1c1c4").other_pre_oss_affiliations).toHaveLength(0);
});

test("Joyce's immediately preceding Foreign Service assignment has no inferred final city", async ({ page }) => {
  const profile = find("c028d543-df09-5fe6-8a1e-d8dd33a1135c");
  expect(profile.immediate_pre_oss_affiliations).toMatchObject([{
    relationship_type: "government_assignment", temporal_basis: "explicit_immediate",
    end_date: "1943-11", city: null, role_title: "U.S. Foreign Service officer",
  }]);
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ city: "Havana", end_date: null }),
    expect.objectContaining({ city: "Belgrade", country: "Yugoslavia" }),
  ]));
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: /Guide to the Robert P. Joyce Papers/ }).first()).toBeVisible();
});

test("Lorents Jorgensen's school and Army links do not count as jobs", async ({ page }) => {
  const profile = find("568a6a29-3f8d-5261-a274-cb0a8a04a397");
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Shanghai American School", relationship_type: "student" }),
    expect.objectContaining({ relationship_type: "student", organization_id: null }),
    expect.objectContaining({ relationship_type: "military_assignment", publication_status: "publish_qualified", start_date: null }),
  ]));
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: "Shanghai American School", exact: true }).first()).toBeVisible();
});

test("Jourden's earlier postings and disputed Free French chronology stay separate", async ({ page }) => {
  const profile = find("04d51084-2dd9-58b3-8a83-84d74195b086");
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ city: "Brest", start_date: "1940", claim_confidence: "high" }),
    expect.objectContaining({ city: "Toulon", start_date: "1941", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "Free French Naval Forces", start_date: null, claim_confidence: "medium" }),
  ]));
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: /Attestation d’appartenance aux F.F.C./ }).first()).toBeVisible();
});

test("wartime Army notes and unsupported namesakes do not become employer claims", () => {
  const student = find("dabf03de-88e1-554b-936c-8ebd226fb574");
  expect(student.other_pre_oss_affiliations).toMatchObject([{
    organization_id: null, relationship_type: "student", claim_confidence: "medium",
  }]);
  for (const id of ["7cfe375b-3631-56f9-993c-5c90d853a046", "b939b617-e541-5523-ab43-b5a7c2a5aab5"]) {
    const held = find(id);
    expect(held.research_status).toBe("needs_identity_review");
    expect(held.other_pre_oss_affiliations).toHaveLength(0);
    expect(held.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});
