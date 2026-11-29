import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const profiles = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Page 179 preserves 46 distinct entries, all with a first disposition", () => {
  const people = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 179));
  expect(people).toHaveLength(46);
  expect(people.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 179))).toHaveLength(46);
  expect(people.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Edward J. Green's Navy duty is distinct from unnamed consulting", async ({ page }) => {
  const id = "cbb472ac-03f5-5452-8fc6-eab43df4879f";
  const profile = person(id);
  expect(profile?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Navy",
    temporal_basis: "explicit_immediate",
    relationship_type: "military_assignment",
  }));
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "industrial relations consultant",
    relationship_type: "unknown",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("public relations executive for the Midwestern states");
  await expect(page.locator('main a[href*="dispatcher/331573"]').first()).toBeVisible();
});

test("Everett Greaser's 1938 Guard assignment is not the final Army branch assignment", () => {
  const profile = person("2d90eb5d-b54e-59c1-8194-2f938aaff837");
  expect(profile?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", temporal_basis: "strongly_date_bounded",
  }));
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "West Virginia National Guard, 201st Infantry", temporal_basis: "documented_prewar",
  }));
  expect(profile?.last_civilian_pre_service).toEqual([]);
});

test("A one-sided Naval Reserve note and two withheld leads are not inherited", () => {
  const first = person("03ece3f5-75c0-5d5e-9cf1-eaeabce613cc");
  const second = person("06658c4d-ab6e-5d71-bc1a-013cac8dff80");
  expect(first?.source_records[0]?.notes_as_indexed).toBe("USNR");
  expect(second?.source_records[0]?.notes_as_indexed).toBeNull();
  for (const id of [
    "03ece3f5-75c0-5d5e-9cf1-eaeabce613cc", "06658c4d-ab6e-5d71-bc1a-013cac8dff80",
    "b7a683ba-8ff6-5e2d-9d27-00b12357b923", "2f318e61-37ae-5ab1-afde-68ffcc5fe1a4",
  ]) expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  expect(person("0fca10da-6b8c-5cf1-934c-9aa1c1676a54")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "fabrication of textile products, not elsewhere classified",
    relationship_type: "unknown", claim_confidence: "medium",
  }));
});
