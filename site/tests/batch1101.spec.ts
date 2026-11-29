import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = people().find((entry) => entry.person_id === id);
  if (!profile) throw new Error(`Missing person ${id}`);
  return profile;
}

test("All 46 page 191 filings appear with a saved first outcome", () => {
  const cohort = people().filter((entry) => entry.source_records.some((row) => row.pdf_page === 191));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 191))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hamlisch's education and dated Army entry are not a final civilian job", async ({ page }) => {
  const p = person("2b7e7e08-81d5-522d-8053-3b63b00784c7");
  expect(p.identity_status).toBe("confirmed");
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "student", organization_name_as_found: "Czech Polytechnic Institute at Brunn" }),
    expect.objectContaining({ relationship_type: "military_assignment", organization_name_as_found: "AUS", claim_confidence: "medium" }),
  ]));
  expect(p.other_pre_oss_affiliations).toHaveLength(2);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Czech Polytechnic Institute at Brunn");
  await expect(page.locator("main")).toContainText("Fort Snelling");
});

test("The Hammand and Hammond filings stay separate and the station code is not an oil employer", () => {
  const hammand = person("d92f2fac-0a50-5fed-8c19-bc52dd1268b1");
  const hammond = person("b60a5ded-88b8-5a36-afbe-9287a595d639");
  expect(hammand.other_pre_oss_affiliations).toEqual([]);
  expect(hammond.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "unknown", role_title: "filling station or parking lot attendant",
    organization_id: null,
  })]);
  expect(hammond.last_civilian_pre_service).toEqual([]);
});
