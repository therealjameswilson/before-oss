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

test("Page 199 retains 46 filings and 46 profiles with first dispositions", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 199));
  expect(profiles).toHaveLength(46);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 199))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Haycox has one documented direct transfer, with no prior employer inferred", async ({ page }) => {
  const p = person("47589e8e-da6e-5ded-aa76-6e3daa8f0a0d");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", canonical_organization: "U.S. Fifth Army Headquarters",
  })]);
  expect(p.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: /personnel examination board minutes/ }).first()).toBeVisible();
  await expect(page.locator("main")).not.toContainText("steel mill");
});

test("Hayashi's pastorate and Hayes's Allied assignment are not U.S. appointments", async ({ page }) => {
  const hayashi = person("df88bc48-b19b-57fc-b2d0-52bb4b0c33ad");
  const hayes = person("770be726-efca-554a-b457-29a6db11d52e");
  for (const p of [hayashi, hayes]) {
    expect(p.immediate_pre_oss_affiliations).toEqual([]);
    expect(p.last_civilian_pre_service).toEqual([]);
  }
  expect(hayashi.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "professional_affiliation", canonical_organization: "Japanese Methodist Church (Portland)",
  })]);
  expect(hayes.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", canonical_organization: "Special Operations Executive, Section F",
  })]);
  await page.goto(`./people/${hayashi.person_id}/`);
  await expect(page.getByRole("link", { name: /Scrapbook page of newspaper clippings/ }).first()).toBeVisible();
});

test("A protected-field name conflict and a clipped name do not become employment", () => {
  const kroner = person("7bb64cca-b13c-5795-a5fb-60692c1a6bbc");
  const hayden = person("39b8691f-a2e4-53f5-b7c9-c21cc80f4a26");
  expect(kroner.research_status).toBe("conflicting_sources");
  expect(hayden.research_status).toBe("needs_identity_review");
  for (const p of [kroner, hayden]) {
    expect(p.other_pre_oss_affiliations).toEqual([]);
    expect(p.immediate_pre_oss_affiliations).toEqual([]);
    expect(p.last_civilian_pre_service).toEqual([]);
  }
});
