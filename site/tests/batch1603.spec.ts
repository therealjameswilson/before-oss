import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter((profile) => profile.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Zielske's cited employer is Trojan Powder, not an oil employer or an immediate attachment", async ({ page }) => {
  const person = exact("William F Zielske Jr.");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Trojan Powder Company", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Zielske William F.", exact: true }).first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.status()).toBe(200);
  await expect(page.getByRole("region", { name: "Oil company work list" })
    .getByRole("link", { name: person.display_name, exact: true })).toHaveCount(0);
});

test("Zinn's grain work is visible but Kellogg is not shown as an employer", async ({ page }) => {
  const person = exact("Frederick W Zinn");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText("Grain milling and seed manufacture", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Kellogg/ })).toHaveCount(0);
});
