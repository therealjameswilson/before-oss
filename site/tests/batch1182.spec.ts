import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter(p => p.source_records.some(r => r.pdf_page === 272));

function person(name: string) {
  const p = cohort().find(candidate => candidate.display_name === name);
  if (!p) throw new Error(`Missing page 272 entry: ${name}`);
  return p;
}

test("page 272 reviews every original row without transferring look-alike histories", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 272))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count === 1 &&
    !["not_started","in_progress","candidate_found"].includes(p.research_status))).toBe(true);
  const lem = person("Roland F Lemay");
  const len = person("Roland F Lenay");
  expect(lem.possible_duplicate_group).toBeTruthy();
  expect(lem.possible_duplicate_group).toBe(len.possible_duplicate_group);
  expect(lem.person_id).not.toBe(len.person_id);
  expect(lem.claims).toHaveLength(1);
  expect(len.claims).toHaveLength(0);
  for (const name of ["Thomas Leiter","Anthony B Lenna","Thomas C Lennon","William L Lemons","Milton Lemacks"]) {
    expect(person(name).claims).toHaveLength(0);
  }
});

test("the Royal Italian Navy is earlier military service, not an OSS transfer or a named employer", async ({ page }) => {
  const p = person("Dario Lelli");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Royal Italian Navy", relationship_type: "military_assignment", claim_confidence: "high",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Dario Lelli", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Royal Italian Navy", exact: true }).first()).toBeVisible();
});

test("the original truncated name and claimed occupation remain separate from institutions", async ({ page }) => {
  const p = person("Paul Leisten-Schnei");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Lawyer", relationship_type: "unknown", claim_confidence: "high",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Free French Forces", relationship_type: "military_assignment", claim_confidence: "medium",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Leisten-Schnei, Paul; Paul Leistenschneider", { exact: true })).toBeVisible();
});
