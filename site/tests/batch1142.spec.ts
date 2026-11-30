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

test("all 46 page 232 entries have individual outcomes, preserving names and suffixes", () => {
  const group = profiles().flatMap((profile) => profile.source_records
    .filter((row) => row.pdf_page === 232).map(() => profile));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["A R Johnson", "Arthur R Johnson", "Charles R Johnson Jr.", "Clayton E Johnson Jr.",
    "Eules Johnson", "Eules M Johnson", "Eleanore L Johnson"]) {
    expect(group.filter((p) => p.display_name === name)).toHaveLength(1);
  }
});

test("Edgar Johnson's Nebraska wartime release is distinguished from earlier teaching", async ({ page }) => {
  const profile = find("9f417c70-101e-5c04-ba73-5b3bef9ffe53");
  expect(profile.immediate_pre_oss_affiliations).toMatchObject([{
    organization_name_as_found: "University of Nebraska", role_title: "Professor of history",
    relationship_type: "employment", end_date: "1943-02-20", temporal_basis: "explicit_immediate", claim_confidence: "high",
  }]);
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "University of Wisconsin", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "Culver Military Academy", relationship_type: "employment" }),
  ]));
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByText("Professor of history", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Guide to the Edgar N. Johnson Papers/ }).first()).toBeVisible();
});

test("Ellsworth Johnson's Army medic service and unnamed laboratory occupation stay separate", () => {
  const profile = find("a9fedce4-1e40-578b-90a8-22f52f61a577");
  expect(profile.immediate_pre_oss_affiliations).toMatchObject([{
    role_title: "Army medic", relationship_type: "military_assignment", temporal_basis: "explicit_immediate",
  }]);
  expect(profile.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Laboratory technician or assistant", organization_id: null, claim_confidence: "medium",
  }]);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
});

test("strong Army leads support only the coded observation; ambiguous people get no work history", () => {
  expect(find("4ebac569-31f4-5ee1-ab10-434d9394f28c").other_pre_oss_affiliations).toMatchObject([{
    occupation: "Nursery or landscaping laborer", organization_id: null, start_date: "1941-01-31",
  }]);
  expect(find("2ec73179-0345-5d6a-8821-4ebc058afd0b").other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "student", organization_id: null, claim_confidence: "medium",
  }]);
  for (const id of [
    "00393281-7038-537c-bbb9-8c0707cee901", // unnumbered Eules Johnson
    "8039107d-628a-59dd-ba40-dc9df87d2498", // Charles R Johnson Jr: no independent actor link
    "f7e6ddfd-78c1-5628-a058-5783b7845863", // Carlton W Johnson: Army data anomaly
    "2bdde252-a419-5c69-b825-5eb1a0ca4b0f", // Elmer G Johnson: grade unresolved
  ]) {
    const profile = find(id);
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(profile.other_pre_oss_affiliations).toHaveLength(0);
  }
});
