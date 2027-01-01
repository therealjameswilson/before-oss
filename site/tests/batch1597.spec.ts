import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function find(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Yeiser's newspaper employer has contemporary evidence without an invented transfer date", async ({ page }) => {
  const person = find("Frederick Yeiser");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "The Cincinnati Enquirer", claim_confidence: "high", relationship_type: "employment" }),
  ]));
  const response = await page.goto(`./people/${person.person_id}/`);
  expect(response?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /Radio Dial/ }).first()).toBeVisible();
});

test("Yempuku keeps the university job, Territorial Guard, volunteer role and immediate 442d assignment distinct", async ({ page }) => {
  const person = find("Ralph T Yempuku");
  expect(person.archival_file.nara_catalog_id).toBeNull();
  expect(person.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "assistant instructor of physical education", relationship_type: "employment" }),
  ]));
  expect(person.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "442nd Regimental Combat Team", relationship_type: "military_assignment" }),
  ]));
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Hawaii Territorial Guard", relationship_type: "military_assignment" }),
    expect.objectContaining({ canonical_organization: "Varsity Victory Volunteers", relationship_type: "volunteer" }),
  ]));
  const response = await page.goto(`./people/${person.person_id}/`);
  expect(response?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "NAID 1263923", exact: true })).toHaveCount(0);
});

test("Yerkes's design and drafting do not establish a named firm or Army transfer", async ({ page }) => {
  const person = find("David N Yerkes");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Architecture student", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Architectural design and drafting", employer_name_status: "unnamed" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /American Architects Directory/ }).first()).toBeVisible();
});
