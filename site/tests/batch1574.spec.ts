import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "836"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Diplomatic employment and an immediate COI loan are separate", async ({ page }) => {
  expect(box).toHaveLength(44);
  const p = filing("John C Wiley");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "Coordinator of Information", relationship_type: "government_assignment",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "United States Department of State", relationship_type: "employment", end_date: null,
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "John C Wiley" })).toBeVisible();
  await expect(page.getByRole("link", { name: "War Report of the OSS, Volume I" }).first()).toBeVisible();
});

test("Contemporaneous museum roles do not acquire invented end dates", () => {
  const wilbur = filing("C. Martin Wilbur");
  expect(wilbur.immediate_pre_oss_affiliations[0]).toMatchObject({
    canonical_organization: "Field Museum of Natural History", end_date: null,
  });
  const wieschhoff = filing("Heinrich A Wieschhoff");
  expect(wieschhoff.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(wieschhoff.last_civilian_pre_service).toHaveLength(0);
  expect(wieschhoff.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    canonical_organization: "Afrika-Archiv, University of Frankfurt", relationship_type: "employment",
  })]));
});

test("A dated post-OSS category remains outside the Wigner profile", async ({ page }) => {
  const p = filing("Robert J Wigner");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect(p.research_status).toBe("requires_archival_review");
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Robert J Wigner" })).toBeVisible();
  await expect(page.getByText(/stenographer or typist/i)).toHaveCount(0);
});

test("The methodology links to the individual-file search and ordering instructions", async ({ page }) => {
  await page.goto("./methodology/");
  await expect(page.getByRole("link", { name: "OSS personnel-file series in the National Archives Catalog" }))
    .toHaveAttribute("href", "https://catalog.archives.gov/id/1593270");
  await expect(page.getByRole("link", { name: "National Archives guide" }))
    .toHaveAttribute("href", "https://www.archives.gov/research/military/ww2/oss/personnel-files.html");
  await expect(page.getByText(/23,973 Catalog descriptions/)).toBeVisible();
});
