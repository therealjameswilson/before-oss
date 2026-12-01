import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter(p => p.source_records.some(r => r.pdf_page === 269));

function profile(name: string) {
  const p = cohort().find(candidate => candidate.display_name === name);
  if (!p) throw new Error(`Missing p. 269 entry: ${name}`);
  return p;
}

test("all 46 rows have accessibly preserved dossiers and recorded outcomes", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 269))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0 &&
    !["not_started","in_progress","candidate_found"].includes(p.research_status))).toBe(true);
  const lawton = profile("John G Lawton");
  const lax = profile("Oscar J Lax");
  expect(lawton.person_id).not.toBe(lax.person_id);
  for (const p of [lawton,lax,profile("Julius Leblanc"),profile("Eleanor B Leacock"),
    profile("Nannie B Layfield"),profile("Albert Lebail")]) {
    expect(p.claims).toHaveLength(0);
  }
  expect(profile("Julius Leblanc").research_status).toBe("conflicting_sources");
});

test("teaching, editing and the military predecessor are correctly labeled on direct profiles", async ({ page }) => {
  const leary = profile("Lewis Leary");
  expect(leary.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(leary.last_civilian_pre_service).toHaveLength(0);
  expect(leary.other_pre_oss_affiliations.map(a => [a.canonical_organization,a.relationship_type]).sort()).toEqual([
    ["American University of Beirut","employment"],
    ["Tequesta (journal)","professional_affiliation"],
    ["University of Miami","employment"],
  ]);
  const jacques = profile("Jacques L Lebaigue");
  expect(jacques.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army Coast Artillery Corps", relationship_type: "military_assignment",
  })]);
  expect(jacques.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${leary.person_id}/`);
  await expect(page.getByRole("link", { name: "University of Miami", exact: true }).first()).toBeVisible();
});

test("auxiliary and coded civilian work remain qualified; no employer is invented", async ({ page }) => {
  const p = profile("Hazel P Leab");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.claims).toHaveLength(2);
  expect(p.claims.every(c => c.claim_confidence === "medium")).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Secretary (civilian occupational category)", { exact: true }).first()).toBeVisible();
});
