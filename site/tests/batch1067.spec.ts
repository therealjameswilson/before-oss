import { expect, test } from "@playwright/test";

type Person = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: object[];
  last_civilian_pre_service: object[];
  other_pre_oss_affiliations: object[];
};

test("Page 157 has its full set of 46 individually reviewed profiles", async ({ request }) => {
  const response = await request.get("./data/public_build_manifest.json");
  expect(response.ok()).toBeTruthy();
  const shards: string[] = (await response.json()).files
    .map(({ path }: { path: string }) => path)
    .filter((path: string) => /^data\/people\/[^/]+\.json$/.test(path));
  const people: Person[] = [];
  for (const path of shards) {
    const response = await request.get(`./${path}`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((person: Person) =>
      person.source_records.some((row) => row.pdf_page === 157)));
  }
  expect(people).toHaveLength(46);
  expect(new Set(people.map(({ person_id }) => person_id)).size).toBe(46);
  for (const { research_status } of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Anne Frodesen's study and qualified wartime affiliation are not jobs", async ({ page, request }) => {
  const id = "ed0f3ef3-8649-5178-8560-714f321e6919";
  const people: Person[] = await (await request.get("./data/people/a.json")).json();
  const profile = people.find((person) => person.person_id === id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Washington", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Women's Army Corps", relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("1943 conversion");
});

test("An Army name collision does not assign an occupation to Joseph Fryger", async ({ request }) => {
  const people: Person[] = await (await request.get("./data/people/j.json")).json();
  const profile = people.find((person) => person.person_id === "cff04f25-b969-533c-adcd-acd5aa9637c8");
  expect(profile?.research_status).toBe("conflicting_sources");
  expect(profile?.other_pre_oss_affiliations).toEqual([]);
});

test("Daniel Fuchs's earlier school and studio jobs survive the compressed build", async ({ page }) => {
  await page.goto("./people/719da5d4-279f-574f-8a38-6d90e25908d1/");
  await expect(page.locator("main")).toContainText("New York City public schools");
  await expect(page.locator("main")).toContainText("Warner Bros.");
});
