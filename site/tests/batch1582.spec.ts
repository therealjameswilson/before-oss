import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "843"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wilner's earlier Medical Corps evidence and the conflicting Marine attribution both appear", async ({ page }) => {
  expect(box).toHaveLength(30);
  const p = filing("Paul R Wilner");
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Army Medical Corps", relationship_type: "military_assignment" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Jewish Men in Uniform" }).first()).toBeVisible();
});

test("The two Wilson affiliations do not imply payroll employers or an immediate transition", async ({ page }) => {
  const e = filing("Everett K Wilson");
  expect(e.research_status).toBe("needs_temporal_review");
  expect(e.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(e.last_civilian_pre_service).toHaveLength(0);
  expect(e.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Pine Mountain Settlement School", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: null, end_date: null, temporal_basis: "temporal_relation_uncertain" }),
  ]));
  const b = filing("E. Bright Wilson");
  expect(b.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "employment", start_date: "1936" }),
    expect.objectContaining({ canonical_organization: "Underwater Explosives Research Laboratory", relationship_type: "professional_affiliation" }),
  ]));
  expect((await page.goto(`./people/${e.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Everett K. Wilson: Staff" }).first()).toBeVisible();
});

test("Donald C retains an unnamed utility, and neither namesake supplies an employer", async () => {
  const d = filing("Donald C Wilson");
  expect(d.last_civilian_pre_service).toHaveLength(0);
  expect(d.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "a public utility company in Salem, Ohio", end_date: null,
  })]);
  expect(d.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment" }),
  ]));
  expect(filing("Elmo Wilson").other_pre_oss_affiliations).toHaveLength(0);
  expect(filing("Hugh R Wilson").other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: null, occupation: "author, editor, or reporter" }),
  ]));
});
