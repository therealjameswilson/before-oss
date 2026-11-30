import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 250));
  return entries;
}
function profile(name: string) {
  const found = cohort().find((p) => p.display_name === name);
  if (!found) throw new Error(`Missing page 250 profile for ${name}`);
  return found;
}

test("page 250 has first reviews without publishing employers for namesake leads", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 250))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  for (const name of ["James King", "Silas King", "Stanley King", "Toshio Kinoshita"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Kinkead's earlier news and publicity work is distinct from government assignment", async ({ page }) => {
  const p = profile("Robin Kinkead");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Columbia Broadcasting System", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "The New York Times", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Office of the Coordinator of Information", relationship_type: "government_assignment" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/joined CBS publicity in 1941/).first()).toBeVisible();
});

test("Kingman's separate filings and Army-entry student categories do not inflate employment", async ({ page }) => {
  const files = cohort().filter((p) => p.display_name === "Eugene Kingman");
  expect(files).toHaveLength(2);
  const [unresolved] = files.filter((p) => p.research_status === "needs_identity_review");
  expect(unresolved.claims).toHaveLength(0);
  const [supported] = files.filter((p) => p.research_status === "documented_prewar_employer_found");
  expect(supported.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Philbrook Art Center", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "National Park Service", relationship_type: "professional_affiliation" }),
  ]));
  for (const name of ["Eugene A Kingsford", "John W Kinnaird"]) {
    const p = profile(name);
    expect(p.other_pre_oss_affiliations).toEqual([
      expect.objectContaining({ relationship_type: "student", claim_confidence: "medium" }),
    ]);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${supported.person_id}/`);
  await expect(page.getByText("Philbrook Art Center").first()).toBeVisible();
});
