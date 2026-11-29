import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((profile) => profile.person_id === id);
const frank = "743c2a4e-76d4-5e8b-9689-5ea495b70e60";
const rodney = "ed398519-368a-53d9-a57c-515da2e963b7";
const carlo = "a5a8e842-7ba5-5f0e-bdbc-633f25649c3b";
const charlotte = "f424b750-2a39-5337-b47d-00e333b3a59e";
const elizabeth = "d265dc05-01a3-5695-9170-49a7882cb058";

test("All 46 distinct printed page 168 entries are preserved and reviewed", () => {
  const listed = profiles().filter((profile) => profile.source_records.some((row) => row.pdf_page === 168));
  expect(listed).toHaveLength(46);
  expect(listed.flatMap((profile) => profile.source_records.filter((row) => row.pdf_page === 168))).toHaveLength(46);
  expect(listed.every((profile) => !["not_started", "in_progress"].includes(profile.research_status))).toBe(true);
});

test("The named employers are earlier findings with direct, inspectable citations", async ({ page }) => {
  for (const id of [frank, rodney, elizabeth]) {
    expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: "employment", claim_confidence: "high",
    }));
    expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.last_civilian_pre_service).toEqual([]);
  }
  await page.goto(`./people/${frank}/`);
  await expect(page.locator("main")).toContainText("Presbyterian church at Baker");
  await expect(page.locator('main a[href*="oregonnews.uoregon.edu"]')).not.toHaveCount(0);
});

test("Gilardi's reported firm work and Gilbert's Army work are not reported as verified employment", async ({ page }) => {
  expect(person(carlo)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", claim_confidence: "medium",
  }));
  expect(person(charlotte)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment", claim_confidence: "medium",
  }));
  await page.goto(`./people/${carlo}/`);
  await expect(page.locator("main")).toContainText("self-reported");
});

test("The two Gilbertsons have separate unassigned profiles", async ({ page }) => {
  for (const id of ["f69a4090-e1b0-568a-bcfe-ebf2b6818a2d", "e1688105-fff3-5b6c-b0ba-40852d1b8fac"]) {
    expect(person(id)?.identity_status).toBe("conflicting");
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
    const response = await page.goto(`./people/${id}/`);
    expect(response?.status()).toBe(200);
  }
});

test("Codes for machinery oiling and filling stations do not create oil company links", async ({ page }) => {
  const gibney = "492ce4d7-4e45-5b58-8ec3-2573f98bf212";
  const giddings = "6debd6e5-50e7-5677-a9e6-b1c215728b6b";
  for (const id of [gibney, giddings]) {
    expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      relationship_type: "unknown", organization_id: null,
    }));
  }
  await page.goto("./oil-companies/");
  await expect(page.locator(`a[href$="/people/${gibney}/"], a[href$="/people/${giddings}/"]`)).toHaveCount(0);
});
