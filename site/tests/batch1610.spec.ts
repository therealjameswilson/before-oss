import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function named(name: string): PersonProfile {
  const same = people.filter((p) => p.display_name === name);
  expect(same).toHaveLength(1);
  return same[0];
}

test("the Detroit court is earlier employment and Fifth Army is the immediate affiliation", async ({ page }) => {
  const p = named("Edward J Church");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["military_assignment"]);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Recorder’s Court of the City of Detroit", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "U.S. Fifth Army", exact: true }).first()).toBeVisible();
});

test("a documented federal employer and an unresolved translated bank name are different outcomes", async ({ page }) => {
  const forest = named("Alvin Lindsten");
  const bank = named("Sabri Appolini");
  expect(forest.identity_status).toBe("high_confidence");
  expect(forest.last_civilian_pre_service).toHaveLength(0);
  expect(bank.identity_status).toBe("conflicting");
  expect(bank.other_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${forest.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "United States Forest Service", exact: true }).first()).toBeVisible();
  expect((await page.goto(`./people/${bank.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: /Bank of Italy|Bank of America|Banca d/ })).toHaveCount(0);
});

test("school attendance and an unnamed editing job do not become named employers", async ({ page }) => {
  const student = named("Anthony Faga");
  const editor = named("Biagio M Corvio");
  expect(student.other_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["student"]);
  expect(editor.other_pre_oss_affiliations.some((a) => a.relationship_type === "employment")).toBe(false);
  expect((await page.goto(`./people/${student.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "City College of New York", exact: true }).first()).toBeVisible();
  expect((await page.goto(`./people/${editor.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("Editor of an Italian-language weekly", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Middletown Bulletin", exact: true })).toHaveCount(0);
});
