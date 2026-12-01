import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 279));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("all page 279 originals have individual outcomes without joining the Linton filings", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 279))).toHaveLength(46);
  expect(cohort().every(p => p.research_status !== "not_started")).toBe(true);
  const lintons = [...named("Page K Linton"), ...named("Paige K Linton")];
  expect(lintons).toHaveLength(3);
  expect(new Set(lintons.map(p => p.person_id)).size).toBe(3);
  expect(new Set(lintons.map(p => p.possible_duplicate_group)).size).toBe(1);
  expect(lintons.every(p => p.claims.length === 0)).toBe(true);
});

test("the teaching appointment and Navy are public but neither is an immediate predecessor", async ({ page }) => {
  const [lisle] = named("Raymond E Lisle");
  expect(lisle.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(lisle.last_civilian_pre_service).toHaveLength(0);
  expect(lisle.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "City College of New York", relationship_type: "employment",
  }));
  expect(lisle.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Navy", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${lisle.person_id}/`);
  await expect(page.getByRole("heading", { name: "Raymond E Lisle", exact: true })).toBeVisible();
  await expect(page.getByText("History instructor", { exact: true }).first()).toBeVisible();
});

test("Lipsett's dated authorship does not establish the start of his Bureau role", () => {
  const [lipsett] = named("Alexander S Lipsett");
  expect(lipsett.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Author", canonical_organization: null,
  }));
  expect(lipsett.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Executive director", temporal_basis: "temporal_relation_uncertain",
    canonical_organization: "Public and Labor Relations Service Bureau", employer_name_status: null,
    claim_confidence: "medium",
  }));
  expect(lipsett.immediate_pre_oss_affiliations).toHaveLength(0);
});

test("the two Lipton cards produce one category and the Scouts report names an employer", () => {
  const [lipton] = named("Harold A Lipton");
  expect(lipton.other_pre_oss_affiliations).toHaveLength(1);
  expect(lipton.other_pre_oss_affiliations[0]).toEqual(expect.objectContaining({
    role_title: "Lawyer or judge (combined category)", canonical_organization: null,
    employer_name_status: null,
  }));
  const [lippitt] = named("Ronald Lippitt");
  expect(lippitt.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Boy Scouts of America",
    role_title: "Assistant director, Research and Statistical Service", relationship_type: "employment",
  }));
  expect(lippitt.last_civilian_pre_service).toHaveLength(0);
});
