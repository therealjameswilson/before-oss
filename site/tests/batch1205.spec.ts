import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const onPage = (page: number) => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === page));
const entry = (name: string) => onPage(144).find(p => p.display_name === name)!;

test("page 144 retains all originals and keeps Fesler separate from Fessler", () => {
  expect(onPage(144).flatMap(p => p.source_records.filter(r => r.pdf_page === 144))).toHaveLength(46);
  expect(onPage(144).every(p => p.research_attempt_count >= 2)).toBe(true);
  expect(entry("Wesley Eugen Fesler").person_id).not.toBe(entry("Loren W Fessler").person_id);
});

test("Wesleyan is Fesler's immediate and last civilian affiliation; Harvard is earlier", async ({ page }) => {
  const wes = entry("Wesley Eugen Fesler");
  const expected = expect.objectContaining({
    canonical_organization: "Wesleyan University", relationship_type: "employment", claim_confidence: "high",
  });
  expect(wes.immediate_pre_oss_affiliations).toContainEqual(expected);
  expect(wes.last_civilian_pre_service).toContainEqual(expected);
  expect(wes.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "employment",
  }));
  await page.goto(`./people/${wes.person_id}/`);
  await expect(page.getByRole("heading",{level:1,name:"Wesley Eugen Fesler",exact:true})).toBeVisible();
  await expect(page.getByText("Athletics coach",{exact:true}).first()).toBeVisible();
});

test("the Pietro Ferraro candidate's named industrial role is qualified, not an immediate transfer", () => {
  const ferraro = entry("Pietro Ferraro");
  expect(ferraro.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Società Italiana per il Magnesio e Leghe di Magnesio", claim_confidence: "medium",
  }));
  expect(ferraro.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(ferraro.last_civilian_pre_service).toHaveLength(0);
});
