import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const out = profiles().find((p) => p.person_id === id);
  if (!out) throw new Error(`Missing profile ${id}`);
  return out;
};

test("page 208 preserves 46 distinct filings with saved research outcomes", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 208));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 208))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("newspaper work and a volunteer service are shown with their own citations", async ({ page }) => {
  const herb = person("a54f0dd8-9722-57dc-8099-c9534ce6e916");
  expect(herb.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"Hearst newspapers",relationship_type:"employment"}),
    expect.objectContaining({canonical_organization:"Lake Washington Shipyards",relationship_type:"professional_affiliation"}),
  ]));
  expect(herb.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${herb.person_id}/`);
  await expect(page.getByRole("link",{name:"Herb Hilscher papers",exact:true}).first()).toBeVisible();
  const hill = person("74e556b4-ddc6-564f-bfda-f06a5537500d");
  expect(hill.name_variants).toContain("Lovering Hill");
  expect(hill.source_records).toEqual(expect.arrayContaining([expect.objectContaining({indexed_first_name:"Lorering"})]));
  expect(hill.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"American Field Service",relationship_type:"volunteer"}),
  ]));
});

test("the two Himler names are not merged and later Army data does not become earlier employment", () => {
  const martin = person("c3b2ac1c-b064-51ac-949f-f14ebc14c9af");
  const marttin = person("8c54ce04-83c7-593c-962e-a11dea32fd89");
  expect(martin.other_pre_oss_affiliations).toHaveLength(2);
  expect(martin.other_pre_oss_affiliations.every((a) => a.publication_status === "publish_qualified")).toBe(true);
  expect(marttin.source_records).toEqual(expect.arrayContaining([expect.objectContaining({indexed_first_name:"Marttin"})]));
  expect(marttin.other_pre_oss_affiliations).toEqual([]);
  expect(person("6cf13899-d05d-516b-a251-bb913c95275a").other_pre_oss_affiliations).toEqual([]);
});
