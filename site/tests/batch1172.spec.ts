import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((r) => r.pdf_page === 262));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing p. 262 entry: ${name}`);
  return p;
}

test("every page 262 row is preserved with its own recorded review disposition", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 262))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const kyrias = profile("Vangjel N Kyrias");
  expect(kyrias.identity_status).toBe("high_confidence");
  expect(kyrias.research_status).toBe("requires_archival_review");
  expect(kyrias.claims).toHaveLength(0);
  for (const name of ["Lowell F Lablue", "Laurence W Labreck", "Louis E Labreque", "George W Lacouture", "John J Lafferty"]) {
    expect(profile(name).research_status).toBe("conflicting_sources");
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Persis Ladd entered OSS as a graduate, not as a Radcliffe employee", async ({ page }) => {
  const persis = profile("Persis J Ladd");
  expect(persis.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Radcliffe College", role_title: "Undergraduate student",
    relationship_type: "student", temporal_basis: "explicit_immediate", end_date: "1944",
  })]);
  expect(persis.last_civilian_pre_service).toHaveLength(0);
  expect(persis.claims.every((c) => c.sources.length >= 2)).toBe(true);
  await page.goto(`./people/${persis.person_id}/`);
  await expect(page.getByRole("link", { name: "Radcliffe College", exact: true }).first()).toBeVisible();
});

test("civilian jobs, Army service, and the earlier bank appointment remain distinct", () => {
  const la = profile("Weston Labarre");
  expect(la.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(la.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "War Relocation Authority", relationship_type: "employment",
    start_date: "1943-05-12", end_date: "1943-06-26",
  })]);
  expect(la.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Rutgers University", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Menninger Clinic", relationship_type: "professional_affiliation" }),
  ]));
  const bank = profile("Valerian Lada-Mocarski");
  expect(bank.last_civilian_pre_service).toHaveLength(0);
  expect(bank.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "J. Henry Schroder Banking Corporation", relationship_type: "employment",
  }));
  const kyllo = profile("Clifford G Kyllo");
  expect(kyllo.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kyllo.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment", start_date: "1942-11-02",
  }));
});

test("documented candidates stay visibly qualified and never transfer between filings", () => {
  const earlier = profile("Louis J Lacabanne");
  const separate = profile("Louis J Ladabanne");
  expect(earlier.person_id).not.toBe(separate.person_id);
  expect(earlier.possible_duplicate_group).toBeTruthy();
  expect(earlier.possible_duplicate_group).toBe(separate.possible_duplicate_group);
  expect(earlier.claims).toHaveLength(1);
  expect(earlier.claims[0].publication_status).toBe("publish_qualified");
  expect(separate.claims).toHaveLength(0);
  for (const name of ["William S.B. Lacy", "William M Laas", "John F Kwock"]) {
    const candidate = profile(name);
    expect(candidate.identity_status).toBe("probable");
    expect(candidate.claims.length).toBeGreaterThan(0);
    expect(candidate.claims.every((c) => c.publication_status === "publish_qualified")).toBe(true);
  }
});
