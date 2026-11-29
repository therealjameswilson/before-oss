import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((p) => p.person_id === id);

test("Page 181 preserves 46 distinct first-reviewed filings", () => {
  const cohort = all().filter((p) => p.source_records.some((r) => r.pdf_page === 181));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 181))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Grell's Drake Hotel and Camp Elliott records render in distinct time categories", async ({ page }) => {
  const id = "9c48faa3-677e-5ec6-824a-02b10ef41692";
  const profile = person(id);
  expect(profile?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Drake Hotel", relationship_type: "employment",
  }));
  expect(profile?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Marine Corps", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Drake Hotel");
  await expect(page.locator("main")).toContainText("Camp Elliott");
});

test("Grelecki's campus cadet rank is not active duty; Gretes candidacy is qualified", async ({ page }) => {
  const id = "4c0d9525-9727-5872-99f7-d4518b9418ea";
  const profile = person(id);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Maryland", relationship_type: "student" }),
    expect.objectContaining({ role_title: "cadet lieutenant colonel", relationship_type: "student", claim_confidence: "medium" }),
  ]));
  expect(person("2f760ac1-6ea2-569a-be2b-b516cd0b2216")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Johns Hopkins University", relationship_type: "student", claim_confidence: "medium",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("cadet lieutenant colonel");
});

test("Shared identifiers and the unverified French dossier lead do not create public affiliations", () => {
  const grider = person("cc79e4cd-ff0a-5f3a-87d8-584f58b0ec3c");
  expect(grider?.research_status).toBe("conflicting_sources");
  expect(grider?.other_pre_oss_affiliations).toEqual([]);
  expect(person("e1c4e3ff-b542-5d7c-905b-4a4b139e7371")?.other_pre_oss_affiliations).toEqual([]);
  expect(person("662007d2-ddcc-51e4-a62e-2fabc2e49cdc")?.other_pre_oss_affiliations).toEqual([]);
  expect(person("576b1142-26d2-5e61-bac8-dde6c3378b43")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", claim_confidence: "medium",
  }));
});
