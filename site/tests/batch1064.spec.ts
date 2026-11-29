import { expect, test } from "@playwright/test";

test("Batch 1064 publishes separate dispositions for every page-154 profile", async ({ request }) => {
  const manifest = await request.get("./data/public_build_manifest.json");
  expect(manifest.ok()).toBeTruthy();
  const shards = (await manifest.json()).files
    .map((record: { path: string }) => record.path)
    .filter((path: string) => /^data\/people\/[^/]+\.json$/.test(path));
  expect(shards.length).toBeGreaterThan(0);
  const people = [];
  for (const shard of shards) {
    const response = await request.get(`./${shard}`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((person: {
      source_records: { pdf_page: number }[];
    }) => person.source_records.some((row) => row.pdf_page === 154)));
  }
  expect(people).toHaveLength(46);
  expect(new Set(people.map((person) => person.person_id)).size).toBe(46);
  for (const person of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(person.research_status);
  }
});

test("Army evidence attaches the 87th Infantry to the exact-spelling entry only", async ({ page }) => {
  await page.goto("./people/ff0307f3-640b-5cc6-a666-73aa7a0e1f15/");
  await expect(page.getByRole("heading", { level: 1, name: "Joseph M Franckenstein" })).toBeVisible();
  await expect(page.locator("main")).toContainText("87th Mountain Infantry Regiment");
  for (const id of ["782ff882-cccb-5d34-a38d-c3e3b06b2940", "c9042d3a-5b16-5678-b35e-7c9e4807e350"]) {
    await page.goto(`./people/${id}/`);
    await expect(page.locator("main")).not.toContainText("87th Mountain Infantry Regiment");
  }
});

test("Estelle's NLRB job and FIS assignment are cited but not shown as a direct OSS transfer", async ({ request, page }) => {
  const id = "124667a7-8910-5f0a-8b40-6e8a127bbd7c";
  const response = await request.get("./data/people/e.json");
  const person = (await response.json()).find((entry: { person_id: string }) => entry.person_id === id);
  expect(person.immediate_pre_oss_affiliations).toEqual([]);
  expect(person.last_civilian_pre_service).toEqual([]);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "National Labor Relations Board", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Foreign Information Service", relationship_type: "government_assignment" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("H. Rept. 3109");
  await expect(page.locator("main")).toContainText("passed to OWI");
});

test("The two Paul Frangis entries are not assigned the same student evidence", async ({ request }) => {
  const response = await request.get("./data/people/p.json");
  const people = await response.json();
  const tagged = people.find((entry: { person_id: string }) => entry.person_id === "0f5d02e9-e054-5242-90d9-d2af6d422cb6");
  const initial = people.find((entry: { person_id: string }) => entry.person_id === "afdcb0c6-f4e6-515c-85a9-21c2c608ebf4");
  expect(tagged.other_pre_oss_affiliations).toEqual([expect.objectContaining({ relationship_type: "student", canonical_organization: null })]);
  expect(initial.other_pre_oss_affiliations).toEqual([]);
  expect(initial.research_status).toBe("needs_identity_review");
});
