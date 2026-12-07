import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());
const board = "Board of Foreign Missions of the Presbyterian Church in the U.S.A.";

test("the documented missionary role links to a browsable historical organization", async ({ page }) => {
  const lucy = people().find(p => p.display_name === "Lucy Starling")!;
  const mission = lucy.other_pre_oss_affiliations.find(a => a.canonical_organization === board)!;
  expect(mission).toMatchObject({ claim_confidence: "high", relationship_type: "employment",
    immediate_pre_oss: false, last_civilian_pre_service: false });
  await page.goto(`./people/${lucy.person_id}/`);
  await expect(page.getByRole("heading", { name: "Lucy Starling", exact: true, level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "Guide to the Lucy Starling Papers", exact: false }).first()).toBeVisible();
  await page.getByRole("link", { name: board, exact: true }).first().click();
  await expect(page.getByRole("heading", { name: board, exact: true, level: 1 })).toBeVisible();
});

test("earlier civilian work, Army intake and unresolved duplicate filings stay distinct", () => {
  const profiles = people();
  const joshua = profiles.find(p => p.display_name === "Joshua Starr")!;
  expect(joshua.identity_status).toBe("high_confidence");
  expect(joshua.last_civilian_pre_service).toHaveLength(0);
  expect(joshua.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(joshua.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1943-11-06",
  }));
  const rog = profiles.filter(p => p.display_name === "Roger S Starr");
  expect(new Set(rog.map(p => p.person_id)).size).toBe(2);
  expect(rog.every(p => p.identity_status === "ambiguous" && p.claims.length === 0)).toBe(true);
});
