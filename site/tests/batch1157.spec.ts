import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let indexed: PersonProfile[] | undefined;
function cohort() {
  indexed ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 247));
  return indexed;
}
function person(name: string) {
  const result = cohort().find((p) => p.display_name === name);
  if (!result) throw new Error(`Missing page 247 profile: ${name}`);
  return result;
}

test("all 46 page 247 rows have a documented first review", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 247))).toHaveLength(46);
  for (const p of cohort()) {
    expect(p.research_attempt_count).toBeGreaterThan(0);
    expect(p.research_status).not.toBe("not_started");
  }
});

test("Army dates and occupations never imply an employer, school, or last civilian job", async ({ page }) => {
  const positive = [
    ["George N Keramas", "1943-02-18", "medium"],
    ["Jean J Kerherve", "1942-02-27", "high"],
    ["Hans T Kessler", "1942-02-06", "high"],
    ["David A Kenney", "1943-06-09", "medium"],
    ["John E Kenton", "1942-09-09", "medium"],
    ["Peter F Kenton", "1944-03-29", "medium"],
    ["Atlee C Kepler", "1942-09-11", "medium"],
    ["Ross J Kepler", "1943-04-06", "medium"],
    ["Gabriel T Kerekes", "1943-04-24", "medium"],
    ["Fred K Kerpen", "1943-03-11", "medium"],
    ["John T Kesler", "1942-04-08", "high"],
  ];
  for (const [name, date, confidence] of positive) {
    const p = person(name);
    expect(p.claims).toEqual(expect.arrayContaining([
      expect.objectContaining({claim_text: expect.stringContaining(date), claim_confidence: confidence}),
    ]));
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  }
  await page.goto(`./people/${person("John E Kenton").person_id}/`);
  await expect(page.getByText(/Army Reserve entry dated 1942-09-09/).first()).toBeVisible();
});

test("namesakes, conflicting Army fields, and postwar careers do not become affiliations", async ({ page }) => {
  for (const name of ["Thomas J Kennely", "Alexander Kenyhercz", "Arthur S Kern", "Harry R Kern Jr.", "Walter Kerr", "Yveline Kerr", "Celia Kent"]) {
    const p = person(name);
    expect(p.claims).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${person("Walter Kerr").person_id}/`);
  await expect(page.getByText(/distinct career leads and 24 Army name hits/).first()).toBeVisible();
});
