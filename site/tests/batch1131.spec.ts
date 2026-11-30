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

test("all printed page 221 rows advance beyond discovery status", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 221));
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 221))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count >= 2 &&
    !["candidate_found", "in_progress", "not_started"].includes(p.research_status))).toBe(true);
});

test("Allan Oakley Hunter's FBI job is a last civilian employer, not a military predecessor", async ({ page }) => {
  const profile = person("fb4d3a98-f62c-501a-a77f-54e68cefc3d4");
  expect(profile.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Federal Bureau of Investigation", relationship_type: "employment",
    start_date: "1940", end_date: "1944",
  })]);
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: "Federal Bureau of Investigation", exact: true })).toBeVisible();
  await expect(page.getByText(/professional and government service/).first()).toBeVisible();
});

test("Hungarland's Army service and telegraph category do not name a civilian employer", () => {
  const profile = person("ed848042-985f-5dce-939b-2938b202f8ac");
  expect(profile.last_civilian_pre_service).toEqual([]);
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", canonical_organization: "U.S. Army Signal Corps" }),
    expect.objectContaining({ relationship_type: "unknown", organization_id: null, role_title: "Telegraph operator (Army-recorded category)" }),
  ]));
  const ian = person("d683d7ac-1ef9-5508-ace1-804a22056419");
  expect(ian.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    occupation: "Author, editor, or reporter", relationship_type: "unknown", organization_id: null,
  })]);
});

test("Alfred Humm's French assignment is qualified; Edward Hunter's namesake press leads are withheld", async ({ page }) => {
  const humm = person("d82f409e-091e-5e42-9e06-634ac6a1b120");
  expect(humm.immediate_pre_oss_affiliations).toEqual([]);
  expect(humm.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "government_assignment", claim_confidence: "medium",
    temporal_basis: "temporal_relation_uncertain",
  })]);
  const ed = person("1c9d9383-9dc1-51a4-ac6a-5e0418db3d59");
  expect(ed.other_pre_oss_affiliations).toEqual([]);
  expect(ed.research_status).toBe("needs_identity_review");
  await page.goto(`./people/${humm.person_id}/`);
  await expect(page.getByRole("link", { name: "Direction générale des études et recherches", exact: true })).toBeVisible();
  await expect(page.getByText("Name in source: DGER", { exact: true })).toBeVisible();
});
