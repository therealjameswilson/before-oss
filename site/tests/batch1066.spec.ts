import { expect, test } from "@playwright/test";

type Person = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: object[];
  last_civilian_pre_service: object[];
  other_pre_oss_affiliations: object[];
};

test("All 46 page-156 profiles appear with reviewed dispositions", async ({ request }) => {
  const manifest = await request.get("./data/public_build_manifest.json");
  expect(manifest.ok()).toBeTruthy();
  const shards: string[] = (await manifest.json()).files
    .map(({ path }: { path: string }) => path)
    .filter((path: string) => /^data\/people\/[^/]+\.json$/.test(path));
  const people: Person[] = [];
  for (const path of shards) {
    const response = await request.get(`./${path}`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((person: Person) =>
      person.source_records.some((row) => row.pdf_page === 156)));
  }
  expect(people).toHaveLength(46);
  expect(new Set(people.map(({ person_id }) => person_id)).size).toBe(46);
  for (const { research_status } of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Frizzell's Port Huron employment and Army service are separate", async ({ page, request }) => {
  const id = "404d3d32-bb94-5332-960d-a54e389bcc85";
  const people: Person[] = await (await request.get("./data/people/a.json")).json();
  const person = people.find((person) => person.person_id === id);
  expect(person?.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  })]);
  expect(person?.last_civilian_pre_service).toEqual([]);
  expect(person?.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Frank N. Meacham Co.", relationship_type: "employment",
  })]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Port Huron City Directory");
});

test("Two printed Walter Freund records do not share one occupation", async ({ request }) => {
  const people: Person[] = await (await request.get("./data/people/w.json")).json();
  const pvt = people.find((person) => person.person_id === "4be5f6fd-9b2b-54d4-bca9-dc44fc86403d");
  const cpl = people.find((person) => person.person_id === "b5093a3a-3e95-5e74-869f-9668b524e378");
  expect(pvt?.other_pre_oss_affiliations).toEqual([]);
  expect(cpl?.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "unknown", canonical_organization: null, role_title: "actor or actress",
  })]);
});

test("Froberg's Texas A&M affiliation is student status, never employment", async ({ request, page }) => {
  const id = "f61f7f62-0154-5234-a4d3-2cf7cd1bb096";
  const people: Person[] = await (await request.get("./data/people/p.json")).json();
  const person = people.find((person) => person.person_id === id);
  expect(person?.last_civilian_pre_service).toEqual([]);
  expect(person?.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Agricultural and Mechanical College of Texas", relationship_type: "student",
  })]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("The Texas Aggie");
});
