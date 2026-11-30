import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let fixture: PersonProfile[] | undefined;
function profiles() {
  return fixture ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const person = profiles().find((row) => row.person_id === id);
  if (!person) throw new Error(`Profile missing: ${id}`);
  return person;
}

test("page 227 contains 46 reviewed rows and two distinct Harold B Jacobsen profiles", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 227).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((person) => person.research_attempt_count > 0 && person.research_status !== "not_started")).toBe(true);
  const harolds = group.filter((person) => person.display_name === "Harold B Jacobsen");
  expect(new Set(harolds.map((person) => person.person_id)).size).toBe(2);
  expect(harolds.every((person) => person.other_pre_oss_affiliations.length === 0)).toBe(true);
  expect(harolds.flatMap((person) => person.source_records.map((row) => row.box)).sort()).toEqual(["367", "368"]);
});

test("Jacot's Army category does not become a named employer or a dated OSS predecessor", async ({ page }) => {
  const person = find("1af9f907-8880-58b8-bf11-5c315680dd0b");
  expect(person.identity_status).toBe("high_confidence");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Secretary", organization_id: null, claim_confidence: "medium",
    temporal_basis: "temporal_relation_uncertain", start_date: "1942-11-27",
  }]);
  expect(person.name_variants).toContain("Nestor Ed Jacot");
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Operation MAGPIE Liberates Allied Prisoners in China" }).first()).toBeVisible();
});

test("the student category and radio occupation remain distinct and unnamed", () => {
  const student = find("784428c7-9832-536c-94dc-0236ad0b7240");
  const radio = find("a3267306-95f7-5942-bea0-76f8a379145d");
  expect(student.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "student", organization_id: null, claim_confidence: "medium",
  }]);
  expect(radio.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "unknown", organization_id: null, occupation: "Radio operator",
  }]);
  expect(radio.display_name).toBe("Warren Jackson Jr.");
});

test("wrong-name Army hit and held career leads stay out of public role data", async ({ page }) => {
  const junior = find("dcbfca43-d17c-513e-99a7-17f163ae4b43");
  expect(junior.identity_status).toBe("conflicting");
  expect(junior.other_pre_oss_affiliations).toHaveLength(0);
  for (const id of [
    "179d7906-7c1b-5fa7-baaa-251877dcca8a", // William Hardin Jackson
    "9f6a8f11-c716-5240-80f7-e264b328dadd", // Hans Jacob
    "ccf0a178-30b8-5846-8ce4-3123373d7469", // Rolf Jacoby
  ]) {
    const person = find(id);
    expect(person.research_status).toBe("needs_identity_review");
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${junior.person_id}/`);
  await expect(page.getByRole("heading", { name: "Junior C Jackson" })).toBeVisible();
});
