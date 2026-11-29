import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((profile) => profile.person_id === id);

test("Page 185 keeps all 46 separately reviewed filings", () => {
  const cohort = all().filter((p) => p.source_records.some((r) => r.pdf_page === 185));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 185))).toHaveLength(46);
  expect(cohort.some((p) => ["not_started", "in_progress"].includes(p.research_status))).toBe(false);
});

test("Gurfein's last civilian prosecution office is not marked as an immediate OSS transfer", async ({ page }) => {
  const id = "18d298b1-5163-5e27-8ee6-c2a9f30f570f";
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(id)?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    relationship_type: "employment", canonical_organization: "New York County District Attorney's Office", end_date: "1942",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("assistant district attorney");
  await expect(page.getByRole("link", { name: /Gurfein, Murray Irwin/i }).first()).toBeVisible();
});

test("Guillebaud's French Army and Algiers assignments are cited as military", async ({ page }) => {
  const id = "515720dc-a686-5eaf-b438-46e9879a155e";
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", canonical_organization: "BCRA (Algiers)", start_date: "1943-10-20",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("BCRA (Algiers)");
  await expect(page.getByRole("link", { name: /Fonds André Guillebaud/i }).first()).toBeVisible();
});

test("Conflicting names, same-name leads and late entries do not become earlier jobs", () => {
  for (const id of ["381a4ad6-28b6-50ea-981b-8557de1fa54f", "67a1a282-7425-5994-b333-4decf44fbd25"]) {
    expect(person(id)?.research_status).toBe("conflicting_sources");
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
  for (const id of ["a68f4026-bdac-5a87-819e-bf98d3ae9c20", "1abc0ce2-0d69-578d-a5ad-bde9eb3a0558", "8395064d-4ae7-5841-834e-d3d2da736d74",
    "a1c3255f-a273-57d4-b9ce-22ef2f6a1435", "2315d2a8-d661-51f1-8e34-6a101d709491"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});
