import { expect, test } from "@playwright/test";

test("Rossetti and Rosetti are reciprocally flagged but retain different profiles", async ({ page }) => {
  expect((await page.goto("./people/30e03df1-a3df-52af-b43a-333c3dc1355a/"))?.ok()).toBeTruthy();
  const peers = page.getByRole("list", { name: "Related indexed records" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX662 !== "1" && !(await peers.count()), "Box 662 is not in this snapshot.");
  await expect(page.getByRole("heading", { level: 1, name: /Stephen O Rossetti/ })).toBeVisible();
  await expect(page.getByText("General office clerk category", { exact: true }).first()).toBeVisible();
  await peers.getByRole("link", { name: "Stephen O Rosetti" }).click();
  await expect(page).toHaveURL(/c88b90aa-01bc-514f-9a0c-7b61f605e125/);
  await expect(peers.getByRole("link", { name: "Stephen O Rossetti" })).toBeVisible();
  await expect(page.getByText("General office clerk category", { exact: true })).toHaveCount(0);
});

test("Rostow’s university education is separate from his documented Columbia employer", async ({ page }) => {
  expect((await page.goto("./people/6dff4a3a-1141-5a4c-8a77-2ea2a7c99ab0/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const balliol = earlier.getByRole("link", { name: "Balliol College", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX662 !== "1" && !(await balliol.count()), "Box 662 is not in this snapshot.");
  await expect(balliol).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .toContainText("Columbia University");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }))
    .not.toContainText("Columbia University");
});

test("Rossow’s separate diplomatic postings are dated without inferring an OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/7547fdbd-1721-5d9f-a455-5b21553e33dc/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  const consul = earlier.getByText("Vice consul, Vancouver", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX662 !== "1" && !(await consul.count()), "Box 662 is not in this snapshot.");
  await expect(consul).toBeVisible();
  await expect(earlier.getByText("Listed in June 1943; exact assignment and OSS dates unknown", { exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }))
    .not.toContainText("Foreign Service");
});
