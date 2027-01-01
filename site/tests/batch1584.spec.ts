import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "845"));

function filing(name: string): PersonProfile {
  const records = box.filter(p => p.display_name === name);
  expect(records).toHaveLength(1);
  return records[0];
}

test("Windh's infantry company, civilian seafaring and Army intake occupy distinct entries", async ({ page }) => {
  expect(box).toHaveLength(34);
  const p = filing("Sivert Windh");
  expect(p.research_status).toBe("needs_temporal_review");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Company C, 99th Infantry Battalion (Separate)", relationship_type: "military_assignment" }),
    expect.objectContaining({ canonical_organization: null, role_title: "Civilian seaman", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: null, end_date: null, temporal_basis: "temporal_relation_uncertain" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Members of the 10th Mountain Division" }).first()).toBeVisible();
});

test("Winkelhorn's named bank does not replace or date the War Production Board assignment", async ({ page }) => {
  const p = filing("Kai G Winkelhorn");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "War Production Board", relationship_type: "government_assignment", start_date: "1942", end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Goldman, Sachs & Co.", end_date: null }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("Goldman, Sachs & Co.", { exact: true }).first()).toBeVisible();
});

test("Wines filings remain distinct, and unbridged namesakes have no published employers", async () => {
  const matches = box.filter(p => p.display_name === "Gerald K Wines");
  expect(matches).toHaveLength(2);
  const unranked = matches.find(p => p.research_status === "needs_identity_review")!;
  const major = matches.find(p => p.research_status === "documented_prewar_employer_found")!;
  expect(unranked.other_pre_oss_affiliations).toHaveLength(0);
  expect(major.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "a major Dallas-area newspaper" }),
  ]));
  for (const name of ["Stellan S Windrow", "Irwin Winehouse"]) {
    const person = filing(name);
    expect(person.research_status).toBe("needs_identity_review");
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});
