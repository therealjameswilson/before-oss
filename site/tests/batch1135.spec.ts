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

test("all page-225 rows have outcomes and near-name groups remain separate", () => {
  const group = profiles().flatMap((p) => p.source_records
    .filter((r) => r.pdf_page === 225).map(() => p));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  const ayus = group.filter((p) => p.display_name.startsWith("Ayus "));
  expect(new Set(ayus.map((p) => p.person_id)).size).toBe(2);
  expect(ayus.every((p) => p.other_pre_oss_affiliations.length === 0)).toBe(true);
});

test("Isaacson's legal practice names no employer and Army affiliation is separate", async ({ page }) => {
  const person = find("92810c8d-aab9-542d-b89f-dc83ab3c483f");
  expect(person.immediate_pre_oss_affiliations).toMatchObject([
    { canonical_organization: "United States Army", relationship_type: "military_assignment" },
  ]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ occupation: "Lawyer", organization_id: null }),
    expect.objectContaining({ canonical_organization: "Harvard Law School", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Out from the Cold" }).first()).toBeVisible();
});

test("Iron Moccasin retains both qualified occupations but no workplace", async ({ page }) => {
  const person = find("3209db7b-b524-5c5b-bd1f-5df21873b822");
  expect(person.display_name).toBe("Leonard Iron Moccasin");
  expect(person.other_pre_oss_affiliations).toHaveLength(2);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ occupation: "Electrician", organization_id: null, claim_confidence: "medium" }),
    expect.objectContaining({ occupation: "High school teacher", organization_id: null, claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Instructing for Dangerous Missions" }).first()).toBeVisible();
});

test("Iselin's two educational roles do not become employers", async ({ page }) => {
  const person = find("48d1e69c-03d0-587e-9df1-48a0e63b39b3");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Foxcroft School", relationship_type: "student", end_date: "1939" }),
    expect.objectContaining({ canonical_organization: "Sarah Lawrence College", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Barbara Iselin Sears obituary" }).first()).toBeVisible();
});
