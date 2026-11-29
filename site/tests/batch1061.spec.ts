import { expect, test } from "@playwright/test";
import type { APIRequestContext } from "@playwright/test";

const profiles = {
  paulMellon: ["12930941-5301-558f-9ded-a45a0d6e4b82", "Paul Mellon"],
  haroldMellor: ["cbc76928-3b53-522e-8282-a667e484dbce", "Harold J Mellor"],
  augustMelnar: ["0027897f-357b-59f6-945d-a1ff3d18c52f", "August O Melnar"],
  miltonMelnick: ["835c42f2-7ffd-5078-a762-4249652eb038", "Milton Melnick"],
  samuelMelo: ["68779def-ec8e-5b6f-a144-3d62c5b5c991", "Samuel Melo"],
  amosMelton: ["3e77de23-01c3-5189-9548-fee8eb208fea", "Amos W Melton"],
  davidMelvin: ["23c8ccfc-99c2-5bc4-b2ac-c8a0ecbc6b6c", "David A Melvin"],
  josephMenanga: ["bfb08429-94e7-5d76-a9d3-3fd8ab8de509", "Joseph V Menanga"],
  josephMendenhall: ["1df747a8-9944-55e9-8272-f3a69893bd66", "Joseph A Mendenhall"],
  josephMenengas: ["0ef8dd98-2c6d-534a-a059-1ab4cda0ca74", "Joseph V Menengas"],
  arthurMenken: ["36f4e697-90c8-5677-8bd7-b0e65849526a", "Arthur Menken"],
  donaldMenn: ["8e537e94-4039-5ae7-8a06-0b7b346513af", "Donald G Menn"],
  sirStewartMenzles: ["f2f3310e-2955-537a-855e-520ef81a860b", "Sir Stewart Menzles"],
  josephMeo: ["d81afd7b-a422-5421-87dd-d95f6cc4c938", "Joseph Meo"],
  guillermoMercader: ["82081189-078b-5a00-8fc0-6f5bb819de1b", "Guillermo Mercader"],
  majorieMercier: ["fca4eeb6-7dd3-5955-ba6e-4c081c42d681", "Majorie Q Mercier"],
} as const;

async function publicPerson(
  request: APIRequestContext,
  [id, name]: readonly [string, string],
) {
  const response = await request.get(`./data/people/${name[0].toLowerCase()}.json`);
  expect(response.ok()).toBeTruthy();
  return (await response.json()).find(
    (item: { person_id: string }) => item.person_id === id,
  );
}

test("Batch 1061 publishes all 46 page-316 rows through terminal profiles", async ({ request }) => {
  const people = [];
  for (const shard of [..."abcdefghijklmnopqrstuvw", "y", "z", "other"]) {
    const response = await request.get(`./data/people/${shard}.json`);
    expect(response.ok()).toBeTruthy();
    people.push(
      ...(await response.json()).filter(
        (person: { source_records: { pdf_page: number }[] }) =>
          person.source_records.some((row) => row.pdf_page === 316),
      ),
    );
  }
  expect(people).toHaveLength(46);
  expect(
    people.flatMap((person: { source_records: { pdf_page: number }[] }) =>
      person.source_records.filter((row) => row.pdf_page === 316),
    ),
  ).toHaveLength(46);
  for (const person of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(
      person.research_status,
    );
  }
});

test("Batch 1061 Army-entry occupations remain qualified and organization-free", async ({ request, page }) => {
  for (const [profile, occupation] of [
    [profiles.haroldMellor, "bookkeeper or cashier, except bank cashier"],
    [profiles.miltonMelnick, "motor-vehicle mechanic or repairman"],
    [profiles.samuelMelo, "mechanical engineer"],
    [profiles.davidMelvin, "chauffeur or bus, taxi, truck, or tractor driver"],
    [profiles.donaldMenn, "photographer"],
    [profiles.josephMeo, "musician or teacher of music"],
  ] as const) {
    const person = await publicPerson(request, profile);
    expect(person).toMatchObject({
      identity_status: "high_confidence",
      research_status: "occupation_only_found",
    });
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
    expect(person.other_pre_oss_affiliations).toEqual([
      expect.objectContaining({
        canonical_organization: null,
        occupation,
        temporal_basis: "temporal_relation_uncertain",
        claim_confidence: "medium",
      }),
    ]);
  }
  await page.goto(`./people/${profiles.samuelMelo[0]}/`);
  await expect(page.locator("main")).toContainText("mechanical engineer");
  await expect(page.locator("main")).toContainText("temporal relation uncertain");
});

test("Page-316 employer results retain their stronger chronology", async ({ request }) => {
  const paul = await publicPerson(request, profiles.paulMellon);
  expect(paul).toMatchObject({ research_status: "verified_employer_found" });
  expect(paul.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army" }),
  ]);
  expect(paul.other_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({ canonical_organization: "Mellon Bank (historical name as found)" }),
  );

  const amos = await publicPerson(request, profiles.amosMelton);
  expect(amos).toMatchObject({ research_status: "verified_employer_found" });
  expect(amos.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Fort Worth Star-Telegram" }),
  ]);

  const arthur = await publicPerson(request, profiles.arthurMenken);
  expect(arthur).toMatchObject({ research_status: "documented_prewar_employer_found" });
  expect(arthur.other_pre_oss_affiliations).toHaveLength(4);
  expect(arthur.other_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({ canonical_organization: "Paramount News" }),
  );

  const guillermo = await publicPerson(request, profiles.guillermoMercader);
  expect(guillermo).toMatchObject({
    identity_status: "probable",
    research_status: "documented_prewar_employer_found",
  });
  expect(guillermo.last_civilian_pre_service).toEqual([
    expect.objectContaining({ relationship_type: "self_employment", claim_confidence: "medium" }),
  ]);
});

test("Page-316 identity conflicts and probable matches remain bounded", async ({ request }) => {
  const august = await publicPerson(request, profiles.augustMelnar);
  expect(august).toMatchObject({
    identity_status: "probable",
    research_status: "needs_identity_review",
  });
  expect(august.other_pre_oss_affiliations).toHaveLength(0);

  for (const profile of [profiles.josephMenanga, profiles.josephMenengas]) {
    const person = await publicPerson(request, profile);
    expect(person).toMatchObject({
      identity_status: "conflicting",
      research_status: "conflicting_sources",
    });
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Existing military, student, and Allied-government evidence remains distinct", async ({ request }) => {
  const mendenhall = await publicPerson(request, profiles.josephMendenhall);
  expect(mendenhall).toMatchObject({
    identity_status: "high_confidence",
    research_status: "requires_archival_review",
  });
  expect(mendenhall.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      canonical_organization: "United States Army Air Forces",
      relationship_type: "military_assignment",
    }),
  ]);
  expect(mendenhall.other_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({
      canonical_organization: "Harvard Law School",
      relationship_type: "student",
    }),
  );

  const menzies = await publicPerson(request, profiles.sirStewartMenzles);
  expect(menzies).toMatchObject({
    display_name: "Sir Stewart Menzles",
    research_status: "requires_archival_review",
  });
  expect(menzies.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      canonical_organization: "Secret Intelligence Service",
      relationship_type: "government_assignment",
    }),
  ]);
});

test("Printed page-316 spellings remain public and recoverable", async ({ request, page }) => {
  const menzles = await publicPerson(request, profiles.sirStewartMenzles);
  expect(menzles.source_records).toContainEqual(
    expect.objectContaining({
      indexed_last_name: "Menzles",
      indexed_first_name: "Sir Stewart",
      pdf_page: 316,
    }),
  );
  const majorie = await publicPerson(request, profiles.majorieMercier);
  expect(majorie).toMatchObject({
    display_name: "Majorie Q Mercier",
    research_status: "requires_archival_review",
  });
  await page.goto(`./people/${profiles.sirStewartMenzles[0]}/`);
  await expect(page.locator("main")).toContainText("Sir Stewart Menzles");
  await expect(page.locator("main")).toContainText("Sir Stewart Menzies");
});

test("Batch 1061 public data omits private identity-crosswalk fields", async ({ request }) => {
  for (const profile of Object.values(profiles)) {
    const person = await publicPerson(request, profile);
    const serialized = JSON.stringify(person);
    expect(serialized).not.toContain("candidate_identifier");
    expect(serialized).not.toContain("bulk_record_ordinal");
    expect(serialized).not.toContain("private_identifier");
    expect(serialized).not.toContain("service_number_normalized");
  }
});
