import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function inBox(name: string) {
  return people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "783"));
}
function person(name: string) {
  const matches = inBox(name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Toyota’s newspaper work and teacher training do not create a payroll or transfer claim", async ({ page }) => {
  const p = person("Reisuke Toyota");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Rōdō Shinbun (San Francisco)", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "Takada Normal School", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Military Intelligence Service Language School",
      relationship_type: "government_assignment", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="roles.rcast.u-tokyo.ac.jp"]').first()).toBeVisible();
});

test("Tozzer’s prewar employer is separate from museum, board and earlier wartime affiliations", () => {
  const p = person("Alfred M Tozzer");
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "employment", end_date: null,
  })]);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Peabody Museum of Archaeology and Ethnology", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "Radcliffe College", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ organization_name_as_found: "United States Army Air Service", end_date: "1918-12" }),
  ]));
});

test("the Traban years remain disputed and only Barney receives the interviewed predecessor", async ({ page }) => {
  const barney = person("Barney Traban");
  const james = person("James Traban");
  expect(barney.person_id).not.toBe(james.person_id);
  expect(barney.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army Replacement Center in Italy", start_date: null, end_date: null,
  })]);
  expect(james.identity_status).toBe("conflicting");
  expect(james.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${james.person_id}/`);
  const main = page.locator("main");
  await expect(main).toContainText("February 1943");
  await expect(main).toContainText("February 1942");
});

test("two Trago filings remain separate, and Townlsey retains the printed move note", () => {
  const repeated = inBox("Robert A Trago");
  expect(repeated).toHaveLength(2);
  expect(new Set(repeated.map(p => p.person_id)).size).toBe(2);
  for (const p of repeated) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
  const elsie = person("Elsie S Townlsey");
  expect(elsie.source_records).toContainEqual(expect.objectContaining({ pdf_page: 471, box: "783", notes_as_indexed: "? Move t" }));
});
