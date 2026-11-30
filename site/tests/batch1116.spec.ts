import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const profile = (id: string) => {
  const hit = people().find((p) => p.person_id === id);
  if (!hit) throw new Error(`Missing profile ${id}`);
  return hit;
};
const earlier = (p: PersonProfile) => {
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([]);
  return p.other_pre_oss_affiliations;
};

test("all 46 page 206 profiles have first reviews and preserve their printed lines", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 206));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 206))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("earlier named employment is cited; academic affiliation does not merge two filings", async ({ page }) => {
  const henry = profile("c5a7ee7f-3ee3-5b1a-abf8-e955812c3e3e");
  const heinrich = profile("700e0c5d-49ba-53ee-aad4-3d15dd54afdf");
  const heyl = profile("51c4554f-b49c-56d2-b2b7-8217ce64285a");
  expect(henry.possible_duplicate_group).toBeTruthy();
  expect(henry.possible_duplicate_group).toBe(heinrich.possible_duplicate_group);
  expect(earlier(heinrich).every((a) => a.relationship_type !== "employment")).toBe(true);
  expect(earlier(henry)).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Minnesota", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Fletcher School of Law and Diplomacy", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "professional_affiliation" }),
  ]));
  expect(earlier(heyl)).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "National Broadcasting Company", relationship_type: "employment" }),
  ]));
  await page.goto(`./people/${heyl.person_id}/`);
  await expect(page.getByRole("link", { name: "NBC Transmitter, 1939 staff notices" }).first()).toBeVisible();
});

test("held codes and plausible namesakes do not produce speculative jobs or schools", async ({ page }) => {
  const hessel = profile("7b7dc79f-d2b8-538f-9247-26a94035f9f9");
  for (const id of [hessel.person_id, "a724b947-3ba0-509d-87a8-76723088b269", "6ecb87d8-8643-5a03-ad10-6884882254aa",
    "0f0b45bb-4e73-5778-9c51-5fa5cd4f1837"]) {
    expect(earlier(profile(id))).toEqual([]);
  }
  await page.goto(`./people/${hessel.person_id}/`);
  await expect(page.locator("main")).toContainText(/no reliable pre-OSS employer/i);
});

test("the dated Army records do not imply transfers directly into OSS", async ({ page }) => {
  const hiatt = profile("0b3102f6-da7b-56a5-81b8-e7b588f4d745");
  const hickerson = profile("4960091e-0cea-521a-a517-d99f1a94cbd8");
  expect(earlier(hiatt)).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", temporal_basis: "documented_prewar" }),
  ]));
  expect(hickerson.commissioned_officer).toBe(true);
  expect(earlier(hickerson)).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  await page.goto(`./people/${hickerson.person_id}/`);
  await expect(page.getByRole("link", { name: "General Orders No. 30, 17th Airborne Division" }).first()).toBeVisible();
});
