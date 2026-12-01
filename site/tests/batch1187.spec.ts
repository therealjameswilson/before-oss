import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const all = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[]);
const cohort = () => all().filter(p => p.source_records.some(r => r.pdf_page === 277));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 277 completes first reviews without merging similarly filed names", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 277))).toHaveLength(46);
  expect(cohort().every(p => p.research_status !== "not_started" && p.research_attempt_count === 1)).toBe(true);
  const [henry] = named("Henry J Lichtenberger");
  const harry = all().find(p => p.display_name === "Harry J Lichtenberger")!;
  expect(henry.person_id).not.toBe(harry.person_id);
  expect(harry.claims).toHaveLength(0);
  expect(henry.claims).toHaveLength(3);
  expect(henry.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    employer_name_status: "unnamed", role_title: "Electrician in civilian life",
  }));
  const margarets = named("Margaret Lilley");
  expect(margarets).toHaveLength(2);
  expect(margarets.every(p => p.claims.length === 0)).toBe(true);
  expect(named("Robert M Lieberger")[0].claims).toHaveLength(0);
});

test("Lifschultz's civilian university job and his Army assignment stay separate", async ({ page }) => {
  const [p] = named("Burton B Lifschultz");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Chicago", relationship_type: "employment", claim_confidence: "confirmed",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Burton B Lifschultz", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "University of Chicago", exact: true }).first()).toBeVisible();
});

test("Lilius assignments stay qualified and Liebert's Yale role stays student", () => {
  const [lilius] = named("Aleko E Lilius");
  expect(lilius.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(lilius.claims).toHaveLength(5);
  expect(lilius.claims.every(c => c.publication_status === "publish_qualified")).toBe(true);
  const [liebert] = named("Herman W Liebert");
  expect(liebert.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Yale University", relationship_type: "student",
  }));
});
