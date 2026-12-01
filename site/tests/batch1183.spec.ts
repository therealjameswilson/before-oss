import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 273));

function person(name: string) {
  const p = cohort().find(candidate => candidate.display_name === name);
  if (!p) throw new Error(`Missing page 273 entry: ${name}`);
  return p;
}

test("the 46 reviews preserve the separate uncorroborated originals", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 273))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count >= 1 &&
    !["not_started","in_progress","candidate_found"].includes(p.research_status))).toBe(true);
  expect(cohort().filter(p => p.research_attempt_count > 1)).toHaveLength(1);
  for (const name of ["Edward Leon","Martin Leon","Robert P Leonard","Maurice A Lepage"]) {
    const pair = cohort().filter(p => p.display_name === name);
    expect(pair).toHaveLength(2);
    expect(pair[0].person_id).not.toBe(pair[1].person_id);
    expect(pair[0].possible_duplicate_group).toBeTruthy();
    expect(pair[0].possible_duplicate_group).toBe(pair[1].possible_duplicate_group);
    if (name !== "Maurice A Lepage") {
      expect(pair.flatMap(p => p.claims)).toHaveLength(0);
    } else {
      const officer = pair.find(p => p.commissioned_officer === true);
      expect(officer?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
        canonical_organization: "398th Infantry Regiment, U.S. Army", relationship_type: "military_assignment",
      }));
      expect(officer?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
        canonical_organization: "Compagnie Générale Transatlantique", relationship_type: "employment",
      }));
      expect(pair.find(p => p !== officer)?.claims).toHaveLength(0);
    }
  }
  expect(person("William Leonardos").claims).toHaveLength(0);
});

test("Leontief’s employer citations do not assert an exclusive transfer", async ({ page }) => {
  const p = person("Wassily W Leontief");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  for (const canonical_organization of ["Harvard University","U.S. Bureau of Labor Statistics","National Bureau of Economic Research"]) {
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization, relationship_type: "employment", claim_confidence: "high",
    }));
  }
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "U.S. Bureau of Labor Statistics", exact: true }).first()).toBeVisible();
});

test("Leong remains qualified and a mining byline does not become an employer", async ({ page }) => {
  const p = person("Yausing Leong");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "National Research Project (Work Projects Administration)",
    relationship_type: "professional_affiliation", claim_confidence: "medium",
  }));
  expect(person("Bing Song Leong").other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Copper-mining report coauthor (possible identity)", { exact: true }).first()).toBeVisible();
});
