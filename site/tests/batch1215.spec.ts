import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let profiles: PersonProfile[] | undefined;
const onPage = (n: number) =>
  (profiles ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter(person => person.source_records.some(record => record.pdf_page === n));
const find = (n: number, name: string) => {
  const person = onPage(n).find(person => person.display_name === name);
  if (!person) throw new Error(`Missing ${name} from printed page ${n}.`);
  return person;
};

test("pages 122–124 preserve originals without merging same-name Downey filings", () => {
  for (const page of [122, 123, 124]) {
    expect(onPage(page).flatMap(person =>
      person.source_records.filter(record => record.pdf_page === page))).toHaveLength(46);
  }
  expect(find(123, "Doyle V Downey").person_id).not.toBe(find(124, "Doyle V Downey").person_id);
  expect(new Set(onPage(124).filter(person => person.display_name === "Millard P Downey")
    .map(person => person.person_id)).size).toBe(2);
});

test("Downs’s press job is earlier employment; Doyle’s schooling is not", async ({ page }) => {
  const downs = find(124, "Kenneth T Downs");
  expect(downs.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "International News Service", relationship_type: "employment",
    employer_name_status: "named", claim_confidence: "high",
  }));
  expect(downs.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(downs.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${downs.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Kenneth T Downs", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "International News Service", exact: true }).first()).toBeVisible();
  const doyle = find(124, "David W Doyle");
  expect(doyle.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Gresham's School", relationship_type: "student",
    claim_confidence: "medium", start_date: "1938", end_date: "1942",
  }));
  expect(doyle.other_pre_oss_affiliations.every(item => item.employer_name_status !== "named")).toBeTruthy();
});

test("Dougherty’s society roll and Dow’s authorship stay separate from employer claims", () => {
  const dougherty = find(123, "Verda M Dougherty");
  expect(dougherty.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Chi Upsilon, Epsilon Chapter",
    relationship_type: "professional_affiliation", claim_confidence: "medium",
  }));
  const dow = find(123, "Roger Dow");
  expect(dow.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "The Russian Review", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "American Defense, Harvard Group", relationship_type: "professional_affiliation" }),
  ]));
  for (const person of [dougherty, dow]) {
    expect(person.other_pre_oss_affiliations.every(item => item.employer_name_status !== "named")).toBeTruthy();
  }
});
