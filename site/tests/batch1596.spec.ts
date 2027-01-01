import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function find(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Yarrow's private practice and dated district attorney transition stay separate", async ({ page }) => {
  const person = find("Bernard Yarrow");
  expect(person.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "New York County District Attorney's Office" }),
  ]));
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "self_employment", role_title: "Attorney in private practice" }),
  ]));
  const response = await page.goto(`./people/${person.person_id}/`);
  expect(response?.status()).toBe(200);
  await expect(page.getByText("Attorney in private practice", { exact: true }).first()).toBeVisible();
});

test("Yavis keeps the printed name and the documented candidate's education is qualified", async ({ page }) => {
  const person = find("Constantine C Yavis");
  expect(person.identity_status).toBe("probable");
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Syracuse University", relationship_type: "student", claim_confidence: "medium" }),
    expect.objectContaining({ canonical_organization: "Johns Hopkins University", relationship_type: "student", claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("heading", { name: person.display_name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /The Daily Iowan/ }).first()).toBeVisible();
});

test("Yamazaki's Manzanar role and Yamamoto's teaching are not asserted as payroll jobs", async ({ page }) => {
  const editor = find("Tomomasa Yamazaki");
  expect(editor.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Manzanar Free Press", relationship_type: "unknown", claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${editor.person_id}/`);
  await expect(page.getByRole("link", { name: /Manzanar newspaper history/ }).first()).toBeVisible();
  const teacher = find("Sannosuke Yamamoto");
  expect(teacher.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "professional_affiliation", role_title: "instructor of Japanese" }),
  ]));
});
