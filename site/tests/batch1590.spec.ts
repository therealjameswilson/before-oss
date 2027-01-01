import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function find(name: string): PersonProfile {
  const matches = people.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Richardson Wood's cited Fortune employment is earlier, not immediate or last civilian", async ({ page }) => {
  const wood = find("Richardson K Wood");
  expect(wood.identity_status).toBe("high_confidence");
  expect(wood.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(wood.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${wood.person_id}/`);
  await expect(page.getByRole("heading", { name:"Fortune magazine" })).toBeVisible();
  await expect(page.getByRole("link", { name:"FORTUNE, February 1941 masthead" }).first())
    .toHaveAttribute("href", "https://fortune.com/1941/02/01/magazine-masthead-february-1941/");
  await expect(page.getByRole("link", { name:"Richardson King Wood Collection: inventory" })).toBeVisible();
});

test("Philip Wood's checked locator does not override his identity conflict", async ({ page }) => {
  const wood = find("Philip H Wood");
  expect(wood.identity_status).toBe("conflicting");
  expect(wood.research_status).toBe("conflicting_sources");
  expect(wood.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233535", reviewed:false }));
  await page.goto(`./people/${wood.person_id}/`);
  await expect(page.getByRole("link", { name:"NAID 203233535" }))
    .toHaveAttribute("href", "https://catalog.archives.gov/id/203233535");
});

test("William Woodard's earlier Army category is student without an attributed employer", async ({ page }) => {
  const woodard = find("William L Woodard");
  expect(woodard.research_status).toBe("occupation_only_found");
  expect(woodard.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${woodard.person_id}/`);
  await expect(page.getByText("Student (Army civilian category)", { exact:true }).first()).toBeVisible();
  await expect(page.getByText("actor or actress", { exact:true })).toHaveCount(0);
});
