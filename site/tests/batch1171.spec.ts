import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((r) => r.pdf_page === 261));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing p. 261 entry: ${name}`);
  return p;
}

test("page 261 has a separately reviewed outcome for every printed row", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 261))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 2 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["Shoishi Kurahashi", "Walter M Kuznecoff", "Theodore R Kuse", "August M Kuster", "Anthony F Kwiatkowki"]) {
    expect(profile(name).research_status).toBe("conflicting_sources");
    expect(profile(name).claims).toHaveLength(0);
  }
  const james = profile("James D Kuntuzos");
  expect(james.identity_status).toBe("high_confidence");
  expect(james.research_status).toBe("requires_archival_review");
  expect(james.claims).toHaveLength(0);
});

test("a documented mission role is not payroll, and never transfers to the second Kuschke filing", async ({ page }) => {
  const linked = profile("Mary C Kuschke");
  const held = profile("Mary Kuschke");
  expect(linked.person_id).not.toBe(held.person_id);
  expect(linked.possible_duplicate_group).toBeTruthy();
  expect(linked.possible_duplicate_group).toBe(held.possible_duplicate_group);
  expect(linked.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(linked.last_civilian_pre_service).toHaveLength(0);
  expect(held.claims).toHaveLength(0);
  expect(linked.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Orthodox Presbyterian Church, Committee on Foreign Missions",
    role_title: "Missionary helper", relationship_type: "professional_affiliation", claim_confidence: "high",
  }));
  expect(linked.claims.every((c) => c.sources.length >= 2)).toBe(true);
  await page.goto(`./people/${linked.person_id}/`);
  await expect(page.getByRole("link", { name: "Orthodox Presbyterian Church, Committee on Foreign Missions", exact: true }).first()).toBeVisible();
});

test("the Philippines lecturer role stays separate from the planned Yale-based Army role", () => {
  const k = profile("Kenneth Kurihara");
  expect(k.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(k.last_civilian_pre_service).toHaveLength(0);
  expect(k.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of the Philippines", relationship_type: "employment", claim_confidence: "high",
  }));
  expect(k.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "U.S. Army Specialized Training Program at Yale University", claim_confidence: "medium",
    relationship_type: "government_assignment", temporal_basis: "temporal_relation_uncertain",
  }));
});

test("documented Army pathways remain separate from college study and civilian employers", () => {
  const k = profile("Andrew Y Kuroda");
  expect(k.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "U.S. Army Japanese Language School at the University of Michigan",
    relationship_type: "government_assignment", temporal_basis: "explicit_immediate",
  })]);
  expect(k.last_civilian_pre_service).toHaveLength(0);
  expect(k.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Salem Japanese Community Church", relationship_type: "professional_affiliation",
  }));
  const w = profile("Walter P Kuzmuk");
  expect(w.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  })]);
  expect(w.last_civilian_pre_service).toHaveLength(0);
  expect(w.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Ohio University", relationship_type: "student",
  }));
});
