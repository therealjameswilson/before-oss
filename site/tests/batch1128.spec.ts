import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const match = profiles().find((p) => p.person_id === id);
  if (!match) throw new Error(`Missing profile ${id}`);
  return match;
}

test("all 46 printed page 218 rows have saved first reviews", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 218));
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 218))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("John Howley uses the period law firm and keeps the immediate assignment separate", async ({ page }) => {
  const howley = person("f172fa49-93eb-5a03-bd3e-d973403a4a89");
  expect(howley.immediate_pre_oss_affiliations).toEqual([]);
  expect(howley.last_civilian_pre_service).toEqual([
    expect.objectContaining({ organization_name_as_found: "Donovan, Leisure, Newton & Lumbard", relationship_type: "employment" }),
  ]);
  await page.goto(`./people/${howley.person_id}/`);
  await expect(page.getByRole("link", { name: "Donovan, Leisure, Newton and Lumbard", exact: true })).toBeVisible();
  await expect(page.getByText("Name in source: Donovan, Leisure, Newton & Lumbard", { exact: true })).toBeVisible();
});

test("Quincy Howe's parallel jobs and the separate Howland pathway remain distinct", () => {
  const quincy = person("f6803f1f-c339-5eed-8df5-b92f45f45fc7");
  expect(quincy.immediate_pre_oss_affiliations).toEqual([]);
  expect(quincy.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "WQXR", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "Simon & Schuster", relationship_type: "employment" }),
  ]));
  const weston = person("d6fc8cd7-1dec-5892-add2-4f8d1423b787");
  expect(weston.other_pre_oss_affiliations.map((a) => a.relationship_type).sort()).toEqual(["military_assignment", "student"]);
  expect(weston.last_civilian_pre_service).toEqual([]);
});

test("the Army student code is cited to the 1942 amendment without naming a school", () => {
  const student = person("e7436a42-8223-5bb4-a5a4-89d09130d176");
  expect(student.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "student", organization_id: null, claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  })]);
  expect(student.claims.some((c) => c.sources.some((s) => s.locator_override?.includes("Aug. 28, 1942")))).toBe(true);
  const older = person("3458c766-2fe7-56be-b959-0cf648dd556f");
  expect(older.claims.some((c) => c.sources.some((s) => s.locator_override?.includes("Aug. 28, 1942")))).toBe(true);
  expect(older.claims.some((c) => c.evidence_paraphrase.includes("May 1943 instruction"))).toBe(false);
});
