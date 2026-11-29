import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const ids: Record<number, string> = {
  2: "c8757f7f-ce14-5ddf-8d37-8e0693884be8",
  4: "85265620-3339-538d-bfc5-a5cac533a698",
  7: "7321937f-ef74-5059-a36a-d0f079d155f0",
  9: "87360d61-5427-5034-9bf5-94a235db09c6",
  10: "207a5f43-7147-5bd6-bc10-91be90a86485",
  13: "a48ab5c1-2ccb-5efa-a4d1-8a7e31ce434d",
  17: "c67903d5-10e9-5cf7-ac15-8df72d45b314",
  21: "f1a584ae-1ec2-504c-b0d8-931fd66783f8",
  23: "eaff54b9-9f10-5e48-9346-3e41070bec69",
  32: "b5ce26e8-6bd6-582e-8c98-636c2cf9bf76",
  39: "bc94f17d-c98a-5fe0-bf01-afc8722c5140",
  46: "b0cfbded-9f47-5c2e-816b-78363f34c3b2",
};
const indexed = (row: number) => profiles().find((p) => p.person_id === ids[row]);

test("All 46 entries on page 166 have individualized outcomes", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 166));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 166))).toHaveLength(46);
  expect(cohort.every((p) => p.research_status !== "not_started")).toBe(true);
});

test("George Gerbner's newspaper employer and Army transfer are separate", async ({ page }) => {
  expect(indexed(9)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "San Francisco Chronicle",
  }));
  expect(indexed(9)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment",
  }));
  expect(indexed(10)?.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${indexed(9)?.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "George Gerbner" })).toBeVisible();
});

test("Shared and similar filings do not inherit an occupation", async ({ page }) => {
  expect(indexed(4)?.identity_status).toBe("conflicting");
  for (const n of [2, 4, 7, 13, 17, 21]) {
    expect(indexed(n)?.other_pre_oss_affiliations).toEqual([]);
  }
  await page.goto(`./people/${indexed(4)?.person_id}/`);
  await expect(page.locator('section[aria-labelledby="evidence-conflicts"]')).toContainText("Ray Georges");
});

test("Named education is not counted as school employment", async ({ page }) => {
  expect(indexed(23)?.other_pre_oss_affiliations).toHaveLength(2);
  expect(indexed(23)?.other_pre_oss_affiliations.every((a) => a.relationship_type === "student")).toBe(true);
  expect(indexed(39)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", organization_name_as_found: "Queen's University",
  }));
  expect(indexed(46)?.other_pre_oss_affiliations.every((a) => a.relationship_type === "student")).toBe(true);
  const gershoy = indexed(32);
  expect(gershoy?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", claim_confidence: "medium",
  }));
  await page.goto(`./people/${gershoy?.person_id}/`);
  await expect(page.locator("main")).toContainText("Sarah Lawrence College");
});
