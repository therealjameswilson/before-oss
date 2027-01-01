import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function exact(name: string): PersonProfile {
  const matches = people.filter((profile) => profile.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Cecilia Zung has three earlier employers and a separately qualified postal role", async ({ page }) => {
  const p = exact("Cecilia S Zung");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  for (const org of ["McTyeire High School", "Wang Yu-Ling Law Firm", "Permanente Metals Corporation"]) {
    await expect(page.getByRole("link", { name: org, exact: true }).first()).toBeVisible();
  }
  await expect(page.getByText("U.S. Postal Censor and Senior Translator", { exact: true }).first()).toBeVisible();
});

test("Angelo Zurlo's Treasury employer is separate from the immediate Army affiliation", async ({ page }) => {
  const p = exact("Angelo A Zurlo");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(1);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "United States Army", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Federal Bureau of Narcotics", exact: true }).first()).toBeVisible();
  await expect(page.getByText(/Narcotic Division of the Treasury Department/i).first()).toBeVisible();
  const chronology = page.locator("details").filter({ hasText: /predates formal OSS organization/i }).first();
  await chronology.locator("summary").click();
  await expect(chronology.getByText(/predates formal OSS organization/i)).toBeVisible();
});

test("later oil-related patent is not a pre-OSS employer", async ({ page }) => {
  const p = exact("Maurice J Zubkoff");
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Cornell University", exact: true }).first()).toBeVisible();
  await page.goto("./oil-companies/");
  await expect(page.getByRole("link", { name: p.display_name, exact: true })).toHaveCount(0);
});
