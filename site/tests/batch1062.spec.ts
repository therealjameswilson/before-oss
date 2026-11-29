import { expect, test } from "@playwright/test";

test("Batch 1062 makes all 46 page-317 dispositions public without merging namesakes", async ({ request }) => {
  const people = [];
  for (const shard of "abcdefghjklmprsw") {
    const response = await request.get(`./data/people/${shard}.json`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((person: {
      source_records: { pdf_page: number }[];
    }) => person.source_records.some((row) => row.pdf_page === 317)));
  }
  expect(people).toHaveLength(46);
  expect(people.filter((p: { display_name: string }) => p.display_name === "A W Merriam")).toHaveLength(2);
  for (const person of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(person.research_status);
  }
});

test("Batch 1062 publishes a date-qualified student status, with no named school or employer", async ({ request, page }) => {
  const id = "fb95af3d-0f66-50ed-b2be-e134b6fbcd49";
  const response = await request.get("./data/people/j.json");
  const person = (await response.json()).find((p: { person_id: string }) => p.person_id === id);
  expect(person.research_status).toBe("requires_archival_review");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      relationship_type: "student",
      occupation: null,
      canonical_organization: null,
      temporal_basis: "temporal_relation_uncertain",
      claim_confidence: "medium",
    }),
  ]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("It names no employer or institution.");
  await expect(page.locator("main")).toContainText("PDF physical p. 304");
});

test("Batch 1062 does not promote the Merryman radio candidate", async ({ request, page }) => {
  const id = "4fec1688-2e7e-55c9-bb40-6b7f0628889e";
  const response = await request.get("./data/people/e.json");
  const person = (await response.json()).find((p: { person_id: string }) => p.person_id === id);
  expect(person.research_status).toBe("needs_identity_review");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Earl A Merryman" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("monitoring officer in 1940");
});
