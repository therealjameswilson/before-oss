import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Sulloway's historical Concord firm is distinct from Harvard study", async ({ page }) => {
  const p = people().find(x => x.display_name === "Alvah W Sulloway")!;
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Sulloway, Piper, Jones, Hollis & Godfrey", relationship_type: "employment",
    end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Harvard College", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Harvard Law School", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="1946-05-07-sulloway"]').first()).toBeVisible();
  await expect(page.locator('a[href*="RS24855_Sulloway_Alvah_Papers_2007-035.pdf"]').first()).toBeVisible();
});

test("Amache listings show planned leave without inventing the first OSS day", async ({ page }) => {
  const rows = people().filter(x => ["Mercedes Sumi", "Shingo Sumi"].includes(x.display_name));
  expect(rows).toHaveLength(2);
  for (const p of rows) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: "Granada Relocation Center (Amache)", relationship_type: "unknown", end_date: null,
    }));
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator('a[href$="01249806ta.pdf#page=85"]').first()).toBeVisible();
    await expect(page.locator("main")).toContainText("prospective employer");
  }
});

test("Konthi's university work is distinct from his degree and the ministry start stays disputed", async ({ page }) => {
  const p = people().find(x => x.display_name === "Konthi Suphamonkol")!;
  const university = "University of Moral and Political Sciences";
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: university, relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: university, relationship_type: "employment", role_title: "University staff member while studying" }),
    expect.objectContaining({ canonical_organization: "Ministry of Foreign Affairs, Siam", start_date: null }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href$="/frus1945v06/d930"]').first()).toBeVisible();
});
