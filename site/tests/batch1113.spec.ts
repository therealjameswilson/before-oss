import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const record = people().find((p) => p.person_id === id);
  if (!record) throw new Error(`Missing profile ${id}`);
  return record;
}

test("Page 203 preserves every filing and saves 46 first reviews", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 203));
  expect(profiles).toHaveLength(46);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 203))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Henle's Michigan appointment is cited as earlier employment", async ({ page }) => {
  const profile = person("230b37e6-76a3-5360-aedd-dc1bc2e04bcf");
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "University of Michigan" }),
  ]));
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.locator("main")).toContainText("University of Michigan");
  await expect(page.getByRole("link", { name: "Philosophy", exact: true }).first()).toBeVisible();
});

test("Hengshoon's variant and civilian context appear without an earlier employer", async ({ page }) => {
  const profile = person("782ebc6b-1a81-5f9e-85a1-68c856978636");
  expect(profile.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "unknown", claim_confidence: "medium",
  })]);
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.locator("main")).toContainText("Harry Simon Hengshoon");
  await expect(page.locator("main")).toContainText(/departure from Burma|displaced from Burma/);
  await expect(page.getByRole("link", { name: /oral history finding aid/i }).first()).toBeVisible();
});

test("Candidates do not populate a civilian job for either same-name filing", () => {
  for (const id of [
    "4318808e-ebd2-5ab6-a26d-3bfc1eb95459", "f935b164-8085-5a88-b541-0f8e574bf29a",
    "3fbfa64b-49af-563e-9101-a95935656046",
  ]) {
    const p = person(id);
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.other_pre_oss_affiliations).toEqual([]);
  }
});
