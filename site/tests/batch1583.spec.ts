import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "844"));

function filing(name: string): PersonProfile {
  const persons = box.filter(p => p.display_name === name);
  expect(persons).toHaveLength(1);
  return persons[0];
}

test("John Wilson's paid and honorary scouting histories are distinct from the police and Army", async ({ page }) => {
  expect(box).toHaveLength(24);
  const p = filing("John S Wilson");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "The Scout Association at Gilwell Park", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Bengal Police, Calcutta Headquarters", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Boy Scouts International Bureau", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "Military Intelligence (Research)", relationship_type: "military_assignment" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Supplement to the Edinburgh Gazette: King's Police Medal" }).first()).toBeVisible();
});

test("Leonard Wilson's faculty place and COI map section appear with direct citations", async ({ page }) => {
  const p = filing("Leonard S Wilson");
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Carleton College", relationship_type: "employment", start_date: "1936", end_date: null }),
    expect.objectContaining({ canonical_organization: "Map Information Section, Office of the Coordinator of Information", relationship_type: "government_assignment" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Carleton College Academic Catalog, 1941–1942: The Faculty" }).first()).toBeVisible();
});

test("Occupation observations do not turn into named employers or job end dates", async () => {
  for (const name of ["Leroy Wilson", "Valentine C Wilson", "Robert W Wilson"]) {
    const p = filing(name);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([
      expect.objectContaining({ canonical_organization: null, end_date: null, temporal_basis: "temporal_relation_uncertain" }),
    ]);
  }
  expect(filing("John H Wilson").research_status).toBe("conflicting_sources");
});
