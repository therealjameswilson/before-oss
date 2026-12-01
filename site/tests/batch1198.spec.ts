import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 150));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("every original persists and namesakes do not receive borrowed work", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 150))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0)).toBe(true);
  expect(cohort().every(p => !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const n of ["Anne Forbes", "Donald Georg Forbes", "James A Ford"]) {
    expect(named(n).claims).toHaveLength(0);
    expect(named(n).archival_file.review_priority).not.toBe("unassessed");
  }
  const foley = named("Ferard F.X. Foley");
  expect(foley.research_status).toBe("conflicting_sources");
  expect(foley.claims).toHaveLength(0);
});

test("earlier study and qualified officer training do not imply jobs or transfers", async ({ page }) => {
  const forbes = named("Ian Forbes Jr.");
  expect(forbes.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Maryland", relationship_type: "student",
    end_date: "1941-06-07", employer_name_status: null,
  }));
  for (const name of ["Richard E Foltz", "Odilon J Fontaine"]) {
    const candidate = named(name);
    expect(candidate.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(candidate.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: "military_assignment", publication_status: "publish_qualified",
      temporal_basis: "temporal_relation_uncertain",
    }));
  }
  await page.goto(`./people/${forbes.person_id}/`);
  await expect(page.getByRole("link", { name: "University of Maryland", exact: true }).first()).toBeVisible();
});

test("the Wisconsin appointment is qualified and the Shell lead does not become a job", async ({ page }) => {
  const fong = named("Tze Ching Fong");
  expect(fong.identity_status).toBe("probable");
  expect(fong.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(fong.last_civilian_pre_service).toHaveLength(0);
  expect(fong.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Wisconsin", relationship_type: "employment",
    claim_confidence: "medium", publication_status: "publish_qualified",
  }));
  expect(fong.other_pre_oss_affiliations.every(a => !a.organization_name_as_found?.includes("Shell"))).toBe(true);
  await page.goto(`./people/${fong.person_id}/`);
  await expect(page.getByRole("heading", { name: "Tze Ching Fong", exact: true, level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "University of Wisconsin", exact: true }).first()).toBeVisible();
});
