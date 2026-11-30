import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const person = profiles().find((item) => item.person_id === id);
  if (!person) throw new Error(`Profile missing: ${id}`);
  return person;
}

test("page 228 preserves all 46 reviewed rows and both Robert Jaffe/Jaffee entries", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 228).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((person) => person.research_attempt_count > 0 && person.research_status !== "not_started")).toBe(true);
  for (const [id, name] of [
    ["0cdf3213-13c5-5af0-aa3f-51321e63d824", "Robert Jaffe"],
    ["48849341-7229-50cc-b75d-09a370e4b021", "Robert Jaffee"],
  ]) {
    const person = find(id);
    expect(person.display_name).toBe(name);
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Jacquet's three named employers remain separate earlier roles", async ({ page }) => {
  const person = find("23b2eaf9-e57a-5e96-be24-1b6e81549f7f");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(new Set(person.other_pre_oss_affiliations.map((role) => role.organization_id)).size).toBe(3);
  expect(person.other_pre_oss_affiliations.every((role) => role.claim_confidence === "high"
    && role.temporal_basis === "documented_prewar" && role.relationship_type === "employment")).toBe(true);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("New York Evening Mail", { exact: true }).first()).toBeVisible();
});

test("Jaeckel's school and unnamed publishing work do not become named employers", async ({ page }) => {
  const person = find("735c30f9-9995-526e-835c-6a595811c7a6");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "student", end_date: "1938" }),
    expect.objectContaining({ relationship_type: "employment", organization_id: null, occupation: "Publishing work" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /Memorials: Theodore Ridgway Jaeckel/ }).first()).toBeVisible();
});

test("Jalichandra and Jamieson show what is dated and what remains uncertain", async ({ page }) => {
  const thai = find("fda254dc-2554-5e12-978e-b77e9916cdd9");
  expect(thai.name_variants).toContain("Nitthiphat Chalichan");
  expect(thai.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "student", organization_id: null, claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  }]);
  const ballard = find("e699e78d-a786-559a-807a-38072c6a0740");
  expect(ballard.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Photographer", organization_id: null, claim_confidence: "medium", start_date: "1942-09-19",
  }]);
  for (const person of [thai, ballard]) {
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${thai.person_id}/`);
  await expect(page.getByRole("link", { name: /Thai Students in America Who Volunteered/ }).first()).toBeVisible();
});

test("name conflicts and the 1946 observation do not produce occupations", () => {
  for (const id of [
    "e3fd938a-cc67-5a13-935d-bdc5e927d421", // Amadeo C Jacovino
    "889ab9aa-8812-5fcf-a40b-3ca7d7d53afe", // Casimir R Jagieniak
    "63676b47-14f4-5dbd-be05-2808766f75d8", // Helen A James
    "257b4554-c146-5c46-a0ac-7feabb9b3ff2", // Johnnie F James
  ]) {
    const person = find(id);
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});
