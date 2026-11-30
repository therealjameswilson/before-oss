import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const found = profiles().find((profile) => profile.person_id === id);
  if (!found) throw new Error(`Missing profile ${id}`);
  return found;
};

test("all 46 page 212 lines retain a saved first review", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 212));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 212))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Holladay's mission evidence stays separate from Holliday and from paid employment", async ({ page }) => {
  const holladay = person("ce9f4188-5604-552f-86fa-a0312086503b");
  const holliday = person("bf61dd2a-d849-5a02-9de7-f62950d8b7b3");
  expect(holladay.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({relationship_type: "professional_affiliation", start_date: "1933-12"}),
  ]);
  expect(holladay.last_civilian_pre_service).toEqual([]);
  expect(holladay.immediate_pre_oss_affiliations).toEqual([]);
  expect(holliday.other_pre_oss_affiliations).toEqual([]);
  expect(holliday.research_status).toBe("needs_identity_review");
  await page.goto(`./people/${holladay.person_id}/`);
  await expect(page.getByRole("link", {name: "The Oregon Statesman, December 2, 1933", exact: true}).first()).toBeVisible();
});

test("earlier government and college posts are not an asserted direct OSS transfer", () => {
  const holden = person("c148cb33-28e8-5a02-913f-059f7f17459c");
  expect(holden.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({relationship_type: "government_assignment", canonical_organization: "Office of Price Administration"}),
    expect.objectContaining({relationship_type: "government_assignment", canonical_organization: "U.S. Office of Production Management"}),
  ]));
  const holborn = person("019dcb77-a488-51ad-9ada-6b6380314129");
  expect(holborn.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({relationship_type: "employment", canonical_organization: "Wellesley College"}),
  ]));
  for (const profile of [holden, holborn]) expect(profile.immediate_pre_oss_affiliations).toEqual([]);
});

test("Army student observation, Holden identity collision and Holberg award do not inherit employers", () => {
  const student = person("bab1a96f-115c-5424-b370-a2b046f69fc2");
  expect(student.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({relationship_type: "student", organization_id: null}),
  ]);
  const ids = ["f3d55bab-cc0c-5357-bda9-41211db2922d", "d4864c73-170b-5b90-918a-7407ed07175e",
    "024da398-830b-5723-b0f2-c424af6ac425"];
  for (const id of ids) expect(person(id).other_pre_oss_affiliations).toEqual([]);
});
