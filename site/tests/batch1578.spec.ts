import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "840"));

function filing(name: string): PersonProfile {
  const hits = box.filter(p => p.display_name === name);
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("Codebook observations describe only a trade group", async ({ page }) => {
  expect(box).toHaveLength(36);
  for (const [name, occupation] of [
    ["Harold P Williams", "meatcutter outside slaughtering and packing houses"],
    ["Peter W Williams", "machine-shop and related occupations, not elsewhere classified"],
  ]) {
    const p = filing(name);
    expect(p.research_status).toBe("occupation_only_found");
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
      occupation, temporal_basis: "temporal_relation_uncertain", end_date: null,
      canonical_organization: null,
    })]);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    await expect(page.getByRole("heading", { name, level: 1 })).toBeVisible();
  }
});

test("Ian's NBC reporting neither implies Army service nor a direct OSS transition", async ({ page }) => {
  const p = filing("Ian Wythe Williams");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "National Broadcasting Company", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "United States Embassy in Paris", relationship_type: "government_assignment" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "The Billboard, January 17, 1942" }).first()).toBeVisible();
});

test("Wartime identity evidence and postwar cards cannot invent a prior employer", async ({ page }) => {
  const p = filing("Lansing Williams");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.research_status).toBe("requires_archival_review");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  for (const name of ["Milton D Williams", "Oscar C Williams", "Norman Williams"]) {
    expect(filing(name).other_pre_oss_affiliations).toHaveLength(0);
  }
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Istanbul Intrigues" }).first()).toBeVisible();
});
