import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed page 175 entries retain a saved research outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 175));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 175))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Gore's 1935 civilian employer is distinct from the unestablished OSS predecessor", async ({ page }) => {
  const id = "830ac827-d67f-5d86-9727-717f780bdf5e";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Security Storage Company", start_date: "1935", end_date: null, claim_confidence: "confirmed",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Security Storage Company");
  await expect(page.locator('main a[href*="CHRG-92shrg83360O.pdf#page=88"]').first()).toBeVisible();
});

test("Gorin's insurance partnership is recorded as earlier work, not immediate", async ({ page }) => {
  const id = "1931e99f-5365-5e79-b00b-f2b3d117a939";
  const p = person(id);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Davis, Gorin and Spickard", role_title: "partner in an insurance firm",
    temporal_basis: "documented_prewar", relationship_type: "employment",
  }));
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Davis, Gorin and Spickard");
});

test("Two Kermit filings and the Herbert Goold lead receive neither a merge nor an employer", () => {
  const ids = ["ee056f55-5e60-55f2-b30c-a3e049fd737c", "059dfc56-b7ca-54e7-8f02-f72aa352925c",
               "658ec7c5-f4b6-52b4-97db-7f519e8bd66a"];
  for (const id of ids) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.research_status).toBe("needs_identity_review");
  }
});
