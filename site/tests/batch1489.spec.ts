import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stritman has three distinct library, education and professional affiliations", async ({ page }) => {
  const p = people().find(x => x.display_name === "Harry R Stritman")!;
  expect(p.identity_status).toEqual("high_confidence");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Minneapolis Public Library", relationship_type: "employment", end_date: null }),
    expect.objectContaining({ canonical_organization: "University of Minnesota", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "American Library Association", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Minneapolis Public Library");
  await expect(page.locator('a[href$="Official_Bulletin_1941.pdf#page=93"]').first()).toBeVisible();
});

test("Strimenos's last civilian café and Guard entry remain separate from immediate Army affiliation", async ({ page }) => {
  const p = people().find(x => x.display_name === "Theophanes G Strimenos")!;
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "U.S. Army", relationship_type: "military_assignment",
  }));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: null, employer_name_status: "unnamed", end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Alabama National Guard", start_date: "1940-11-25",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("U.S. Army service before OSS; final unit unstated");
});

test("a research lead cannot supply a precise work end or a company", () => {
  const snapshot = people();
  const strobl = snapshot.find(x => x.display_name === "Anthony J Strobl")!;
  expect(strobl.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Walt Disney Studios", start_date: "1938-12", end_date: null,
  }));
  const stromsheim = snapshot.find(x => x.display_name === "Birger Stromsheim")!;
  expect(stromsheim.last_civilian_pre_service).toHaveLength(0);
  expect(stromsheim.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", canonical_organization: null, claim_confidence: "medium",
  }));
});
