import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter(p => p.source_records.some(r => r.pdf_page === 271));

function person(name: string) {
  const p = cohort().find(candidate => candidate.display_name === name);
  if (!p) throw new Error(`Missing page 271 entry: ${name}`);
  return p;
}

test("all 46 page 271 dossiers have individual outcomes without merging duplicate names", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 271))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count >= 2 &&
    !["not_started","in_progress","candidate_found"].includes(p.research_status))).toBe(true);
  const lefler = cohort().filter(p => p.display_name === "Herbert P Lefler");
  expect(lefler).toHaveLength(2);
  expect(lefler[0].person_id).not.toBe(lefler[1].person_id);
  expect(lefler[0].possible_duplicate_group).toBeTruthy();
  expect(lefler[0].possible_duplicate_group).toBe(lefler[1].possible_duplicate_group);
  expect(lefler.map(p => p.claims.length).sort()).toEqual([0,1]);
  expect(person("Robert E Lee").claims).toHaveLength(0);
});

test("Leichter's employer and Legendre's two trips remain separate", async ({ page }) => {
  const leich = person("Otto Leichter");
  const leg = person("Gertrude Legendre");
  expect(leich.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Arbeiter-Zeitung (Vienna)", relationship_type: "employment", claim_confidence: "high",
  }));
  expect(leich.last_civilian_pre_service).toHaveLength(0);
  expect(leg.other_pre_oss_affiliations.filter(a => a.canonical_organization === "American Museum of Natural History")).toHaveLength(2);
  expect(leg.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${leich.person_id}/`);
  await expect(page.getByRole("link", { name: "Arbeiter-Zeitung (Vienna)", exact: true }).first()).toBeVisible();
});

test("Herbert Leeds's credit is a qualified possible identity, not a verified job", async ({ page }) => {
  const p = person("Herbert I Leeds");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Twentieth Century-Fox Film Corporation", relationship_type: "professional_affiliation",
    claim_confidence: "medium",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Director (film credit; possible identity)", { exact: true }).first()).toBeVisible();
});
