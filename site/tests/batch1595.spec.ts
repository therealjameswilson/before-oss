import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function find(name: string): PersonProfile {
  const results = people.filter(person => person.display_name === name);
  expect(results).toHaveLength(1);
  return results[0];
}

test("the Army dataset is not an individual file locator, while a checked locator remains", async ({ page }) => {
  const wynberg = find("Hans Wynberg");
  expect(wynberg.archival_file.nara_catalog_id).toBeNull();
  expect(wynberg.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Charles Pfizer & Co.", claim_confidence: "high" }),
  ]));
  await page.goto(`./people/${wynberg.person_id}/`);
  await expect(page.getByRole("link", { name: "NAID 1263923", exact: true })).toHaveCount(0);
  const wylie = find("Glenn T Wylie");
  expect(wylie.archival_file.nara_catalog_id).toBe("203233675");
  await page.goto(`./people/${wylie.person_id}/`);
  await expect(page.getByRole("link", { name: "NAID 203233675", exact: true })).toBeVisible();
});

test("the Yamamoto notice is visible as an identity lead without a workplace", async ({ page }) => {
  const person = find("Kiyoshi Yamamoto");
  expect(person.identity_status).toBe("ambiguous");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /Pacific Citizen, September 29, 1951/ }).first()).toBeVisible();
});

test("Yahanda's Gila River responsibilities are distinct and neither is paid employment", async ({ page }) => {
  const person = find("Teizo Yahanda");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Chairman, Canal Relocation Planning Commission", relationship_type: "unknown" }),
    expect.objectContaining({ role_title: "central block manager", relationship_type: "unknown" }),
    expect.objectContaining({ canonical_organization: "Sunset Cleaners", relationship_type: "self_employment", claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /Gila River relocation advising report/ }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /The Carmel Pine Cone, January 22, 1942/ }).first()).toBeVisible();
});
