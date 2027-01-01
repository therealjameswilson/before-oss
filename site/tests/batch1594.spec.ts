import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function find(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wright's two college presidencies and government duty are separate, dated roles", async ({ page }) => {
  const person = find("Walter L Wright Jr.");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Robert College", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "American College for Girls (Istanbul)", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Division of Special Information (Library of Congress)", relationship_type: "government_assignment" }),
  ]));
  const response = await page.goto(`./people/${person.person_id}/`);
  expect(response?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /Lincoln University Bulletin/ }).first()).toBeVisible();
});

test("the Carnegie Tech source confirms Wuchinich's employer without making it the final civilian employer", async ({ page }) => {
  const person = find("George S Wuchinich");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Fairbanks, Morse and Company", claim_confidence: "high" }),
  ]));
  expect(person.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /The Carnegie Tech Alumnus, December 1939/ }).first()).toBeVisible();
});

test("the Wronski filings remain distinct and Wuorinen's Columbia post is not marked as a transfer", async ({ page }) => {
  const filings = ["Margaret M Wronski", "Margaret O Wronski"].map(find);
  expect(filings[0].person_id).not.toBe(filings[1].person_id);
  for (const person of filings) {
    const response = await page.goto(`./people/${person.person_id}/`);
    expect(response?.status()).toBe(200);
    await expect(page.getByRole("heading", { name: person.display_name, exact: true })).toBeVisible();
  }
  const historian = find("John H Wuorinen");
  expect(historian.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(historian.last_civilian_pre_service).toHaveLength(0);
  expect(historian.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Columbia University", claim_confidence: "high" }),
  ]));
});
