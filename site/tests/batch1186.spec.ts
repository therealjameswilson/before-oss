import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const all = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[]);
const cohort = () => all().filter(p => p.source_records.some(r => r.pdf_page === 276));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 276 preserves all 46 original profiles and separate namesakes", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 276))).toHaveLength(46);
  expect(cohort().every(p => p.research_status !== "not_started")).toBe(true);
  expect(named("Wilmarth S Lewis")[0].research_attempt_count).toBe(2);
  const edgars = named("Edgar S Lewis");
  expect(edgars).toHaveLength(2);
  expect(edgars[0].possible_duplicate_group).toBe(edgars[1].possible_duplicate_group);
  expect(edgars.every(p => p.claims.length === 0)).toBe(true);
  const [harry] = named("Harry J Lichtenberger");
  const henry = all().find(p => p.display_name === "Henry J Lichtenberger")!;
  expect(henry.person_id).not.toBe(harry.person_id);
  expect(henry.possible_duplicate_group).toBe(harry.possible_duplicate_group);
});

test("Libardi's named job is qualified and kept apart from his Army assignment", async ({ page }) => {
  const [p] = named("Joseph A Libardi");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Home Comfort Insulation", relationship_type: "employment", claim_confidence: "medium",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Joseph A Libardi", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Home Comfort Insulation", exact: true }).first()).toBeVisible();
});

test("Liarakos's alternate card does not resolve the conflicting field", () => {
  const [liarakos] = named("Charles J Liarakos");
  const [liangos] = named("Charles J Liangos");
  expect(liarakos.research_status).toBe("conflicting_sources");
  expect(liarakos.claims).toHaveLength(1);
  expect(liarakos.claims[0].publication_status).toBe("publish_qualified");
  expect(liarakos.other_pre_oss_affiliations[0].role_title).toBe("Skilled pattern or model maker, except paper");
  expect(liangos.other_pre_oss_affiliations[0].role_title).toBe("Metal-product fabrication, not elsewhere classified");
  expect(named("Carlo O Liberatore")[0].claims).toHaveLength(0);
});
