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

test("all printed page 224 items have an outcome and Joseph H. Immel remains two entries", () => {
  const group = profiles().flatMap((p) => p.source_records
    .filter((r) => r.pdf_page === 224).map(() => p));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  const immels = group.filter((p) => p.display_name === "Joseph H Immel");
  expect(new Set(immels.map((p) => p.person_id)).size).toBe(2);
  expect(immels.every((p) => p.research_status === "needs_identity_review")).toBe(true);
});

test("Imbrey's course is military and his college is not an employer", async ({ page }) => {
  const person = find("85528f98-d229-51c5-9dcc-8caa853063bb");
  expect(person.immediate_pre_oss_affiliations).toMatchObject([
    { canonical_organization: "Army Specialized Training Program", relationship_type: "military_assignment" },
  ]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of North Carolina at Chapel Hill", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "U.S. Army Signal Corps", relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Interview with Howard Imbrey" }).first()).toBeVisible();
});

test("Ingegni's dated school claim does not include an undated employer", async ({ page }) => {
  const person = find("dc0bf69a-3848-58c4-a012-993c6bfd1686");
  expect(person.other_pre_oss_affiliations).toMatchObject([
    { canonical_organization: "Lee High School", relationship_type: "student", end_date: "1939" },
  ]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Albert Anthony Ingegni Jr. obituary" })).toBeVisible();
});

test("coded observations have no employer and spelling variants stay unassigned", () => {
  const imhof = find("ec741170-0f2e-5e40-865a-07d0d591bdfa");
  expect(imhof.other_pre_oss_affiliations).toMatchObject([
    { occupation: "Skilled compositor or typesetter", organization_id: null, claim_confidence: "medium" },
  ]);
  const cook = find("b1c5e083-0ddb-5912-83de-b8e8fff3e2f0");
  expect(cook.other_pre_oss_affiliations).toMatchObject([
    { occupation: "Cook, excluding private households", organization_id: null, claim_confidence: "high" },
  ]);
  for (const id of ["fc3cd2dc-8a65-5ed4-a358-b25c5ba97d99", "b7644de0-8624-59d6-8e1b-cf9e52c3dc57"]) {
    const person = find(id);
    expect(person.research_status).toBe("needs_identity_review");
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});
