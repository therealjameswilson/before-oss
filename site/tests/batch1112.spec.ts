import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const value = people().find((p) => p.person_id === id);
  if (!value) throw new Error(`Missing profile ${id}`);
  return value;
}

test("Page 202 preserves every filing and has 46 saved first reviews", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 202));
  expect(profiles).toHaveLength(46);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 202))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hekking's verified employer and qualified ministry are separate", async ({ page }) => {
  const profile = person("256c15a9-670b-51fa-942c-c250ef4fa952");
  const expected = [
    expect.objectContaining({ relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ relationship_type: "government_assignment", claim_confidence: "medium" }),
  ];
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining(expected));
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.locator("main")).toContainText(/Manufactures de l.État/);
  await expect(page.getByRole("link", { name: "Vie de la Société" }).first()).toBeVisible();
});

test("Named earlier jobs and yearbook education stay distinct", async ({ page }) => {
  const profile = person("0e78dcb2-03ce-5251-8375-0653afc5cf5b");
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "Villa Heights Shoe Shop" }),
  ]));
  expect(profile.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.locator("main")).toContainText("Villa Heights Shoe Shop");
  const helde = person("bac0e9f1-8ba6-55a9-862e-9b18f983f05b");
  expect(helde.other_pre_oss_affiliations).toEqual([expect.objectContaining({ relationship_type: "student" })]);
  const helliwell = person("b8660c7a-489f-5f68-a29f-2d1efddefe3b");
  expect(helliwell.other_pre_oss_affiliations.some((a) => a.relationship_type === "employment")).toBe(false);
});

test("Heller and Hemming identity evidence does not copy prior claims across filings", () => {
  for (const id of ["8eb09da9-e2c3-5f40-889a-dec9bdefa9aa", "6c6db29d-b3cf-51c9-b3f6-63bee36b3b03"]) {
    expect(person(id).research_status).toBe("needs_identity_review");
    expect(person(id).other_pre_oss_affiliations).toEqual([]);
  }
  const sailor = person("8c3fb389-69d9-548d-9afe-3657d2a73a1a");
  expect(sailor.other_pre_oss_affiliations).toEqual([]);
  expect(sailor.immediate_pre_oss_affiliations).toEqual([]);
});
