import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((profile) => profile.person_id === id);

test("Page 188 preserves 46 individually reviewed source filings", () => {
  const cohort = all().filter((p) => p.source_records.some((row) => row.pdf_page === 188));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 188))).toHaveLength(46);
  expect(cohort.some((p) => ["not_started", "in_progress"].includes(p.research_status))).toBe(false);
});

test("Ritchie’s corrected name and original index order remain recoverable", async ({ page }) => {
  const id = "36683cd0-4281-50e9-8073-68c03d1ed5cd";
  expect(person(id)?.display_name).toBe("Haiden Ritchie");
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "Dartmouth College", relationship_type: "student" }));
  await page.goto("./people/" + id + "/");
  await expect(page.getByRole("heading", { name: "Haiden Ritchie", exact: true })).toBeVisible();
  await expect(page.locator("main")).toContainText("Ritchie Haiden");
});

test("Haig’s station affiliation and Hales’s Army assignment are not employers", async ({ page }) => {
  const haig = "69c4189e-d1a6-56aa-b43f-72a3557b6a44";
  const hales = "8a9938e3-9df4-56b1-88c8-76d9f6566681";
  expect(person(haig)?.last_civilian_pre_service).toEqual([]);
  expect(person(haig)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "WICC", relationship_type: "professional_affiliation" }));
  expect(person(hales)?.last_civilian_pre_service).toEqual([]);
  expect(person(hales)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ organization_name_as_found: "United States Army", relationship_type: "military_assignment" }));
  await page.goto("./people/" + hales + "/");
  await expect(page.getByRole("link", { name: "Delbert Ray Hales", exact: true }).first()).toBeVisible();
});
