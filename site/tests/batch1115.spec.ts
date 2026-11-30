import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const p = people().find((candidate) => candidate.person_id === id);
  if (!p) throw new Error(`Missing profile ${id}`);
  return p;
}

test("All 46 page 205 filings have distinct profiles with saved first reviews", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 205));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 205))).toHaveLength(46);
  expect(cohort.every((p) => p.research_status !== "not_started" && p.research_attempt_count > 0)).toBe(true);
});

test("Herder's branch and Hershkovitz's assistantship preserve the historical distinctions", async ({ page }) => {
  const herder = person("fe43c2d9-d3b5-57b9-bb79-8fb4a25ad45c");
  expect(herder.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment" }),
  ]));
  expect(herder.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${herder.person_id}/`);
  await expect(page.locator("main")).toContainText(/assigned unit not established/i);
  const hersh = person("1a6d70a4-ac15-5227-9419-dd6757c25743");
  expect(hersh.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Michigan Museum of Zoology", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Smithsonian Institution", relationship_type: "professional_affiliation" }),
  ]));
  expect(hersh.last_civilian_pre_service).toEqual([]);
});

test("Hermanns's reported employment is qualified and Harvard is only a forum appearance", async ({ page }) => {
  const p = person("dc93bea7-f62f-5ab4-9017-5150125cea08");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", claim_confidence: "medium" }),
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "professional_affiliation", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Noted Guests Will Address Forum Today" }).first()).toBeVisible();
});

test("The separate Herron filings and Heslip's index note do not invent earlier jobs", async ({ page }) => {
  for (const id of ["6642bd41-df05-53c3-bed3-2bf0f3fd5d36", "a9fd6e5e-b717-54ae-94fc-e4c9b92e340d", "f9d38086-f5aa-53c6-b4aa-d579d616a5ee"]) {
    const p = person(id);
    expect(p.other_pre_oss_affiliations).toEqual([]);
    expect(p.immediate_pre_oss_affiliations).toEqual([]);
    expect(p.last_civilian_pre_service).toEqual([]);
  }
  await page.goto("./people/f9d38086-f5aa-53c6-b4aa-d579d616a5ee/");
  await expect(page.locator("main")).toContainText("British A");
});
