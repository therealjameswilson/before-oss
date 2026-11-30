import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let fixture: PersonProfile[] | undefined;
function profiles() {
  return fixture ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}

function find(id: string) {
  const person = profiles().find((row) => row.person_id === id);
  if (!person) throw new Error(`Profile missing: ${id}`);
  return person;
}

test("all 46 page-226 rows have saved outcomes and distinct Israel profiles", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 226).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((person) => person.research_attempt_count > 0 && person.research_status !== "not_started")).toBe(true);
  const israel = group.filter((person) => ["M. Larry Israel", "Moe L Israel", "Morris Israel"].includes(person.display_name));
  expect(new Set(israel.map((person) => person.person_id)).size).toBe(3);
  expect(israel.find((person) => person.display_name === "Moe L Israel")?.other_pre_oss_affiliations)
    .toMatchObject([{ relationship_type: "student", claim_confidence: "medium", organization_id: null }]);
});

test("Iwatsubo has two named earlier jobs and a separate school, not an immediate employer", async ({ page }) => {
  const person = find("837f9fca-2007-5504-9f60-f7fc0dd189b7");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toHaveLength(3);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "F. Yoshida", relationship_type: "employment", start_date: "1943-06" }),
    expect.objectContaining({ canonical_organization: "Stern McGivney & Co.", relationship_type: "employment", end_date: null }),
    expect.objectContaining({ canonical_organization: "Canal High School", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Stern McGivney & Co." }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Individual Resettler—Chicago: George Iwatsubo" }).first()).toBeVisible();
});

test("Jaari's former name leads to education and an unnamed occupation", async ({ page }) => {
  const person = find("5ccc7ce6-3faf-5a41-bc84-3b8976d3c40e");
  expect(person.other_pre_oss_affiliations).toHaveLength(2);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Sorø Akademis Skole", relationship_type: "student", end_date: "1922" }),
    expect.objectContaining({ occupation: "Businessman", organization_id: null, country: "Finland" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("Sender Jankelow", { exact: false }).first()).toBeVisible();
});

test("Iverson's Army category is visibly qualified and names no farm", async ({ page }) => {
  const person = find("c060694b-54be-5cac-bf19-0b62b78d020e");
  expect(person.other_pre_oss_affiliations).toMatchObject([{
    occupation: "General farm hand", organization_id: null, claim_confidence: "medium",
    temporal_basis: "temporal_relation_uncertain",
  }]);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("General farm hand", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland's Unconventional War" }).first()).toBeVisible();
});

test("postwar employment and unresolved namesakes do not appear as pre-OSS roles", () => {
  for (const id of [
    "79da2aae-ce71-5c47-9d95-6f98d462e367", // Frank Iwase
    "80ebfd04-239b-5a21-95cd-8ab4611fbdbe", // Yoshiaki Iwamuro
    "b2c3ac57-6c1b-5bff-b209-888d8697afe1", // Charles Regin Jackson
    "43113ce1-801c-5869-95eb-2f94736f65c5", // shared protected field
  ]) {
    const person = find(id);
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
});
