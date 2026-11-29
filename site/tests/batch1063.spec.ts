import { expect, test } from "@playwright/test";

test("Batch 1063 accounts for each printed page-153 row without merging the Frances records", async ({ request }) => {
  const people = [];
  for (const shard of "abcdhijklmnoprstw") {
    const response = await request.get(`./data/people/${shard}.json`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((person: {
      source_records: { pdf_page: number }[];
    }) => person.source_records.some((row) => row.pdf_page === 153)));
  }
  expect(people).toHaveLength(46);
  expect(new Set(people.map((person) => person.person_id)).size).toBe(46);
  expect(people.filter((person) => ["Leo Frances", "Philip Frances"].includes(person.display_name))).toHaveLength(2);
  for (const person of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(person.research_status);
  }
});

test("Fragos's predecessor affiliation is government work, not civilian employment", async ({ page }) => {
  await page.goto("./people/23eb5564-1e80-574f-81eb-5438d37effe5/");
  await expect(page.getByRole("heading", { level: 1, name: "Chris Fragos" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Coordinator of Information", exact: true }).first()).toBeVisible();
  await expect(page.locator("main")).toContainText("The union was not shown to be his employer.");
  await expect(page.locator("main")).toContainText("WN10850");
});

test("Similar Franchenstein index entries stay separate and do not inherit the infantry biography", async ({ page }) => {
  await page.goto("./people/782ff882-cccb-5d34-a38d-c3e3b06b2940/");
  await expect(page.getByRole("heading", { level: 1, name: "Joseph M Franchenstein" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("87th Mountain Infantry Regiment");
  await page.goto("./people/ff0307f3-640b-5cc6-a666-73aa7a0e1f15/");
  await expect(page.getByRole("heading", { level: 1, name: "Joseph M Franckenstein" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("87th Mountain Infantry Regiment");
});

test("The Maine namesake is withheld; Foye's observed occupation is not a named employer", async ({ request, page }) => {
  const id = "e983e3f1-0132-541b-9953-1f6e277126fe";
  const response = await request.get("./data/people/r.json");
  const person = (await response.json()).find((entry: { person_id: string }) => entry.person_id === id);
  expect(person.last_civilian_pre_service).toEqual([]);
  expect(person.immediate_pre_oss_affiliations).toEqual([]);
  expect(person.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: null,
    relationship_type: "unknown",
    occupation: "technician, except laboratory",
    temporal_basis: "temporal_relation_uncertain",
  })]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).not.toContainText("University of Maine");
});
