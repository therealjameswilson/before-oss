import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const profiles = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = profiles().find((candidate) => candidate.person_id === id);
  if (!profile) throw new Error(`Missing public profile ${id}`);
  return profile;
}

test("All page 190 filings have first research dispositions", () => {
  const people = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 190));
  const rows = people.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 190));
  expect(rows).toHaveLength(46);
  expect(people).toHaveLength(46);
  expect(people.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Captain John Hamilton’s old link still resolves to Hayden with both rows", async ({ page }) => {
  const canonical = "f02c5c3b-b8ff-5cb8-990d-3735dbbe0e19";
  const former = "f070df1c-6d1d-552e-8272-257acc64d78c";
  const hayden = person(canonical);
  expect(profiles().some((profile) => profile.person_id === former)).toBe(false);
  expect(hayden.source_records.map((row) => row.pdf_page)).toEqual(expect.arrayContaining([190, 199]));
  expect(hayden.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Paramount Pictures", relationship_type: "employment",
  }));
  expect(hayden.last_civilian_pre_service.some((row) => row.organization_name_as_found === "Paramount Pictures")).toBe(false);
  await page.goto(`./people/${former}/`);
  await expect(page).toHaveURL(new RegExp(`/before-oss/people/${canonical}/$`));
  await expect(page.locator("main")).toContainText("Paramount Pictures");
});

test("The two Hamblet filings do not share assignments", () => {
  expect(person("c7b2f044-9e84-5e2e-8eaa-cba01581d249").immediate_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({ relationship_type: "military_assignment" }),
  );
  const other = person("29c7da2e-247a-5b36-b377-22fb73422646");
  expect(other.immediate_pre_oss_affiliations).toEqual([]);
  expect(other.last_civilian_pre_service).toEqual([]);
});

test("Book and university leads are not presented as prior employment", async ({ page }) => {
  const winifred = person("aafafa06-15f6-5981-ba06-d1ce48c71425");
  const ernest = person("8c094ea4-f894-5951-a329-a88ff12a69bf");
  for (const profile of [winifred, ernest]) {
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.immediate_pre_oss_affiliations).toEqual([]);
    expect(profile.last_civilian_pre_service).toEqual([]);
    expect(profile.other_pre_oss_affiliations).toEqual([]);
    expect(profile.archival_file.reviewed).toBe(false);
  }
  await page.goto(`./people/${ernest.person_id}/`);
  await expect(page.locator("h1")).toContainText("Ernest Joseph Hamburger");
});
