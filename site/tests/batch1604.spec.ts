import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter((profile) => profile.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Zippin's identity discrepancy does not assign the mathematician's employers", async ({ page }) => {
  const p = exact("Leopold Zippin");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  await expect(page.getByText("Lawyer or judge category", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Queens College", exact: true })).toHaveCount(0);
});

test("Theodore Zissu's industrial affiliation is not transferred to Jean or labeled as employment", async ({ page }) => {
  const theodore = exact("Theodore B Zissu"), jean = exact("Jean B Zissu");
  expect(theodore.person_id).not.toBe(jean.person_id);
  expect(theodore.last_civilian_pre_service).toHaveLength(0);
  expect(theodore.immediate_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${theodore.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Industria Romana Mecanica si Chimica S.A.", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Participant in industrial negotiations; asserted shareholder", { exact: true }).first()).toBeVisible();
  expect((await page.goto(`./people/${jean.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Industria Romana Mecanica si Chimica S.A.", exact: true })).toHaveCount(0);
});
