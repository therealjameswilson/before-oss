import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function named(name: string): PersonProfile {
  const matches = people.filter((p) => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Bourgoin’s documented oil-company job is listed without including the same-surname filing", async ({ page }) => {
  const profile = named("Henry E Bourgoin");
  expect(profile.identity_status).toBe("high_confidence");
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto("./oil-companies/"))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Lucien J Bourgein", exact: true })).toHaveCount(0);
  const link = page.getByRole("link", { name: profile.display_name, exact: true });
  await expect(link).toBeVisible();
  await link.click();
  await expect(page.getByRole("link", { name: "Socony-Vacuum Oil Company", exact: true }).first()).toBeVisible();
});

test("McAdoo’s Justice work is earlier and Naval Intelligence is the immediate affiliation", async ({ page }) => {
  const profile = named("Dale McAdoo");
  expect(profile.immediate_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["government_assignment"]);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto(`./people/${profile.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Office of Naval Intelligence", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "United States Department of Justice", exact: true }).first()).toBeVisible();
});

test("Youth Administration work and college attendance are not classified as employers", async ({ page }) => {
  const lopresto = named("Benjamin Lopresto");
  const grant = named("Hamilton L Grant");
  expect(lopresto.other_pre_oss_affiliations.find((a) =>
    a.canonical_organization === "National Youth Administration")?.relationship_type).toBe("unknown");
  expect(grant.other_pre_oss_affiliations.find((a) =>
    a.canonical_organization === "Trinity College")?.relationship_type).toBe("student");
  expect((await page.goto(`./people/${lopresto.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "National Youth Administration", exact: true }).first()).toBeVisible();
  expect((await page.goto(`./people/${grant.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Trinity College", exact: true }).first()).toBeVisible();
});
