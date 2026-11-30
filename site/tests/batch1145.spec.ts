import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const result = profiles().find((profile) => profile.person_id === id);
  if (!result) throw new Error(`Missing profile: ${id}`);
  return result;
}

test("all 46 printed page 235 rows have individual outcomes", () => {
  const group = profiles().filter((p) => p.source_records.some((row) => row.pdf_page === 235));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 235))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
});

test("the two immediate assignments are government and Army, not civilian employment", async ({ page }) => {
  const betty = find("9ebea52a-dd40-5b4e-8b74-ac779a9d9ded");
  expect(betty.immediate_pre_oss_affiliations).toMatchObject([{
    canonical_organization: "Coordinator of Information", organization_name_as_found: "C.O.J.",
    relationship_type: "government_assignment", start_date: "1942-06-08", end_date: null,
  }]);
  const geoffrey = find("58d31540-f40d-5234-a9bd-5c91d9473fd5");
  expect(geoffrey.immediate_pre_oss_affiliations).toMatchObject([{
    canonical_organization: "82nd Airborne Division", relationship_type: "military_assignment",
    start_date: "1942", end_date: "1944", temporal_basis: "explicit_immediate",
  }]);
  expect(geoffrey.other_pre_oss_affiliations).toMatchObject([{
    canonical_organization: "Princeton University", relationship_type: "student",
  }]);
  for (const p of [betty, geoffrey]) expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${geoffrey.person_id}/`);
  await expect(page.getByRole("link", { name: "82nd Airborne Division", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Croix de Guerre award and OSS routing papers/ }).first()).toBeVisible();
});

test("earlier teaching, manufacturing and foundation work are not inferred to be last or immediate", () => {
  const frank = find("a0ce01f4-a27a-5cd6-9d39-12ea816f23d3");
  expect(frank.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of New Mexico", start_date: "1941-09", end_date: null }),
    expect.objectContaining({ canonical_organization: "University of Southern California", start_date: "1938", end_date: "1941" }),
  ]));
  const george = find("19d5ef72-b3d1-5a97-89a6-cfc105db34b3");
  expect(george.source_records.find((row) => row.pdf_page === 235)?.indexed_first_name).toBe("Geoge");
  expect(george.name_variants).toContain("George E. Jonas");
  expect(george.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Pellissier Jonas and Rivet Inc.", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Louis August Jonas Foundation", relationship_type: "professional_affiliation" }),
  ]));
  for (const p of [frank, george]) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
});

test("the Texas ordnance, East Orange company and council enclosure leads remain unassigned", () => {
  for (const id of ["e7ef9c1c-0884-561e-b95b-b546484d4031", "70e468f6-7181-5794-80fb-9eb41bf82024",
    "d9fe5e43-acac-52ab-8422-56b31393dba4"]) {
    const p = find(id);
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
});
