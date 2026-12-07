import fs from "node:fs";
import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const evidence = fs.readFileSync(
  new URL(
    "../../research/evidence-page447-steininger-to-stenzel-review_batch-913_2026-10-25.json",
    import.meta.url,
  ),
  "utf8",
);

const profiles = [
  ["1eaeb281-1dcb-503a-a169-2b66fca72fcb", "Irene H Steininger"],
  ["d5f8eeb4-d8cb-58d4-9889-dfd09dd238e1", "Bernard K Steinitz"],
  ["008efcab-4288-538a-88b0-2ec07cdfc550", "L J Steinlein"],
  ["adf8d830-5132-5f94-8525-4556d43a4c63", "Robert J Steinmetz"],
  ["f95e7e8e-b70c-50a7-93f2-624e63d10ae5", "Elizabeth Steinway"],
  ["41542d8f-5226-5d34-8a55-829ed6ba5d57", "Bernard Steinzor"],
  ["47f94246-6f13-5a6c-be03-605942ff0723", "Richard Steinzor"],
  ["49e25661-ad4b-56d0-a74c-885f68c9a923", "Eliot Stellar"],
  ["3e1a4718-993d-5aae-856d-eb968cebc1ba", "Charles C Stelle"],
  ["6b35efae-c413-5e60-853f-8e53f5979dba", "Jean C Stellhorn"],
  ["ce3dba94-abf0-5148-9636-f5b2051a8559", "John L Stelling"],
  ["b8179964-193f-56f2-9f64-2786822d508b", "Karl H Stello"],
  ["4690a353-0a65-5040-b6d2-504bbff25ae9", "Chester R Stelman"],
  ["49dda36a-e8c2-5e03-a04e-b9cdd780d924", "Helmut A Steltermann"],
  ["3c791167-9e98-5f0b-a7c9-fe98b337d885", "Charles H Stember"],
  ["f3c4ad5a-b44d-5308-b1ca-38a93573921b", "Morton Stemberg"],
  ["9ef5a9d6-e409-560b-8637-adc38b4166da", "Reba A Stemmermann"],
  ["b926ff5b-6798-5239-a2d2-acbab9b234f4", "Leonard V Stemnock"],
  ["7c5e76d6-bb6f-529e-9220-ba36cdde0e38", "Marcel Stempher"],
  ["33b8ee52-4e70-5229-be93-8c9de8581ef5", "Robert R Stengel"],
  ["ee22d8cb-a8c8-55cc-8507-ae6a166372b5", "Alex D Stenhous"],
  ["07968dc2-b2d2-59ca-a4e8-986e8ea2dbb4", "Mark D Stenson"],
  ["603ba0b1-79ee-5431-92de-90365a4ebdc6", "Joachim A Stenzel"],
] as const;

test("Batch 913 publishes all 23 people with saved outcomes and masked identifiers", async ({ page }) => {
  for (const [id, name] of profiles) {
    await page.goto(`./people/${id}/`);
    await expect(page.getByRole("heading", { name, level: 1 })).toBeVisible();
    const main = page.locator("main");
    await expect(main).not.toContainText("not started");
    await expect(main).not.toContainText("in progress");
    const serials = await main.locator("dt").filter({ hasText: /^Serial$/ })
      .locator("xpath=following-sibling::dd[1]").allTextContents();
    for (const value of serials) expect(value).not.toMatch(/^[A-Z]?\s?\d{4,9}(?:RA)?$/);
  }
});

test("Bernard K Steinitz separates the Army pathway from tire inspection and Red Cross training", async ({ page }) => {
  await page.goto("./people/d5f8eeb4-d8cb-58d4-9889-dfd09dd238e1/");
  const main = page.locator("main");
  await expect(main).toContainText("documented immediate pathway into OSS special training");
  await expect(main).toContainText("it does not identify his employer");
  await expect(main).toContainText("Senior life-saving and water-safety course participant");
  const data = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
  const person = data.find(p => p.display_name === "Bernard K Steinitz")!;
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).not.toContainEqual(expect.objectContaining({
    canonical_organization: "Johnson Tire Company",
  }));
});

test("Eliot Stellar separates military, government, and student affiliations", async ({ page }) => {
  await page.goto("./people/49e25661-ad4b-56d0-a74c-885f68c9a923/");
  const main = page.locator("main");
  await expect(main).toContainText("Classification Psychologist");
  await expect(main).toContainText("before his OSS psychology duties in 1944");
  await expect(main).toContainText("National Defense Research Committee");
  await expect(main).toContainText("student status is not employment");
  await expect(main).toContainText("Not counted as a civilian employer");
});

test("Jean C Stellhorn remains probable and omits the directory residence", async ({ page }) => {
  await page.goto("./people/6b35efae-c413-5e60-853f-8e53f5979dba/");
  const main = page.locator("main");
  await expect(main).toContainText("probable match");
  await expect(main).toContainText("occupation as waiter; no employer is named");
  await expect(main).toContainText("neither service entry nor last civilian employer is established");
  await expect(main).not.toContainText("3114 India");
});

test("Leonard V Stamnock and Stemnock remain separate pending joint file review", async ({ page }) => {
  await page.goto("./people/b926ff5b-6798-5239-a2d2-acbab9b234f4/");
  let main = page.locator("main");
  await expect(page.getByRole("heading", { name: "Leonard V Stemnock", level: 1 })).toBeVisible();
  await expect(main).toContainText("separate Leonard V. Stamnock filing");
  await expect(main).toContainText("Compare both original dossiers");

  await page.goto("./people/15f9a410-37d7-57b8-83e6-98ce98e51fb3/");
  main = page.locator("main");
  await expect(page.getByRole("heading", { name: "Leonard V Stamnock", level: 1 })).toBeVisible();
  await expect(main).toContainText("Box 736");
  await expect(main).toContainText("second dated identifier");
  const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
  const profiles = people.filter(p => /^Leonard V St[ae]mnock$/.test(p.display_name));
  expect(new Set(profiles.map(p => p.person_id)).size).toBe(2);
  for (const person of profiles) {
    expect(person.identity_status).toBe("ambiguous");
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Karl H Stello's documented candidate workplaces remain qualified", async ({ page }) => {
  const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
  const person = people.find(p => p.display_name === "Karl H Stello")!;
  expect(person.identity_status).toBe("probable");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  const main = page.locator("main");
  await expect(main).toContainText("National Bureau of Standards");
  await expect(main).toContainText("Naval Academy");
  await expect(main).toContainText("qualified candidate roles");
});

test("Robert R Stengel keeps malformed grade P53 uninterpreted", async ({ page }) => {
  await page.goto("./people/33b8ee52-4e70-5229-be93-8c9de8581ef5/");
  const main = page.locator("main");
  await expect(main).toContainText("printing-and-publishing category names no employer");
  await expect(main).toContainText("malformed grade P53 remains uninterpreted");
});

test("Batch 913 evidence excludes credentials, addresses, and protected identifier fields", () => {
  expect(evidence).not.toMatch(/"serial_number(?:_raw|_normalized)?"/);
  expect(evidence).not.toMatch(/"service_number(?:_raw|_normalized)?"/);
  expect(evidence).not.toContain("3114 India");
  expect(evidence).not.toContain("NARA_API_KEY");
  expect(evidence).not.toContain("x-api-key");
});

test("Batch 913 profiles reconcile to the current release counters", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  const stats = await response.json();
  const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
  expect(stats.source_rows).toBe(23_978);
  expect(stats.source_rows).toBe(people.reduce((n, p) => n + p.source_records.length, 0));
  expect(stats.person_entities).toBe(people.length);
  expect(stats.research_attempted_people).toBe(people.filter(p => p.research_attempt_count > 0).length);
  expect(stats.verified_employer_people).toBeLessThanOrEqual(stats.verified_affiliation_people);
  expect(stats.verified_affiliation_people).toBeLessThanOrEqual(stats.research_attempted_people);
});
