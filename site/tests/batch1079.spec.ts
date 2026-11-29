import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 page 169 rows are independently represented and have a recorded outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 169));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 169))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("The named civilian publisher is shown as an earlier employer", async ({ page }) => {
  const id = "38dc4c62-0386-5420-992b-5727ff444e80";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", role_title: "publisher", organization_name_as_found: "Friday Magazine",
  }));
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Friday Magazine");
});

test("Gilpatric's agency was a government predecessor, not a verified civilian employer", async ({ page }) => {
  const id = "073fa6b3-b446-5a30-82c1-0bd24da660d9";
  expect(person(id)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment", organization_name_as_found: "Board of Economic Warfare",
  }));
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Board of Economic Warfare");
});

test("Gillerman's education and Gilette's volunteer service are not employers", async ({ page }) => {
  const gil = "f896b0e9-de79-560b-8ebf-b7b99cf59bb6";
  for (const [id, relation, name] of [
    [gil, "volunteer", "American Volunteer Ambulance Corps"],
    ["8aa77072-400e-58d3-b9bd-61de97c3595a", "student", "Wellesley College"],
  ]) {
    expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: relation, organization_name_as_found: name,
    }));
    expect(person(id)?.last_civilian_pre_service).toEqual([]);
  }
  await page.goto(`./people/${gil}/`);
  await expect(page.locator("main")).toContainText("American Volunteer Ambulance Corps");
});

test("Namesakes and unresolved initials do not inherit another record's employment", () => {
  for (const id of ["54e3653a-f086-5402-a6a1-be76e821a860", "0a33cd56-6f84-5584-8be2-81d3796e1d5e",
                    "43bf7ca7-bc3c-5b2f-ba6d-171949f216df", "11e3ea0c-40ee-506d-bda3-d1a8f23c41c0"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.last_civilian_pre_service).toEqual([]);
  }
});
