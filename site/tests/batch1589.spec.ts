import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function find(name: string): PersonProfile {
  const matches = people.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("the Library and Army are distinct in Wolkonsky's reviewed chronology", async ({ page }) => {
  const peter = find("Peter N Wolkonsky");
  expect(peter.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"Library of Congress", role_title:"Photoduplication Service employee" }),
  ]));
  expect(peter.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type:"military_assignment" }),
  ]));
  expect(peter.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233493", reviewed:false }));
  await page.goto(`./people/${peter.person_id}/`);
  await expect(page.getByRole("link",{name:"NAID 203233493"})).toHaveAttribute("href","https://catalog.archives.gov/id/203233493");
  await expect(page.getByRole("link",{name:/Annual Report of the Librarian of Congress/}).first()).toBeVisible();
});

test("an archival pointer does not settle competing indexed spellings", async ({ page }) => {
  const shen = find("Shen T Wong"), shew = find("Shew T Wong");
  expect(shen.person_id).not.toBe(shew.person_id);
  expect(shen.identity_status).toBe("conflicting");
  expect(shew.identity_status).toBe("conflicting");
  expect(shen.archival_file.nara_catalog_id).toBe("203233511");
  expect(shew.archival_file.nara_catalog_id).toBeNull();
  await page.goto(`./people/${shen.person_id}/`);
  await expect(page.getByRole("link",{name:"NAID 203233511"})).toBeVisible();
  await expect(page.getByText("Personnel-file material examined", { exact:true })).toBeVisible();
});

test("the catalog-only import adds a locator outside the documentary box", async ({ page }) => {
  const wolf = find("Mortimer B Wolf");
  expect(wolf.research_status).toBe("documented_prewar_employer_found");
  expect(wolf.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233470", reviewed:false }));
  await page.goto(`./people/${wolf.person_id}/`);
  await expect(page.getByRole("link",{name:"NAID 203233470"})).toBeVisible();
});
