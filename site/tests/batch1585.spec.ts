import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "846"));

function filing(name: string): PersonProfile {
  const records = box.filter(p => p.display_name === name);
  expect(records).toHaveLength(1);
  return records[0];
}

test("Nebraska stays separate from Winnacker's documented COI service", async ({ page }) => {
  expect(box).toHaveLength(34);
  const p = filing("Rudolph A Winnacker");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "University of Nebraska", end_date: "1941" }),
  ]));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Office of the Coordinator of Information", relationship_type: "government_assignment", end_date: null }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /Historical Work in the United States Army/ }).first()).toBeVisible();
});

test("Wiriyawit's Free Thai volunteer role is distinct from his earlier MIT studies", async ({ page }) => {
  const p = filing("Wimon Wiriyawit");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "MIT", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Free Thai Movement", relationship_type: "volunteer" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("Free Thai Movement", { exact: true }).first()).toBeVisible();
});

test("Winter's earlier Columbia affiliation is qualified and namesakes stay separate", async ({ page }) => {
  const p = filing("Ernst F Winter");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Columbia College (Columbia University)", relationship_type: "student", claim_confidence: "medium" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Ernst Florian Winter", exact: true }).first()).toBeVisible();
  expect(filing("George Winner").person_id).not.toBe(filing("George L Winner").person_id);
  expect(filing("George L Winner").other_pre_oss_affiliations).toHaveLength(0);
  const winton = filing("David H Winton");
  expect(winton.identity_status).toBe("high_confidence");
  expect(winton.other_pre_oss_affiliations).toHaveLength(0);
});
