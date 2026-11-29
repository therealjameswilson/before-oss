import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((p) => p.person_id === id);

test("Page 180 preserves 46 distinct first-reviewed entries", () => {
  const cohort = all().filter((p) => p.source_records.some((r) => r.pdf_page === 180));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 180))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Greenawalt's schooling and government work are separate from his unnamed school job", async ({ page }) => {
  const id = "c3b7ea70-32bc-597d-95e1-fb0746e3bc28";
  const profile = person(id);
  expect(profile?.source_records[0]?.indexed_last_name).toBe("Greenwalt");
  expect(profile?.name_variants).toContain("Norman Earl Greenawalt");
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Office of the Coordinator of Information", relationship_type: "government_assignment",
  }));
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Clark University", relationship_type: "student",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("high school principal and geography teacher");
  await expect(page.locator('main a[href*="9c3c7c48-340d-4b36"]').first()).toBeVisible();
});

test("The Dawn is an editorial credit, not a last civilian employer", () => {
  const profile = person("8615fe7e-46ad-5f72-a609-386f021a988d");
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "The Dawn (Santa Barbara)", role_title: "assistant editor", relationship_type: "professional_affiliation",
  }));
});

test("A post-OSS entry and unresolved interview leads do not leak into public affiliations", () => {
  for (const id of [
    "81a5074b-ec0a-501d-9f48-caa3175e7a4b", "a252baea-5e18-5aa9-9c0d-f49435907028",
    "fc6c04c8-8aeb-551b-86e3-129946288f97", "ee252dba-5dee-5c90-8d86-5be34998e4f3",
  ]) expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  expect(person("c1790a3b-56f5-5614-98ab-6eea1a690342")?.source_records[0]?.notes_as_indexed).toBe("Corsican");
  expect(person("cf26a673-f678-59e1-ae36-f23e34dbef6c")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "automobile manufacturing, not elsewhere classified", relationship_type: "unknown", claim_confidence: "medium",
  }));
});
