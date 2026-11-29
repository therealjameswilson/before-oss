import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Each of the 46 printed entries on page 165 has a saved disposition", () => {
  const roster = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 165));
  expect(roster).toHaveLength(46);
  expect(roster.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 165))).toHaveLength(46);
  expect(roster.some((p) => p.research_status === "not_started")).toBe(false);
});

test("The two Gengerelli filings do not share UCLA employment", async ({ page }) => {
  const prof = "de4ca1be-0206-5922-a608-1e74cf87048d";
  const second = "a6d24135-edc0-5027-87c3-878d82f8cf71";
  expect(person(prof)?.other_pre_oss_affiliations.filter((a) => a.relationship_type === "employment")).toHaveLength(2);
  expect(person(prof)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(second)?.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${second}/`);
  await expect(page.locator('section[aria-labelledby="evidence-conflicts"]')).toContainText("matches a different name");
});

test("Greek roster evidence does not transfer an Army occupation to Ray Georges", async ({ page }) => {
  const id = "7bed4be1-cac9-5dbd-b3e8-9fb1f8df13c2";
  const profile = person(id);
  expect(profile?.other_pre_oss_affiliations).toEqual([]);
  expect(profile?.identity_status).toBe("conflicting");
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="evidence-conflicts"]')).toContainText("Isisdoros Georgitsis");
});

test("An Army filling-station code is not evidence of an oil-company employer", async ({ page }) => {
  const id = "6d7955dd-eb09-56d4-8af2-f331dbe798c3";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", role_title: "filling-station or parking-lot attendant",
  }));
  await page.goto("./oil-companies/");
  await expect(page.getByRole("heading", { name: "People who worked for oil companies", level: 1 })).toBeVisible();
  await expect(page.locator(`a[href$="/people/${id}/"]`)).toHaveCount(0);
});
