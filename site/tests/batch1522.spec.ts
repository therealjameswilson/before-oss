import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filing(name: string) {
  const hits = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "786"));
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("the Norwegian award corroborates Tronstad without overwriting the printed spelling", async ({ page }) => {
  const p = filing("Lief Trondstad");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.name_variants).toContain("Leif Tronstad");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Norwegian Institute of Technology", relationship_type: "employment", end_date: null,
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Cambridge", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "Norwegian Army", relationship_type: "military_assignment" }),
    expect.objectContaining({ canonical_organization: "Norsk Aluminium Company", end_date: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Lief Trondstad");
  await expect(page.locator('a[href$="104-10165-10120.pdf#page=128"]').first()).toBeVisible();
});

test("Trondsen’s ship and naval service are not a named employer or formal OSS transfer", () => {
  const p = filing("Inge Trondsen");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "M/S Thalatta (1922)", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "Royal Norwegian Navy", relationship_type: "military_assignment" }),
  ]));
});

test("Trombetti's Resistance role remains distinct from the earlier Army and civilian trade", async ({ page }) => {
  const p = filing("Ferruccio Trombetti");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Italian Resistance in Lazio", temporal_basis: "explicit_immediate",
  })]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    occupation: "hemp worker", relationship_type: "unknown", end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="comune.minerbio.bo.it"]').first()).toBeVisible();
});

test("film credits and a postwar conflicting Army spelling stay qualified", () => {
  const writer = filing("Barry Trivers");
  expect(writer.identity_status).toBe("probable");
  expect(writer.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "professional_affiliation", end_date: null,
  })]);
  const frank = filing("Frank Trojohak");
  expect(frank.identity_status).toBe("probable");
  expect(frank.name_variants).not.toContain("Frank Trojchak");
  expect(frank.immediate_pre_oss_affiliations).toHaveLength(0);
});
