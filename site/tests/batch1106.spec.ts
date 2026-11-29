import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function person(id: string) {
  const value = people().find((p) => p.person_id === id);
  if (!value) throw new Error(`Missing profile ${id}`);
  return value;
}

test("All 46 page 196 records have a saved disposition and the two James D. Harts stay separate", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 196));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 196))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && !["in_progress", "not_started"].includes(p.research_status))).toBe(true);
  for (const id of ["d8ec3b3e-6488-5198-9c3a-999eb13c826c", "562ac73f-833e-5ff0-a54e-05fc7fa53343"]) {
    const filing = person(id);
    expect(filing.research_attempt_count).toBe(2);
    expect(filing.research_status).toBe("needs_identity_review");
    expect(filing.other_pre_oss_affiliations).toEqual([]);
    expect(filing.claims).toEqual([]);
  }
});

test("Harrison's Fortune employment remains distinct from freelance work", async ({ page }) => {
  const p = person("ee776895-8578-5b58-8d7a-750f26963365");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Fortune magazine", relationship_type: "employment", temporal_basis: "documented_prewar" }),
    expect.objectContaining({ organization_id: null, relationship_type: "self_employment" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Freelance cartographer");
  await expect(page.locator("main")).toContainText("Fortune magazine");
});

test("A military transition is distinct from an aircraft-manufacturing occupation", async ({ page }) => {
  const officer = person("055a087f-0dc3-59f0-bc50-095ada397b3e");
  const civilian = person("79f0ac5d-dbb0-5ae8-a11f-fdc3006f1ca8");
  expect(officer.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", temporal_basis: "explicit_immediate",
  })]);
  expect(civilian.immediate_pre_oss_affiliations).toEqual([]);
  expect(civilian.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_id: null, temporal_basis: "temporal_relation_uncertain",
  })]);
  await page.goto(`./people/${civilian.person_id}/`);
  await expect(page.locator("main")).toContainText("Aircraft manufacturing");
  await expect(page.locator("main")).not.toContainText("Automobile manufacturing");
});

test("Auxiliary evidence does not make an employer or resolve a shared-field case", () => {
  const p = person("9f9c5f46-dc6d-57a1-8a46-2fccc65eb8f5");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Women's Army Auxiliary Corps", relationship_type: "military_assignment", temporal_basis: "temporal_relation_uncertain" }),
    expect.objectContaining({ organization_id: null, relationship_type: "unknown" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  const held = person("61b03400-efb9-5afa-ab74-15cc75b04b29");
  expect(held.research_status).toBe("needs_identity_review");
  expect(held.other_pre_oss_affiliations).toEqual([]);
  expect(held.claims).toEqual([]);
});
