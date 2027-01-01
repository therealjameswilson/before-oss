import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function exact(name: string): PersonProfile {
  const matches = people.filter((p) => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("the NYU professor is not the Socony executive", async ({ page }) => {
  const p = exact("Frederick Faxo Fales");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "New York University", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Romance Languages Department to Honor Dr. Frederick Fales" })).toBeVisible();
  await page.goto("./oil-companies/");
  await expect(page.getByRole("link", { name: p.display_name, exact: true })).toHaveCount(0);
});

test("Jacobsen's railroad employer and military training are displayed separately", async ({ page }) => {
  const p = exact("Emery C Jacobsen");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Atchison, Topeka and Santa Fe Railroad", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Fort Belvoir", exact: true }).first()).toBeVisible();
});

test("separate evidence supports Navy rank and an enlisted-to-commissioned progression", async ({ page }) => {
  const braggins = exact("Robert M Braggins");
  const sameName = people.filter((p) => p.display_name === "Clark MacGregor");
  expect(sameName).toHaveLength(2);
  const ranked = sameName.filter((p) => p.source_records.some((row) => row.rank_as_indexed === "T SGT"));
  expect(ranked).toHaveLength(1);
  const [macgregor] = ranked;
  const unranked = sameName.find((p) => p.person_id !== macgregor.person_id);
  expect(unranked?.identity_status).toBe("ambiguous");
  expect(unranked?.commissioned_officer).toBeNull();
  expect(macgregor.commissioned_officer).toBe(true);
  expect(braggins.personnel_category).toBe("commissioned_naval_officer");
  expect(macgregor.personnel_category).toBe("enlisted_army_personnel");
  expect((await page.goto(`./people/${braggins.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: /wartime photographic evidence/i })).toBeVisible();
  expect((await page.goto(`./people/${macgregor.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("T SGT", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("heading", { name: /later battlefield commission/i })).toBeVisible();
});
