import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);
const analytics = JSON.parse(readFileSync(new URL("../src/data/generated/analytics.json", import.meta.url), "utf8"));

test("Every printed page 161 row is represented and has a saved outcome", () => {
  const roster = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 161));
  expect(roster).toHaveLength(46);
  for (const profile of roster) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(profile.research_status);
  }
});

test("Galun's preceding guard battalion is a military assignment, not a civilian employer", async ({ page }) => {
  const id = "310096c9-6132-55b3-b65b-54d6c05c674f";
  const galun = person(id);
  expect(galun?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Royal Yugoslav Guard Battalion",
    relationship_type: "military_assignment",
  }));
  expect(galun?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="immediate-affiliation"]')).toContainText("Royal Yugoslav Guard Battalion");
  await expect(page.locator('section[aria-labelledby="evidence"]')).toContainText("Printed pp. 819–820");
});

test("Garbuny's Columbia work is neither employment nor an immediate predecessor", async ({ page }) => {
  const id = "9bc7eae4-da50-5625-b3de-2ee2d9a059c2";
  const garbuny = person(id);
  expect(garbuny?.name_variants).toContain("Siegfried Garbuny");
  expect(garbuny?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Columbia University", relationship_type: "professional_affiliation",
  }));
  expect(garbuny?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="earlier-affiliations"]')).toContainText("postdoctoral work in economics");
});

test("Evidence about an unnamed employer remains on the profile, not in the employer chart", async ({ page }) => {
  const id = "39fd6a09-d5e9-5a6a-a1c6-71f877287edd";
  expect(person(id)?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    employer_name_status: "unnamed",
    organization_name_as_found: "Bessie Beatty's women's program on WOR",
  }));
  const last = analytics.charts.find((chart: { key: string }) => chart.key === "last_civilian");
  expect(JSON.stringify(last.rows)).not.toContain("Bessie Beatty");
  expect(JSON.stringify(last.rows)).not.toContain("Unnamed New York anti-Fascist newspaper");
  await page.goto(`./people/${id}/`);
  const section = page.locator('section[aria-labelledby="civilian-employer"]');
  await expect(section).toContainText("Bessie Beatty's women's program on WOR");
  await expect(section).toContainText("Employer not identified by the source.");
});
