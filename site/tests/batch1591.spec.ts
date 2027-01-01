import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function find(name: string): PersonProfile {
  const matches = people.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Woodhouse's earlier study and British assignments are not employers or OSS transfers", async ({ page }) => {
  const woodhouse = find("Christopher M Woodhouse");
  expect(woodhouse.research_status).toBe("needs_temporal_review");
  expect(woodhouse.last_civilian_pre_service).toHaveLength(0);
  expect(woodhouse.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(woodhouse.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"New College, Oxford", relationship_type:"student" }),
    expect.objectContaining({ canonical_organization:"Royal Artillery", relationship_type:"military_assignment" }),
  ]));
  await page.goto(`./people/${woodhouse.person_id}/`);
  await expect(page.getByRole("heading", { name:"Royal Artillery", exact:true })).toBeVisible();
});

test("Woolley's COI attachment is qualified and separate from his parent service", async ({ page }) => {
  const woolley = find("H.G.A. Woolley");
  expect(woolley.last_civilian_pre_service).toHaveLength(0);
  expect(woolley.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"Office of the Coordinator of Information",
      relationship_type:"government_assignment", claim_confidence:"medium" }),
  ]));
  expect(woolley.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"Royal Navy" }),
  ]));
  await page.goto(`./people/${woolley.person_id}/`);
  await expect(page.getByRole("heading", { name:"Office of the Coordinator of Information" })).toBeVisible();
  await expect(page.getByText(/prints B\.G\.A\./).first()).toBeVisible();
});

test("Woodland's file locator is retained without accepting the Army identity", async ({ page }) => {
  const woodland = find("Louis K Woodland");
  expect(woodland.identity_status).toBe("conflicting");
  expect(woodland.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233556", reviewed:false }));
  await page.goto(`./people/${woodland.person_id}/`);
  await expect(page.getByRole("link", { name:"NAID 203233556" }))
    .toHaveAttribute("href","https://catalog.archives.gov/id/203233556");
  await expect(page.getByText("student", { exact:true })).toHaveCount(0);
});
