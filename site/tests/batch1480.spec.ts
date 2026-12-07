import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("the two Stenzel filings stay separate and post-OSS work is not a predecessor", async ({ page }) => {
  const matches = people().filter(p => p.display_name === "Joachim A Stenzel");
  expect(new Set(matches.map(p => p.person_id)).size).toBe(2);
  for (const p of matches) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("main")).toContainText("after OSS dissolution");
  }
});

test("the Barry Stern and Barry Steen dossiers do not inherit the shared Army card", async ({ page }) => {
  const matches = people().filter(p => /^Barry (Stern|Steen)$/.test(p.display_name));
  expect(new Set(matches.map(p => p.person_id)).size).toBe(2);
  for (const p of matches) {
    expect(p.identity_status).toBe("conflicting");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("main")).not.toContainText("Insurance clerks");
  }
});

test("Stern's Reserve intake does not date active duty or the civilian job", async ({ page }) => {
  const person = people().find(p => p.display_name === "Aaron R Stern")!;
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Enlisted Reserve Corps intake", relationship_type: "military_assignment", end_date: null,
  }));
  await page.goto(`./people/${person.person_id}/`);
  const main = page.locator("main");
  await expect(main).toContainText("Manufacturing foreman is a category, not a firm");
  await expect(main).toContainText("active duty reporting date unknown");
});
