import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const onPage = (n: number) => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(person => person.source_records.some(record => record.pdf_page === n));
const profile = (n: number, name: string) => {
  const person = onPage(n).find(person => person.display_name === name);
  if (!person) throw new Error(`Missing ${name} from the page ${n} snapshot.`);
  return person;
};

test("pages 121 and 146 preserve every printed original and both duplicate pairs", () => {
  for (const page of [121, 146]) {
    expect(onPage(page).flatMap(person => person.source_records.filter(record => record.pdf_page === page)))
      .toHaveLength(46);
  }
  for (const name of ["George J Donish", "John L Donnelly"]) {
    const sameName = onPage(121).filter(person => person.display_name === name);
    expect(new Set(sameName.map(person => person.person_id)).size).toBe(2);
    expect(sameName.every(person => person.manual_review_required)).toBeTruthy();
  }
});

test("Domke's school placement and class are separate and neither is a named employer", async ({ page }) => {
  const domke = profile(121, "Paul C Domke");
  expect(domke.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Ming I Middle School", relationship_type: "professional_affiliation",
    claim_confidence: "high", start_date: "1937", end_date: "1939",
  }));
  expect(domke.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Carleton College", relationship_type: "student",
  }));
  expect(domke.other_pre_oss_affiliations.every(item => item.employer_name_status !== "named")).toBeTruthy();
  expect(domke.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(domke.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${domke.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Paul C Domke", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Ming I Middle School", exact: true }).first()).toBeVisible();
});

test("Fine's Treasury work is earlier and Harvard remains a fellowship", async ({ page }) => {
  const fine = profile(146, "Sherwood M Fine");
  expect(fine.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Department of the Treasury", relationship_type: "employment",
    employer_name_status: "named", claim_confidence: "high",
  }));
  expect(fine.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "professional_affiliation",
  }));
  expect(fine.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(fine.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${fine.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Sherwood M Fine", exact: true })).toBeVisible();
});

test("drilling and refinery discovery alone do not add people to Oil Companies", async ({ page }) => {
  const donnell = profile(121, "Lonnie L Donnell Jr.");
  expect(donnell.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: null, role_title: "Drillers, extraction of minerals and construction",
  }));
  await page.goto("./oil-companies/");
  for (const name of [donnell.display_name, "Frank F Fiore Jr."]) {
    await expect(page.getByRole("link", { name, exact: true })).toHaveCount(0);
  }
});
