import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(person => person.source_records.some(record => record.box === "849"));

function filing(name: string): PersonProfile {
  const entries = box.filter(person => person.display_name === name);
  expect(entries).toHaveLength(1);
  return entries[0];
}

test("Wolf's NLRB record is earlier employment with an inspectable court citation", async ({ page }) => {
  expect(box).toHaveLength(32);
  const wolf = filing("Mortimer B Wolf");
  expect(wolf.identity_status).toBe("confirmed");
  expect(wolf.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(wolf.last_civilian_pre_service).toHaveLength(0);
  expect(wolf.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"National Labor Relations Board", relationship_type:"employment", end_date:null }),
  ]));
  expect((await page.goto(`./people/${wolf.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name:"National Labor Relations Board", exact:true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name:/Sands Manufacturing Co/ }).first()).toBeVisible();
});

test("the Dartmouth newspaper role is distinct from employment and Charles Wolf's OSS rank is not a pre-OSS job", async ({ page }) => {
  const wolbarst = filing("Roger K Wolbarst");
  expect(wolbarst.last_civilian_pre_service).toHaveLength(0);
  expect(wolbarst.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"The Dartmouth", relationship_type:"professional_affiliation" }),
    expect.objectContaining({ canonical_organization:"Dartmouth College", relationship_type:"student" }),
  ]));
  const charles = filing("Charles Wolf Jr.");
  expect(charles.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(charles.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type:"military_assignment", role_title:"United States Army service, entered June 1943" }),
  ]));
  expect((await page.goto(`./people/${wolbarst.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name:"The Dartmouth", exact:true }).first()).toBeVisible();
});

test("the conflicting printed spelling is preserved and a rejected candidate is withheld", async ({ page }) => {
  const henry = filing("Henry J Wojciechosws");
  expect(henry.identity_status).toBe("conflicting");
  expect(henry.other_pre_oss_affiliations).toHaveLength(0);
  const edward = filing("Edward K Wolfe Jr.");
  expect(edward.identity_status).toBe("unresolved");
  expect(edward.identity_evidence).not.toMatch(/Charles L\. Wolfe|Edward K\. Beard/);
  expect((await page.goto(`./people/${henry.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name:/Henry J Wojciechosws/ }).first()).toBeVisible();
});
