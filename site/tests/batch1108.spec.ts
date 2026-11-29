import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const value = people().find((p) => p.person_id === id);
  if (!value) throw new Error(`Missing profile ${id}`);
  return value;
}

test("Page 198 retains all 46 filings and first research dispositions", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 198));
  expect(profiles).toHaveLength(46);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 198))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hawkins's COI role is separate from Signal Corps coursework and household work", async ({ page }) => {
  const p = person("37730428-3089-5ca3-b4c6-3d65cac7ddf9");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "government_assignment", canonical_organization: "Coordinator of Information",
  })]);
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "student", canonical_organization: "United States Army Signal Corps" }),
    expect.objectContaining({ relationship_type: "unknown", role_title: "Unpaid household work" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Code clerk, GS-3");
  await expect(page.getByRole("link", { name: /The Petticoat Panel/ }).first()).toBeVisible();
});

test("Havsky's orchestra appearance is published without a payroll claim", async ({ page }) => {
  const p = person("c8448169-ee8a-5012-a962-9abde7f2531c");
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    relationship_type: "professional_affiliation", canonical_organization: "Shanghai Municipal Orchestra",
  })]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: /The List of Performances of Shanghai Lyceum Theater/ }).first()).toBeVisible();
});

test("Hatter and the other Army name conflicts produce no named job", () => {
  for (const id of ["0d0eb119-356a-507c-9133-547a6394e755", "a98f9b87-b184-5534-8157-0a3edcea227b", "ee5e6e95-d7de-5eee-8486-7be10b55a929"]) {
    const p = person(id);
    expect(p.research_status).toBe("conflicting_sources");
    expect(p.other_pre_oss_affiliations).toEqual([]);
    expect(p.immediate_pre_oss_affiliations).toEqual([]);
    expect(p.last_civilian_pre_service).toEqual([]);
  }
});
