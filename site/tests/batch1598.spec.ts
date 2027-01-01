import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Young's last civilian job is Victoria College, with earlier mission work and education separated", async ({ page }) => {
  const person = exact("Cuyler T Young");
  const teaching = expect.objectContaining({
    canonical_organization: "Victoria College (Toronto)", relationship_type: "employment",
  });
  expect(person.immediate_pre_oss_affiliations).toEqual([teaching]);
  expect(person.last_civilian_pre_service).toEqual([teaching]);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Missionary in Rasht", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ role_title: "Graduate student", relationship_type: "student" }),
  ]));
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /Investigation of the Use of Photodocuments/ }).first()).toBeVisible();
});

test("an Army collection link is not a jacket, and a namesake is not a cited employer", async ({ page }) => {
  for (const name of ["Billy B Young", "Carleton Young"]) {
    const person = exact(name);
    expect(person.archival_file.nara_catalog_id).toBeNull();
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
    expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
    await expect(page.getByRole("link", { name: "NAID 1263923", exact: true })).toHaveCount(0);
  }
});

test("an Army student category does not assert an identified college", async ({ page }) => {
  const person = exact("Edward L Young");
  expect(person.archival_file.nara_catalog_id).toBe("203233784");
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Student, institution not identified", relationship_type: "student" }),
  ]));
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
});
