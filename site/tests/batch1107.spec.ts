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

test("All page 197 rows are retained and each person has a recorded review", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 197));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 197))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hasenei's Army and civilian employer are published in separate sections", async ({ page }) => {
  const p = person("56b17967-16dc-5faf-82c6-ad0011d4f432");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    relationship_type: "employment", canonical_organization: "Service Offset Printing Co.",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Service Offset Printing Co.");
  await expect(page.locator("main")).toContainText("Basic infantry training");
  await expect(page.locator("main").getByRole("link", { name: /Army Separation Qualification Record/ }).first()).toBeVisible();
});

test("Hartshorne's Wisconsin appointment is not presented as the immediate predecessor", async ({ page }) => {
  const p = person("2ed25b69-80d3-5c7b-91cd-d70bca18cd2a");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Coordinator of Information", relationship_type: "government_assignment",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "University of Wisconsin-Madison",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("University of Minnesota");
  await expect(page.locator("main")).toContainText("formal leave");
});

test("The NYSE and Peabody roles are named without inventing a direct transfer", () => {
  const h = person("3aaa55af-c172-55e7-9423-0c6adf55f15d");
  const p = person("19391177-fcbd-5eb6-85a1-da4899d811bc");
  expect(h.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    canonical_organization: "New York Stock Exchange", relationship_type: "employment",
  }), expect.objectContaining({
    relationship_type: "military_assignment", temporal_basis: "temporal_relation_uncertain",
  })]));
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "George Peabody College for Teachers", relationship_type: "employment",
  })]);
  expect(h.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
});

test("Volunteering, held identity, and no employer remain distinct", () => {
  const w = person("09c4a06c-5b44-5a4d-a153-dd598bacf8f5");
  expect(w.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "American Field Service", relationship_type: "volunteer",
  })]);
  expect(w.last_civilian_pre_service).toEqual([]);
  for (const id of ["a3118ad8-b0b2-532f-91b3-f52585447209", "02475cda-7139-5ce2-be5f-7ff54290f7e5"]) {
    const p = person(id);
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.other_pre_oss_affiliations).toEqual([]);
    expect(p.claims).toEqual([]);
  }
});
