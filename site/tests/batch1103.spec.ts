import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function person(id: string) {
  const found = people().find((p) => p.person_id === id);
  if (!found) throw new Error(`Missing profile ${id}`);
  return found;
}

test("All 46 page 193 filings have a saved first review", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 193));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 193))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Happersberger's named civilian employer is not an immediate OSS affiliation", async ({ page }) => {
  const p = person("9501b71c-33dc-53e5-ae6d-2df7df520f2e");
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Vonnegut Hardware Company (Von Duprin Division)",
    organization_name_as_found: "Von Duprin Division of Vannegut Hardware Company",
    relationship_type: "employment", start_date: "1936-07",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Vonnegut Hardware Company");
});

test("Hardinger's student roles are not employment", () => {
  const p = person("c4fb6233-73f2-5c2e-b3c3-9be220813ac0");
  expect(p.other_pre_oss_affiliations.filter((a) => a.organization_name_as_found).map((a) => (
    [a.organization_name_as_found, a.relationship_type]
  )).sort()).toEqual([["University of Iowa", "student"], ["University of Pittsburgh", "student"]]);
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
});

test("Unpublished employer leads do not leak through identity notes, citations, or the rendered profile", async ({ page }) => {
  const hara = person("3bf85e19-6d7b-5826-8ac9-bf728d1091c2");
  expect(hara.claims.map((c) => c.claim_type)).toEqual(["occupation"]);
  expect(hara.other_pre_oss_affiliations).toEqual([]);
  expect(JSON.stringify(hara)).not.toContain("Radio Engineering Laboratories");
  const harding = person("ba5599eb-439a-5efc-aabf-fd2062738efb");
  expect(JSON.stringify(harding)).not.toMatch(/Norton Company|Reconstruction Finance Corporation/);
  await page.goto(`./people/${hara.person_id}/`);
  await expect(page.locator("main")).toContainText("radio repair");
  await expect(page.locator("main")).not.toContainText("Radio Engineering Laboratories");
});

test("A suggested name reversal and duplicate clusters do not merge profiles", () => {
  const amory = person("0a6f4254-2420-5b9f-87db-409be37bad58");
  expect(amory.name_variants).toContain("Harcourt Amory, Jr.");
  expect(amory.identity_status).toBe("probable");
  expect(amory.other_pre_oss_affiliations).toEqual([]);
  const edwards = [person("442a21a3-4eed-59de-8da4-34b9343c3315"), person("0fbb99b4-0383-5c13-89a0-91651d7e9876")];
  expect(edwards.map((p) => p.commissioned_officer)).toEqual([null, true]);
  expect(edwards.every((p) => p.research_status === "needs_identity_review")).toBe(true);
});
