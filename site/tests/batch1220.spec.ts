import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let profiles: PersonProfile[] | undefined;
const onPage = (n: number) =>
  (profiles ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter(person => person.source_records.some(record => record.pdf_page === n));
const find = (name: string) => {
  const person = onPage(126).find(person => person.display_name === name);
  if (!person) throw new Error(`Missing ${name} from printed page 126.`);
  return person;
};

test("page 125 and page 126 preserve every original and uncertain duplicates", () => {
  for (const number of [125, 126]) {
    expect(onPage(number).flatMap(person =>
      person.source_records.filter(record => record.pdf_page === number))).toHaveLength(46);
  }
  for (const name of ["William Duff", "Jeanne S Duiker", "Stevens Dukson"]) {
    expect(new Set(onPage(126).filter(person => person.display_name === name)
      .map(person => person.person_id)).size).toBe(2);
  }
  expect(find("Jeanne Duker").person_id).not.toBe(find("Jeanne S Duiker").person_id);
});

test("the Duffield letter links a qualified earlier job, not a last civilian employer", async ({ page }) => {
  const person = find("Kathleen A Duffield");
  expect(person.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Gregory Zilboorg (secretarial office)", relationship_type: "employment",
    employer_name_status: "named", claim_confidence: "medium",
  }));
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Kathleen A Duffield", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Gregory Zilboorg (secretarial office)", exact: true }).first()).toBeVisible();
});

test("wartime service is qualified without inferring the preceding unit", async ({ page }) => {
  const dufrene = find("Roley J Dufrene");
  const dukas = find("Alexander N Dukas");
  for (const [person, organization] of [
    [dufrene, "120th Infantry Regiment, U.S. Army"],
    [dukas, "United States Army"],
  ] as const) {
    expect(person.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: organization, relationship_type: "military_assignment",
      claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
    }));
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
  expect(dukas.other_pre_oss_affiliations.some(item =>
    item.canonical_organization?.includes("Coast Artillery"))).toBeFalsy();
  await page.goto(`./people/${dufrene.person_id}/`);
  await expect(page.getByRole("heading", { name: "Other documented affiliations and occupations" })).toBeVisible();
});
