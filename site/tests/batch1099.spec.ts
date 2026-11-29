import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const people = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const match = people().find((p) => p.person_id === id);
  if (!match) throw new Error("Expected person missing from release: " + id);
  return match;
};

test("Page 189 retains all 46 filings with saved research dispositions", () => {
  const cohort = people().filter((p) => p.source_records.some((row) => row.pdf_page === 189));
  expect(cohort).toHaveLength(46);
  const rows = cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 189));
  expect(rows).toHaveLength(46);
  expect(cohort.some((p) => ["not_started", "in_progress"].includes(p.research_status))).toBe(false);
});

test("New documented employers remain distinct from government assignment and education", async ({ page }) => {
  const employers = {
    "851ac489-7f13-558e-b2a7-7b4b85aa39bd": "WGAR",
    "7eb52325-654b-5907-9e1b-7d8b5e31f789": "University of Oklahoma",
    "aa9874e7-2893-5507-9bd2-c12a28a32e83": "Wesleyan University",
    "34586742-925d-5608-8b73-331132524656": "Securities and Exchange Commission",
  };
  for (const [id, employer] of Object.entries(employers)) {
    expect(person(id).other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      organization_name_as_found: employer,
      relationship_type: "employment",
    }));
    expect(person(id).last_civilian_pre_service).toEqual([]);
  }
  const maurice = person("7eb52325-654b-5907-9e1b-7d8b5e31f789");
  expect(maurice.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "government_assignment" }));
  const samuel = person("62c510fd-c5ac-593d-b542-10cc04e892a4");
  expect(samuel.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "City College of New York", relationship_type: "student",
  }));
  await page.goto("./people/aa9874e7-2893-5507-9bd2-c12a28a32e83/");
  await expect(page.locator("main")).toContainText("Wesleyan University");
});

test("An Army occupation appears as qualified evidence only", async ({ page }) => {
  const id = "78bbaede-6635-5357-bdcb-76ed6642018b";
  const hall = person(id);
  expect(hall.research_status).toBe("occupation_only_found");
  expect(hall.immediate_pre_oss_affiliations).toEqual([]);
  expect(hall.last_civilian_pre_service).toEqual([]);
  expect(hall.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "telegraph operator", claim_confidence: "medium",
  }));
  await page.goto("./people/" + id + "/");
  await expect(page.locator("main")).toContainText("telegraph operator");
});

test("Disputed and unmapped records do not inherit occupations", async ({ page }) => {
  const ids = [
    "ba7c6584-eed5-5e50-8e30-4969fc9f5295",
    "974c189c-8b46-5920-b654-f0f91d3b72cb",
    "7c14e6eb-40a8-5e3c-9477-726ccb8163db",
    "74f67d89-b79b-5913-a272-354881396f2a",
  ];
  for (const id of ids) {
    expect(person(id).other_pre_oss_affiliations).toEqual([]);
  }
  await page.goto("./people/" + ids[2] + "/");
  await expect(page.locator("main")).toContainText("Holloran");
});
