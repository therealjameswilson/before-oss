import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter(person => person.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Bruno and Mario Zamparo have separate, sourced paths into OSS", async ({ page }) => {
  const bruno = exact("Bruno G Zamparo"), mario = exact("Mario Zamparo");
  expect(bruno.person_id).not.toEqual(mario.person_id);
  expect(bruno.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(mario.immediate_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${bruno.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("Army Quartermaster basic trainee", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Minutes of personnel interviews in Italy: Bruno Zamparo", exact: true }).first()).toBeVisible();
  expect((await page.goto(`./people/${mario.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Mario Zamparo", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Bastia personnel interviews: Mario Zamparo", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Army Quartermaster basic trainee", { exact: true })).toHaveCount(0);
});

test("the indexed Zbeig profile distinguishes radio school from civilian employment", async ({ page }) => {
  const person = exact("Joseph S Zbeig");
  expect(person.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "U.S. Navy Radio Training School at Northwestern", relationship_type: "military_assignment" }),
  ]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Joseph S Zbeig", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Minutes of personnel interviews in Italy: Joseph S. Zbieg", exact: true }).first()).toBeVisible();
});
