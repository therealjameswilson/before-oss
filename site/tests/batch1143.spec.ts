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

test("every page 233 entry has a substantive outcome and both James H Johnson profiles survive", () => {
  const group = profiles().flatMap((profile) => profile.source_records
    .filter((row) => row.pdf_page === 233).map(() => profile));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const james = group.filter((p) => p.display_name === "James H Johnson");
  expect(new Set(james.map((p) => p.person_id)).size).toBe(2);
  expect(james.every((p) => p.other_pre_oss_affiliations.length === 0)).toBe(true);
  expect(find("05600d11-5501-504e-b371-f41258c70c78").source_records[0].indexed_middle).toBe("p");
});

test("Larrabee Johnson's Dartmouth evidence is dated student status, not employment", async ({ page }) => {
  const profile = find("1c5086e4-7e96-5470-a19a-cb50fa37b64d");
  expect(profile.name_variants).toContain("Larry Johnson");
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  expect(profile.other_pre_oss_affiliations).toMatchObject([{
    organization_name_as_found: "Dartmouth", role_title: "Student, Class of 1943",
    relationship_type: "student", start_date: "1941-04-01", temporal_basis: "documented_prewar", claim_confidence: "high",
  }]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByText("Student, Class of 1943", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Binghamton", exact: true }).first()).toBeVisible();
});

test("the Gerald and Howard field collisions retain individual unresolved affiliation profiles", () => {
  for (const id of ["0e4e59de-4b93-5c7f-ad75-43a154c96c40", "4dba4bed-fe09-5e5e-9bdc-e8b433734e85"]) {
    const profile = find(id);
    expect(profile.identity_status).toBe("conflicting");
    expect(profile.research_status).toBe("conflicting_sources");
    expect(profile.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("held namesakes and post-OSS occupation evidence do not produce pre-OSS jobs", () => {
  const statuses = [
    ["ca6d8eac-949d-5137-9402-c321564de3b4", "needs_identity_review"], // pilot lead
    ["576bd018-a5af-5e3d-95c7-a6ebbc556b93", "needs_identity_review"], // 168 Army names
    ["bba60a1f-3872-559e-a5fb-b0d9675d9dc9", "needs_identity_review"], // Bancroft lead
    ["b039445f-c260-5993-b7ad-b13bd8a4620f", "needs_temporal_review"], // November 1945
  ];
  for (const [id, status] of statuses) {
    const profile = find(id);
    expect(profile.research_status).toBe(status);
    expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(profile.other_pre_oss_affiliations).toHaveLength(0);
  }
});
