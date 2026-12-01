import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter(p => p.source_records.some(r => r.pdf_page === 270));

function person(name: string) {
  const p = profiles().find(candidate => candidate.display_name === name);
  if (!p) throw new Error(`Missing indexed entry: ${name}`);
  return p;
}

test("all 46 original page 270 rows have individual outcomes and linked direct dossiers", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 270))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0 &&
    !["not_started","in_progress","candidate_found"].includes(p.research_status))).toBe(true);
  const lecalvez = person("Louis A Lecalvez");
  const legalvez = person("Louis A Legalvez");
  expect(lecalvez.person_id).not.toBe(legalvez.person_id);
  expect(lecalvez.possible_duplicate_group).toBeTruthy();
  expect(lecalvez.possible_duplicate_group).toBe(legalvez.possible_duplicate_group);
  expect(person("Jack D Lee").research_status).toBe("conflicting_sources");
  for (const name of ["Jack D Lee","Frank C Lee","Frank M Lee","Raymond G Leddy","Jacques E Ledure","Derek A Lee"]) {
    expect(person(name).claims).toHaveLength(0);
  }
});

test("Duncan Lee's law firm, relief role and tentative government pathway are distinct", async ({ page }) => {
  const p = person("Duncan C Lee");
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Donovan, Leisure, Newton and Lumbard",
    relationship_type: "employment", claim_confidence: "confirmed",
  })]);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Office of the Coordinator of Information",
    relationship_type: "government_assignment", claim_confidence: "medium",
  })]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Russian War Relief", relationship_type: "professional_affiliation",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Donovan, Leisure, Newton and Lumbard", exact: true }).first()).toBeVisible();
});

test("the Guard candidate is visibly qualified and is not a verified employer", async ({ page }) => {
  const p = person("Nelson A Lecklikner");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", claim_confidence: "medium",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("National Guard member (qualified match)", { exact: true }).first()).toBeVisible();
});
