import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Page 178 keeps 46 separate reviewed index entries", () => {
  const people = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 178));
  expect(people).toHaveLength(46);
  expect(people.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 178))).toHaveLength(46);
  expect(people.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Graveson has separately qualified employer and Navy evidence", async ({ page }) => {
  const id = "7fd1080b-7ff7-5454-9a69-9e3579939d8d";
  const p = person(id);
  expect(p?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Western Electric Company", relationship_type: "employment", claim_confidence: "medium",
  }));
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Navy, Third Naval District", relationship_type: "military_assignment",
    temporal_basis: "probable_immediate",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Western Electric");
  await expect(page.locator("main")).toContainText("Third Naval District");
});

test("Records report Gray's dated Army position without inventing a transfer", async ({ page }) => {
  const id = "c0c97a40-3f23-5754-9e4d-33df392b99dc";
  const p = person(id);
  expect(p?.last_civilian_pre_service).toEqual([]);
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Service Forces", temporal_basis: "temporal_relation_uncertain",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('main a[href*="GOVPUB-CS1-c8a32080209c260c6988fbc61590627a"]').first()).toBeVisible();
});

test("Parallel Army occurrences count once; alternative spellings are not merged", () => {
  for (const [id, role] of [
    ["7d87ad5b-ed0d-525b-b8a5-5d335b0f1c2b", "general office clerk"],
    ["d8207198-b9a8-5424-bd13-6314104859e5", "bakery-products production, not elsewhere classified"],
  ]) {
    expect(person(id)?.other_pre_oss_affiliations.filter((a) => a.role_title === role)).toHaveLength(1);
  }
  expect(person("3b836da8-5764-509a-8aa3-8d5ce276ed80")?.other_pre_oss_affiliations).toEqual([]);
  expect(person("798f63b3-9091-5c4d-9681-d134e6560209")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "bookkeeper or non-bank cashier", claim_confidence: "medium",
  }));
});
