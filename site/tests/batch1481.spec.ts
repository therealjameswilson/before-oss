import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Standard Oil is a qualified client affiliation, not a named employer for Harley Stevens", async ({ page }) => {
  const p = people().find(p => p.display_name === "Harley C Stevens")!;
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "Standard Oil Company of California", relationship_type: "professional_affiliation",
      claim_confidence: "medium",
    }),
    expect.objectContaining({ canonical_organization: "Pillsbury Madison & Sutro", relationship_type: "employment" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Law-firm assignment to an oil-company client");
  await page.goto("./oil-companies/");
  await expect(page.getByRole("heading", { name: "People who worked for oil companies", level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "Harley C Stevens", exact: true })).toHaveCount(0);
});

test("the David Stern student code and Reserve card do not supply school or active reporting dates", () => {
  const p = people().find(p => p.display_name === "David S Stern")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Enlisted Reserve Corps intake", start_date: "1942-12-13", end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", canonical_organization: null, end_date: null,
  }));
});
