import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((profile) => profile.person_id === id);

test("Page 186 keeps 46 individually reviewed records", () => {
  const cohort = all().filter((profile) => profile.source_records.some((source) => source.pdf_page === 186));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((profile) => profile.source_records.filter((source) => source.pdf_page === 186))).toHaveLength(46);
  expect(cohort.some((profile) => ["not_started", "in_progress"].includes(profile.research_status))).toBe(false);
});

test("Guynup's civilian observations and camp are separately cited", async ({ page }) => {
  const id = "11ae0117-c4e8-59e7-b7d0-dd63a100f81a";
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(id)?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "truck driver", relationship_type: "unknown" }),
    expect.objectContaining({ role_title: "attendant in a hospital or other institution, not elsewhere classified", relationship_type: "unknown" }),
    expect.objectContaining({ organization_name_as_found: "Camp Lee", relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("truck driver");
  await expect(page.getByRole("link", { name: /Report of Board of Officers/ }).first()).toBeVisible();
});

test("Gutman and Guttman remain separate in the public snapshot", () => {
  expect(person("507ab14e-f7ae-513a-9e9c-95183f7f9d3b")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ role_title: "machine shop or related work, not elsewhere classified" }));
  expect(person("badaf6ec-5385-59eb-b108-2815b0b43ea4")?.other_pre_oss_affiliations).toEqual([]);
});

test("Unresolved shared numbers and surnames do not create civilian jobs", () => {
  for (const id of ["f14acd7f-56b2-5f66-9e2d-66a3aea0e382", "d5189b3b-7a71-5a1b-8440-64f5769c49ef", "681dc98d-d715-5f73-addb-99747b33fecf"]) {
    expect(person(id)?.research_status).toBe("conflicting_sources");
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
  expect(person("402fdd18-4af0-54ed-bdd4-1824ac026f22")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ role_title: "machine shop or related work, not elsewhere classified" }));
});
