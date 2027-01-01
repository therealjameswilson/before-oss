import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "848"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wittausch's dated FHA job is earlier employment, not a direct transfer", async ({ page }) => {
  expect(box).toHaveLength(17);
  const person = filing("William K Wittausch");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Federal Housing Administration", relationship_type: "employment", end_date: null }),
  ]));
  expect((await page.goto(`./people/${person.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Federal Housing Administration", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Insured Mortgage Portfolio, vol\. 7/ }).first()).toBeVisible();
});

test("the Wittman filings distinguish student research and employment before the first draft", async ({ page }) => {
  const margaret = filing("Margaret Wittman");
  expect(margaret.identity_status).toBe("probable");
  expect(margaret.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "American School of Classical Studies at Athens", relationship_type: "student", publication_status: "publish_qualified" }),
  ]));
  expect(margaret.last_civilian_pre_service).toHaveLength(0);
  const otto = filing("Otto Wittman Jr.");
  expect(otto.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(otto.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "The Hyde Collection" }),
  ]);
  expect(otto.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Portland Art Museum", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "U.S. Army Air Forces Air Transport Command", relationship_type: "military_assignment" }),
  ]));
  expect((await page.goto(`./people/${margaret.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "American School of Classical Studies at Athens", exact: true }).first()).toBeVisible();
});

test("an unresolved directory namesake and a later OSS rank are not presented as pre-OSS jobs", async ({ page }) => {
  const wixon = filing("Edna L Wixon");
  expect(wixon.identity_status).toBe("unresolved");
  expect(wixon.identity_evidence).not.toContain("The Short Line");
  expect(wixon.other_pre_oss_affiliations).toHaveLength(0);
  const wludyka = filing("Peter S Wludyka");
  expect(wludyka.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", role_title: "Army service; recruited in Cairo for OSS Services" }),
  ]);
  expect((await page.goto(`./people/${wixon.person_id}/`))?.status()).toBe(200);
  await expect(page.getByText(/The Short Line Inc\./)).toHaveCount(0);
});
