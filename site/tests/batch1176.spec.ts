import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 266));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing page 266 entry: ${name}`);
  return p;
}

test("all 46 page 266 filings have an outcome without merging the Evelyn Larsen records", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 266))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const plain = profile("Evelyn Larsen");
  const initialized = profile("Evelyn H Larsen");
  expect(plain.person_id).not.toBe(initialized.person_id);
  expect(plain.possible_duplicate_group).toBeTruthy();
  expect(initialized.possible_duplicate_group).toBe(plain.possible_duplicate_group);
  for (const name of ["Vincent J Laperuto", "Gerald G Laplante"]) {
    expect(profile(name).research_status).toBe("conflicting_sources");
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Lanterman's firsthand account separates an immediate military posting from earlier training", async ({ page }) => {
  const p = profile("Jack V Lanterman");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Fort George G. Meade (U.S. Army)",
      relationship_type: "military_assignment", temporal_basis: "explicit_immediate" }),
  ]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Coast Artillery Corps", relationship_type: "military_assignment",
  }));
  expect(p.claims.every((c) => c.sources.length === 2)).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Fort George G. Meade (U.S. Army)", exact: true }).first()).toBeVisible();
});

test("later wartime evidence, study and occupation codes do not count as named employers", () => {
  expect(profile("Harold P Larson").identity_status).toBe("confirmed");
  expect(profile("Harold P Larson").claims).toHaveLength(0);
  expect(profile("Jerry Lapid").claims).toHaveLength(0);
  const frances = profile("Frances F Lanza");
  expect(frances.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(frances.last_civilian_pre_service).toHaveLength(0);
  expect(frances.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Bryn Mawr College", relationship_type: "student", claim_confidence: "medium",
  }));
  const lapalme = profile("Raymond Lapalme");
  expect(lapalme.last_civilian_pre_service).toHaveLength(0);
  expect(lapalme.other_pre_oss_affiliations.some((a) => a.canonical_organization)).toBe(false);
  expect(profile("George Lara").claims).toHaveLength(0);
});
