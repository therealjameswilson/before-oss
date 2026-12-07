import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stuckwish's station employment is independent of Army dates", async ({ page }) => {
  const p = people().find(x => x.display_name === "Milburn Stuckwish")!;
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "WSOY", relationship_type: "employment", end_date: null,
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Signal Corps", start_date: null, end_date: null,
    claim_confidence: "medium",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Chief engineer; reported technical supervisor");
  await expect(page.locator('a[href$="1939-12-01-BC.pdf#page=48"]').first()).toBeVisible();
});

test("Struwe's Manchester association and bricklaying do not become employers", async ({ page }) => {
  const p = people().find(x => x.display_name === "Walter Struwe")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Bricklayer; earlier building-trades apprentice", canonical_organization: null }),
    expect.objectContaining({ canonical_organization: "Free German League of Culture", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Free German League of Culture");
});

test("both Richard Stuart profiles stay public without claiming the school", async ({ page }) => {
  const rows = people().filter(x => x.display_name === "Richard Stuart");
  expect(rows).toHaveLength(2);
  for (const p of rows) {
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.identity_status).toBe("ambiguous");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    await expect(page.locator("main h1")).toContainText("Richard Stuart");
  }
});
