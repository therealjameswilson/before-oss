import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const forId = (id: string) => all().find((profile) => profile.person_id === id);

test("Page 184 retains all 46 separately reviewed index records", () => {
  const cohort = all().filter((profile) => profile.source_records.some((row) => row.pdf_page === 184));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((profile) => profile.source_records.filter((row) => row.pdf_page === 184))).toHaveLength(46);
  expect(cohort.some((profile) => ["not_started", "in_progress"].includes(profile.research_status))).toBe(false);
});

test("Direct Guarino profile separates his former Army assignment from civilian employment", async ({ page }) => {
  const id = "48c85c61-cd03-59dc-8c78-4b464cf042fe";
  const profile = forId(id);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", organization_name_as_found: "Replacement Center in Italy", end_date: "1944-03-22",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Replacement Center in Italy");
  await expect(page.getByRole("link", { name: /OSS Personnel Board interview proceedings/i }).first()).toBeVisible();
});

test("Petroleum and lubrication categories are not oil company employments", async ({ page }) => {
  expect(forId("039e7b8a-c80f-5fc6-afd4-3c6babeb2336")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "petroleum production", relationship_type: "unknown",
  }));
  expect(forId("76d97f7e-379e-5618-b549-3165ba8a5002")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "oiler of machinery", relationship_type: "unknown",
  }));
  await page.goto("./oil-companies/");
  await expect(page.locator("main")).not.toContainText(/Grunsstr[öo]m|John Vincent Guba/);
});

test("Unresolved ranks and unlinked French candidates do not become settled claims", async ({ page }) => {
  const id = "d0c06b6a-350a-507e-bc2b-ba704d4938b4";
  expect(forId(id)?.research_status).toBe("conflicting_sources");
  expect(forId(id)?.other_pre_oss_affiliations.map((item) => item.role_title)).not.toContain("student");
  expect(forId("dd8e2124-c557-547e-97a8-dc22e984c2ec")?.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.locator("main")).toContainText("different grades");
});
