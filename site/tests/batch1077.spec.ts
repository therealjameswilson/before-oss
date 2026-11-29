import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed page 167 entries have a saved outcome", () => {
  const people = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 167));
  expect(people).toHaveLength(46);
  expect(people.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 167))).toHaveLength(46);
  expect(people.every((p) => p.research_status !== "not_started")).toBe(true);
});

test("Verified Giannaris employer and Army predecessor are separately available", async ({ page }) => {
  const id = "92c99274-c85c-5b0a-aec1-7ad959912b34";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Montgomery Ward", claim_confidence: "confirmed",
  }));
  expect(person(id)?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "John Giannaris" })).toBeVisible();
  await expect(page.locator("main")).toContainText("Montgomery Ward");
});

test("Ghecas schooling is distinct from the qualified Gevers bank finding", async ({ page }) => {
  const id = "8b956526-d021-5273-ac5e-06b08ea83a12";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", claim_confidence: "medium",
  }));
  expect(person("21310c35-bdd0-5f9f-97c7-88073f803d72")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", organization_name_as_found: "Danbury High School",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Bankers Trust");
});

test("Unresolved codes and variant records do not inherit occupations or enter oil category", async ({ page }) => {
  for (const id of ["3b7eda16-5355-5c10-a886-5fe5d04cea71", "3e75950e-242b-5562-a9c2-b1972f12cc5b",
    "651355fa-872e-5494-acdb-ab7576909cc3", "c60d6834-4265-5d2e-956d-4b60c0c2959c"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
  const wid = "40e690cd-b9d8-5197-bc59-963316150c25";
  expect(person(wid)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", role_title: "filling-station or parking-lot attendant",
  }));
  await page.goto("./oil-companies/");
  await expect(page.locator(`a[href$="/people/${wid}/"]`)).toHaveCount(0);
});

test("The older 000 occupation is withdrawn without reversing Richard Walk's identity", async () => {
  const fixed = person("fab5ef20-f001-5dea-ada9-27184f1b7f86");
  expect(fixed?.research_status).toBe("requires_archival_review");
  expect(fixed?.identity_status).toBe("high_confidence");
  expect(fixed?.other_pre_oss_affiliations).toEqual([]);
});
