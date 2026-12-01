import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 286));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("every original stays present without transferring jobs between similar names", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 286))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0)).toBe(true);
  expect(cohort().every(p => !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  expect(named("Richard Lyman").person_id).not.toBe(named("Richard S Lyman").person_id);
  expect(named("Richard Lyman").claims).toHaveLength(0);
  expect(named("Richard S Lyman").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Duke University", relationship_type: "employment",
  }));
  expect(named("A R Lusey").claims).toHaveLength(0);
});

test("the two direct military predecessors are distinct from earlier civilian employment", async ({ page }) => {
  const lutkins = named("Larue R Lutkins");
  expect(lutkins.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Army, Fort Belvoir", temporal_basis: "explicit_immediate",
  }));
  expect(named("Peter K Lutken Jr.").immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "V Force", relationship_type: "military_assignment",
  }));
  const lyford = named("Richard H Lyford");
  expect(lyford.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(lyford.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Walt Disney Studios", relationship_type: "employment",
  }));
  await page.goto(`./people/${lyford.person_id}/`);
  await expect(page.getByRole("link", { name: "Walt Disney Studios", exact: true }).first()).toBeVisible();
});

test("unnamed employers and qualified candidate affiliations stay visibly distinct", () => {
  const nita = named("Nita Lussier");
  expect(nita.person_id).not.toBe(named("Betty A Lussier").person_id);
  expect(nita.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Maryland", relationship_type: "student",
  }));
  expect(nita.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: null, employer_name_status: "unnamed", relationship_type: "employment",
  }));
  expect(named("Angelo N Lygizos").last_civilian_pre_service).toContainEqual(expect.objectContaining({
    employer_name_status: "unnamed", city: "Holyoke",
  }));
  const lupis = named("Guiseppe Lupis");
  expect(lupis.identity_status).toBe("probable");
  expect(lupis.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Mazzini Society", publication_status: "publish_qualified",
    relationship_type: "professional_affiliation",
  }));
});
