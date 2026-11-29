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

test("All 46 page 192 filings have a saved first outcome", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 192));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 192))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("A named engineering employer does not become an immediate or last civilian employer by assumption", async ({ page }) => {
  const p = person("9f807a54-8848-5a91-8091-df94a91a7b86");
  expect(p.commissioned_officer).toBe(true);
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "Bang & Olufsen", relationship_type: "employment", start_date: "1932",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Bang & Olufsen");
});

test("Volunteer and overseas teaching roles are not billed as paid jobs", async ({ page }) => {
  const handy = person("0cdaa8b1-1899-55df-909b-303edfcfb46a");
  expect(handy.other_pre_oss_affiliations.map((a) => a.relationship_type).sort()).toEqual(["student", "student", "volunteer"]);
  const bernice = person("88b8426f-4bef-5c9a-9db7-f328990a8e28");
  expect(bernice.identity_status).toBe("probable");
  expect(bernice.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "professional_affiliation", claim_confidence: "medium", organization_name_as_found: "Fenchow mission school",
  })]);
  await page.goto(`./people/${bernice.person_id}/`);
  await expect(page.locator("main")).toContainText("Fenchow");
  await expect(page.locator("main")).toContainText("who paid her");
});

test("The two Cecelia and two Palmer profiles are separate research dispositions", () => {
  const overlaps = [
    person("a784a337-5a28-52f5-86e2-b2ea833b4d2a"), person("86fb8b2a-f262-5c47-b6c9-5fd7b6dee9f2"),
    person("c0ed45e5-9a92-5192-94b0-2cdcc4b5dbb6"), person("7fcd5f0f-6bbb-5b1b-be4a-4c7c9feeb4d5"),
  ];
  expect(new Set(overlaps.map((p) => p.person_id)).size).toBe(4);
  for (const profile of overlaps) {
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.other_pre_oss_affiliations).toEqual([]);
  }
});
