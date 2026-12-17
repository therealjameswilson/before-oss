import { expect, test } from "@playwright/test";

const person = "people/a6c2db1a-f89d-5b02-bc1a-28d478c1b5cc/";
const aeromarine = "organizations/28bec480-5966-536f-b842-087e51fdf4c4/";
const florida = "organizations/6d90f2c6-39f8-5be9-998c-4a7c87da60aa/";

test("Bonnell's two early airline roles stay separate from his last employer", async ({ page }) => {
  await page.goto(person);
  const earlier = page.getByRole("region", {
    name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
  });
  await expect(earlier).toContainText("Airline manager and organizer");
  await expect(earlier).toContainText("Supervisor of airline operations");
  await expect(earlier.getByRole("link", { name: "Florida-West Indies Airway", exact: true })).toHaveCount(1);
  await expect(earlier.getByRole("link", { name: "Aeromarine West Indies Airways", exact: true })).toHaveCount(1);
  for (const name of ["Immediate pre-OSS affiliation", "Last civilian employer before service"]) {
    const region = page.getByRole("region", { name });
    await expect(region).not.toContainText("Florida-West Indies Airway");
    await expect(region).not.toContainText("Aeromarine West Indies Airways");
  }
  const evidence = page.getByRole("region", { name: "Evidence and citations" });
  await expect(evidence).toContainText("printed p. 1589");
  await expect(evidence).toContainText("Aircraft Year Book, 1921");
});

test("both independently documented historical airlines have direct organization profiles", async ({ page }) => {
  for (const [url, title] of [[florida, "Florida-West Indies Airway"], [aeromarine, "Aeromarine West Indies Airways"]]) {
    await page.goto(url);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(title);
    await expect(page.getByRole("link", { name: /Bonnell/ }).first()).toHaveAttribute("href", /a6c2db1a-f89d-5b02-bc1a-28d478c1b5cc/);
  }
});

test("the Interior register by itself does not establish an employer for Harvey", async ({ page }) => {
  await page.goto("people/776901c6-2930-55e7-94f0-df46ce51e6f0/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("John Harvey");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Department of the Interior");
});
