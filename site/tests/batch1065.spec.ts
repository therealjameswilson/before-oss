import { expect, test } from "@playwright/test";

type Profile = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: object[];
  last_civilian_pre_service: object[];
  other_pre_oss_affiliations: object[];
};

test("Every page-155 profile has a documented disposition", async ({ request }) => {
  const response = await request.get("./data/public_build_manifest.json");
  expect(response.ok()).toBeTruthy();
  const shards: string[] = (await response.json()).files
    .map((record: { path: string }) => record.path)
    .filter((path: string) => /^data\/people\/[^/]+\.json$/.test(path));
  const people: Profile[] = [];
  for (const shard of shards) {
    const response = await request.get(`./${shard}`);
    expect(response.ok()).toBeTruthy();
    people.push(...(await response.json()).filter((profile: Profile) => profile.source_records
      .some((row) => row.pdf_page === 155)));
  }
  expect(people).toHaveLength(46);
  expect(new Set(people.map((person) => person.person_id)).size).toBe(46);
  for (const person of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(person.research_status);
  }
});

test("Freeman's Shanghai job and Air Force assignment appear separately", async ({ request, page }) => {
  const id = "e1a33a2e-7e98-5378-a192-71b116130120";
  const people: Profile[] = await (await request.get("./data/people/h.json")).json();
  const person = people.find((profile) => profile.person_id === id);
  expect(person?.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Tobacco Trading Corporation", relationship_type: "employment",
  })]);
  expect(person?.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army Air Forces, Fourteenth Air Force", relationship_type: "military_assignment",
  })]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Cameron Freeman Napier");
});

test("Frauenheim's 1941 start and Fredsall's court admission do not become unsupported jobs", async ({ request, page }) => {
  const loisId = "379d6250-6a43-59b9-aaa0-63a53b5d9381";
  const lois: Profile | undefined = (await (await request.get("./data/people/l.json")).json())
    .find((person: Profile) => person.person_id === loisId);
  expect(lois?.immediate_pre_oss_affiliations).toEqual([]);
  expect(lois?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Department of Agriculture", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Coordinator of Information", relationship_type: "government_assignment" }),
  ]));
  const id = "639a4e30-5285-5147-8e9e-37147f053062";
  const bar: Profile | undefined = (await (await request.get("./data/people/g.json")).json())
    .find((person: Profile) => person.person_id === id);
  expect(bar?.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Bar of the Supreme Court of the United States", relationship_type: "professional_affiliation",
  })]);
  await page.goto(`./people/${loisId}/`);
  await expect(page.locator("main")).toContainText("June 1942");
});

test("Archive profile retains Freidlein spelling and shows the corroborated alias", async ({ page }) => {
  await page.goto("./people/1b44f28a-e061-5e73-830b-2156d06946ed/");
  await expect(page.getByRole("heading", { level: 1, name: "Herbert H Freidlein" })).toBeVisible();
  await expect(page.locator("main")).toContainText("Herbert Herman Friedlein");
  await expect(page.locator("main")).toContainText("farm hand on a general farm");
});
