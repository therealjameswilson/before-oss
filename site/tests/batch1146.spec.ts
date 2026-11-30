import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const result = profiles().find((p) => p.person_id === id);
  if (!result) throw new Error(`Missing profile: ${id}`);
  return result;
}

test("every printed page 236 row keeps its own profile and case outcome", () => {
  const group = profiles().filter((p) => p.source_records.some((row) => row.pdf_page === 236));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 236))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  expect(group.filter((p) => p.display_name === "John H Jones").map((p) => p.archival_file.box)).toEqual(["381", "381"]);
  expect(find("8082be74-587b-5890-a3ba-2c574e8b22c1").display_name).toBe("Robert H Jones");
  expect(find("e6ae0ecb-85a3-514c-86d6-918b560292bb").display_name).toBe("Lucelle P Jones");
  expect(find("0d11cf7c-99ba-5aa0-ade8-7f6ca3ef5b00").source_records[0].notes_as_indexed).toBe("also AS");
});

test("1941 and early 1942 codes record work categories without named employers", () => {
  const leander = find("666308ee-6c26-5dfb-9678-04f401b2ae20");
  const ross = find("28770bae-fc85-5a87-9b3a-9fddf64a1b6e");
  expect(leander.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Sales clerk", start_date: "1941-01-27", organization_id: null,
    temporal_basis: "documented_prewar", claim_confidence: "high",
  }]);
  expect(ross.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Mechanic or repairer, not elsewhere classified", start_date: "1942-03-10", organization_id: null,
    temporal_basis: "documented_prewar", claim_confidence: "high",
  }]);
  for (const p of [leander, ross]) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
});

test("Ruth Jones's auxiliary status and civilian code remain separate and qualified", async ({ page }) => {
  const ruth = find("bd1cd7ef-941d-57e6-9474-1ae61f6c35ac");
  expect(ruth.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Women's Army Auxiliary Corps",
      relationship_type: "government_assignment", claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain", city: null }),
    expect.objectContaining({ occupation: "Stenographer or typist", organization_id: null,
      claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  expect(ruth.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(ruth.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${ruth.person_id}/`);
  await expect(page.getByRole("link", { name: "Women's Army Auxiliary Corps", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /An Act to establish a Women’s Army Auxiliary Corps/ }).first()).toBeVisible();
});

test("name conflicts and the unrelated aircraft crew leave their claims unassigned", () => {
  for (const id of ["e8172e4e-8a60-5345-8e96-f7b2c6537d2f", "477d4a5e-25f0-5c4e-9d00-f6683d75f77c"]) {
    const p = find(id);
    expect(p.research_status).toBe("conflicting_sources");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
  const john = find("2dbc471a-df4a-5c85-ad57-c83b5b6199ad");
  expect(john.research_status).toBe("needs_identity_review");
  expect(john.other_pre_oss_affiliations).toHaveLength(0);
});

test("the oil directory links Storrs's qualified work without listing his other roles", async ({ page }) => {
  const storrs = find("255b1730-c44c-5917-99b4-a2e0040dcc88");
  expect(storrs.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Oil Reclamation Company of Oklahoma", role_title: "President",
      relationship_type: "employment", start_date: "1923", end_date: "1927", publication_status: "publish_qualified" }),
    expect.objectContaining({ canonical_organization: "Industro-Matic Corporation of America", relationship_type: "professional_affiliation" }),
  ]));
  expect(storrs.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(storrs.last_civilian_pre_service).toHaveLength(0);
  await page.goto("./oil-companies/");
  const row = page.locator(".oil-directory__person").filter({ has: page.getByRole("link", { name: storrs.display_name, exact: true }) });
  await expect(row.getByRole("link", { name: "Oil Reclamation Company of Oklahoma", exact: true })).toBeVisible();
  await expect(row).toContainText("Qualified medium-confidence work claim");
  await expect(row).not.toContainText("Industro-Matic");
  await row.getByRole("link", { name: "Review claim-level evidence" }).click();
  await expect(page).toHaveURL(new RegExp(`${storrs.person_id}/#evidence$`));
  await expect(page.getByRole("link", { name: /Obituary Record of Graduates of the Undergraduate Schools/ }).first()).toBeVisible();
});
