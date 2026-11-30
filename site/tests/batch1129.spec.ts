import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = profiles().find((row) => row.person_id === id);
  if (!profile) throw new Error(`Missing person: ${id}`);
  return profile;
}

test("every page 219 row has a saved first review", () => {
  const page219 = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 219));
  expect(page219.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 219))).toHaveLength(46);
  expect(page219.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("only the commissioned Hubbell filing receives the confirmed Rockford role", async ({ page }) => {
  const officer = person("a7922239-92f1-5c45-938f-001c7e72e469");
  const other = person("c7f44b4c-997d-5e97-a2d6-dfd3a8343915");
  expect(officer.immediate_pre_oss_affiliations).toEqual([]);
  expect(officer.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Rockford Police Department", relationship_type: "employment",
    claim_confidence: "confirmed",
  })]);
  expect(other.other_pre_oss_affiliations).toEqual([]);
  expect(other.research_status).toBe("needs_identity_review");
  await page.goto(`./people/${officer.person_id}/`);
  await expect(page.getByRole("link", { name: "Rockford Police Department", exact: true })).toBeVisible();
  await expect(page.getByText(/Office of Strategic Services board interviews, Allied Armies in Italy/)).toBeVisible();
});

test("French and British service remain separate from U.S. employment and the oil category", async ({ page }) => {
  const hudson = person("646539a8-4980-57ff-a041-098235dad3e0");
  const huet = person("086cfbc9-ac66-5405-b8e5-7191e61dba78");
  expect(hudson.immediate_pre_oss_affiliations).toEqual([]);
  expect(huet.immediate_pre_oss_affiliations).toEqual([]);
  expect(hudson.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "General List", relationship_type: "military_assignment" }),
    expect.objectContaining({ organization_name_as_found: "Chester Beatty’s Selection Trust Group", claim_confidence: "medium" }),
  ]));
  expect(huet.other_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["military_assignment", "military_assignment"]);
  expect([hudson, huet].every((p) => p.commissioned_officer && p.allied_or_foreign_personnel)).toBe(true);
  await page.goto("./oil-companies/");
  await expect(page.getByRole("link", { name: "Duane Hudson", exact: true })).toHaveCount(0);
});

test("student, post-OSS match and duplicate questions do not imply prior employment", () => {
  const student = person("e740e448-8419-5ebf-b18f-0d3b14d300f1");
  expect(student.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_id: null, relationship_type: "student", temporal_basis: "temporal_relation_uncertain",
  })]);
  expect(student.claims.some((c) => c.sources.some((s) => s.locator_override?.includes("Aug. 28, 1942")))).toBe(true);
  const hricak = person("1a6a2889-0162-5629-95bc-c158a543eca0");
  expect(hricak.other_pre_oss_affiliations).toEqual([]);
  expect(hricak.research_status).toBe("requires_archival_review");
  const hristov = person("b62e7989-f499-506f-840a-22e05f456379");
  expect(hristov.research_status).toBe("conflicting_sources");
  expect(hristov.other_pre_oss_affiliations).toEqual([]);
  const fullHuber = person("42909a37-c74e-533c-aa4a-44a40bd79fe0");
  const shortHuber = person("4a8c8444-3ef0-55c9-8e3c-7309cf15d142");
  expect(fullHuber.possible_duplicate_group).toBeTruthy();
  expect(fullHuber.possible_duplicate_group).toBe(shortHuber.possible_duplicate_group);
  expect(fullHuber.source_records).toHaveLength(1);
  expect(shortHuber.source_records).toHaveLength(1);
});
