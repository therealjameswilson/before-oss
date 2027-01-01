import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Younger has an Army-to-OSS transition and a separate last civilian employer", async ({ page }) => {
  const person = exact("Evelle J Younger");
  expect(person.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army Counter Intelligence Corps", relationship_type: "military_assignment" }),
  ]);
  expect(person.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Federal Bureau of Investigation", relationship_type: "government_assignment" }),
  ]);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Interview of Evelle Younger", exact: true }).first()).toBeVisible();
});

test("the Zakon entries retain distinct profiles and their own evidence", async ({ page }) => {
  const matches = people.filter(person => person.display_name === "David L Zakon");
  expect(matches).toHaveLength(2);
  expect(matches.map(person => person.identity_status).sort()).toEqual(["confirmed", "unresolved"]);
  expect(matches.every(person => person.archival_file.nara_catalog_id === null)).toBe(true);
  for (const person of matches) {
    expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
    await expect(page.getByRole("heading", { name: "David L Zakon", exact: true })).toBeVisible();
  }
});

test("Army petroleum and filling-station occupations are not named oil-company employers", async ({ page }) => {
  const excluded = ["Richard K Young", "William E Youngs"].map(exact);
  expect((await page.goto("./oil-companies/"))?.status()).toBe(200);
  const list = page.getByRole("region", { name: "Oil company work list" });
  for (const person of excluded) {
    await expect(list.getByRole("link", { name: person.display_name, exact: true })).toHaveCount(0);
  }
});
