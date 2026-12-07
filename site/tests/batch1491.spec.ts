import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stuehrmann's named school is distinct from an unspecified stock-clerk employer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Raymond E Stuehrmann")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Monrovia-Arcadia-Duarte High School", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Monrovia-Arcadia-Duarte High School");
  await expect(page.locator('a[href$="MHS%201941%201.pdf#page=33"]').first()).toBeVisible();
});

test("the two Studler profiles do not repeat a distillery or invent a company", async ({ page }) => {
  const rows = people().filter(x => x.display_name === "Andre Studler");
  expect(rows).toHaveLength(2);
  const linked = rows.find(x => x.identity_status === "high_confidence")!;
  const pending = rows.find(x => x.identity_status === "ambiguous")!;
  expect(linked.last_civilian_pre_service).toHaveLength(0);
  expect(linked.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Distillery worker (reported)", canonical_organization: null, employer_name_status: "unnamed" }),
    expect.objectContaining({ role_title: "Cognac distilling in Charente (reported)", canonical_organization: null }),
  ]));
  expect(pending.other_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${pending.person_id}/`))?.status()).toBe(200);
  await expect(page.locator('a[href$="/C9975205"]').first()).toBeVisible();
});
