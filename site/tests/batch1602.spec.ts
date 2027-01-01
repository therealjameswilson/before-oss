import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

test("Orlandi appears in Oil Companies with an inspectable named employment claim", async ({ page }) => {
  const person = people.find((p) => p.display_name === "John T Orlandi");
  expect(person?.identity_status).toBe("confirmed");
  expect(person?.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person?.last_civilian_pre_service).toHaveLength(0);
  expect((await page.goto("./oil-companies/"))?.status()).toBe(200);
  const list = page.getByRole("region", { name: "Oil company work list" });
  await expect(list.getByRole("link", { name: "Quaker State Oil Company", exact: true })).toBeVisible();
  await list.getByRole("link", { name: "John T Orlandi", exact: true }).click();
  await expect(page.getByRole("heading", { name: "John T Orlandi", exact: true })).toBeVisible();
  await expect(page.getByText("Laboratory technician", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Minutes of OSS personnel interviews in Italy: John T. Orlandi", exact: true }).first()).toBeVisible();
});
