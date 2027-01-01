import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter(profile => profile.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Zdrojewski's pre-service studies do not inherit the postwar Bethlehem Steel job", async ({ page }) => {
  const person = exact("Eugene J Zdrojewski");
  expect(person.identity_status).toBe("confirmed");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /St\. Mary's College \(Orchard Lake\)/ }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Hutchinson-Central High School", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Bethlehem Steel", exact: true })).toHaveCount(0);
});

test("Zibell's dated CBS association stays qualified and neither immediate nor last civilian", async ({ page }) => {
  const person = exact("Serge Zibell");
  expect(person.identity_status).toBe("probable");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Columbia Broadcasting System", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Foreign-language announcer (probable match)", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Movie-Radio Guide, May 9–15, 1942", exact: true }).first()).toBeVisible();
});
