import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const result = profiles().find((profile) => profile.person_id === id);
  if (!result) throw new Error(`Missing profile ${id}`);
  return result;
};

test("all page 211 source rows have saved first reviews", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 211));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 211))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("the OSS interview describes Hoff's occupation without naming the employer", async ({ page }) => {
  const hoff = person("c00d0f55-c8dd-5834-bc41-55df5542d19e");
  expect(hoff.immediate_pre_oss_affiliations).toEqual([]);
  expect(hoff.last_civilian_pre_service).toEqual([]);
  expect(hoff.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", employer_name_status: "unnamed", organization_id: null }),
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1941-04" }),
  ]));
  await page.goto(`./people/${hoff.person_id}/`);
  await expect(page.getByRole("link", { name: "Office of Strategic Services board interviews", exact: true }).first())
    .toBeVisible();
});

test("professional credits are not employment and unresolved candidates are not published", () => {
  const hoge = person("29506321-e4ab-59e9-98bf-1402c919ad26");
  expect(hoge.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "professional_affiliation" }),
  ]));
  const held = [
    "cbae9f7e-bde8-5fbc-9d62-f52d46de3228",
    "6e8f18f1-8534-5618-a79d-23bdb1fab827",
    "26e88d99-e386-512f-b45c-b34ec19ed094",
    "d8a0b8aa-29dc-52b3-9255-815d7220f214",
  ].map(person);
  for (const p of held) {
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.other_pre_oss_affiliations).toEqual([]);
  }
});
