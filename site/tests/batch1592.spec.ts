import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function find(name: string): PersonProfile {
  const matches = people.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Woolverton's company work is earlier without an inferred last employer or OSS transfer", async ({ page }) => {
  const person = find("William H Woolverton");
  expect(person.research_status).toBe("verified_employer_found");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"New York Transfer Company", relationship_type:"employment" }),
    expect.objectContaining({ role_title:"Farm manager on the family estate", relationship_type:"unknown" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("heading", { name:"New York Transfer Company", exact:true })).toBeVisible();
});

test("Workum's Broadway credit is qualified and not a named employer", async ({ page }) => {
  const person = find("Emily H Workum");
  expect(person.identity_status).toBe("probable");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title:"Assistant stage manager on Street Scene",
      relationship_type:"professional_affiliation", claim_confidence:"medium" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name:"Street Scene (1929 Broadway production)" }).first())
    .toHaveAttribute("href","https://www.ibdb.com/broadway-production/street-scene-10826");
});

test("Wrachford's file locator does not resolve the conflicting Army match", async ({ page }) => {
  const person = find("George E Wrachford");
  expect(person.identity_status).toBe("conflicting");
  expect(person.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233611", reviewed:false }));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name:"NAID 203233611" }))
    .toHaveAttribute("href","https://catalog.archives.gov/id/203233611");
  await expect(page.getByText("mechanic or repairman, motor vehicle", { exact:true })).toHaveCount(0);
});
