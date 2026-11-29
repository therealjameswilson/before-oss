import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((p) => p.person_id === id);

test("Page 182 preserves all 46 printed people with saved outcomes", () => {
  const cohort = all().filter((p) => p.source_records.some((r) => r.pdf_page === 182));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 182))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Wanamaker’s and the immediate Army affiliation render in separate categories", async ({ page }) => {
  const id = "c078cbaf-f081-5a69-bba4-b0eb6ea6ef8b";
  const profile = person(id);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "employment", role_title: "salesperson", claim_confidence: "confirmed" }));
  expect(profile?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment" }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Wanamaker’s");
  await expect(page.locator("main")).toContainText("commissioned Army officer");
});

test("Earlier employment remains separate from evidence of a corporate role or Army service", () => {
  const griffis = person("81e799d3-c585-523c-b577-2f9c04ea17a3");
  expect(griffis?.immediate_pre_oss_affiliations).toEqual([]);
  expect(griffis?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Hemphill, Noyes & Co.", relationship_type: "self_employment" }),
    expect.objectContaining({ canonical_organization: "Paramount Pictures", relationship_type: "professional_affiliation" }),
  ]));
  const griswold = person("bd3e84ff-a924-540e-8b3b-72ae20989791");
  expect(griswold?.last_civilian_pre_service).toEqual([]);
  expect(griswold?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ canonical_organization: "Little and Russell", relationship_type: "employment" }));
  expect(griswold?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "medium" }));
});

test("Aliases, postwar entries, and two separately filed James Grimes records stay bounded", () => {
  for (const id of ["c0e4cbc2-da92-52d0-bbfd-bdee542f8907", "7f6ef1bb-3719-5154-9adb-16614f2d5a16", "16391e18-0198-55de-8bba-311f0c7d1533"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
  expect(person("7d1fd082-cb2d-5b5f-b7b8-5947670016fb")?.research_status).toBe("needs_identity_review");
  expect(person("c53c188d-78aa-586e-988b-e69712309423")?.research_status).toBe("needs_identity_review");
  expect(person("fae94705-43d9-5e0b-8567-70e624282604")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "motorman on street, subway, or elevated railways", relationship_type: "unknown", claim_confidence: "medium",
  }));
});
