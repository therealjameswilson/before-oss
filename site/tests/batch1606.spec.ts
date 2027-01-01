import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function exact(name: string): PersonProfile {
  const matches = people.filter((p) => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("the two academic jobs are citable but not labeled as transfers", async ({ page }) => {
  for (const [name, employer] of [
    ["Waldemar B Campbell", "University of Wisconsin"],
    ["Donald M Leith", "Phillips Academy"],
  ]) {
    const p = exact(name);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    await expect(page.getByRole("link", { name: employer, exact: true }).first()).toBeVisible();
    await expect(page.getByRole("heading", { name: "Evidence and citations" })).toBeVisible();
  }
});

test("Nicotri's employer and advisory affiliation are distinct", async ({ page }) => {
  const p = exact("Franko M Nicotri");
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Essex College (historical institution not yet identified)", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Prudential Insurance Company of America", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Adviser on Italian documents", { exact: true }).first()).toBeVisible();
  expect(p.last_civilian_pre_service).toHaveLength(0);
});

test("the union and textile employers are presented only as disputed", async ({ page }) => {
  for (const [name, disputed] of [
    ["Salvatore T Principato", /Amalgamated Clothing Workers of America/i],
    ["Philip G Lovell", /Wellington Sears/i],
  ] as const) {
    const p = exact(name);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    const conflicts = page.getByRole("region", { name: "Evidence conflicts" });
    await expect(conflicts).toBeVisible();
    await expect(conflicts.getByText(disputed).first()).toBeVisible();
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});
