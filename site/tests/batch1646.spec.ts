import { expect, test } from "@playwright/test";

test("Petrou’s documented OSS date is not a civilian employment claim", async ({ page }) => {
  await page.goto("people/bd31016c-22dd-5c52-95ed-bb6805ac9e81/");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }))
    .toContainText("Free Voice of Greece");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .not.toContainText("Free Voice of Greece");
  const evidence = page.getByRole("region", { name: "Evidence and citations" });
  await expect(evidence).toContainText("employee by April 29, 1944");
  await expect(evidence).toContainText("An upper bound on OSS entry; not an appointment date");
  await expect(evidence).toContainText("Request for Irregular Identity Cards");
});

for (const [name, id, box, naid] of [
  ["Petrullo", "3903ccf4-6632-50fb-8439-19ae15af0352", 600, 203226944],
  ["Salaris", "0fa2f26e-4dd1-578a-9417-59d7e7c1cb0b", 672, 203228790],
] as const) {
  test(`${name} shows a paper locator without asserting the jacket is online or reviewed`, async ({ page }) => {
    await page.goto(`people/${id}/`);
    const file = page.getByText("Digital personnel-file material", { exact: true }).locator("..");
    await expect(file).toContainText("does not confirm that the indexed personnel file is available online");
    await expect(page.getByRole("region", { name: "Evidence and citations" }))
      .toContainText(`lists a paper copy in Box ${box}`);
    await expect(page.getByRole("link", { name: `NAID ${naid}`, exact: true }))
      .toHaveAttribute("href", `https://catalog.archives.gov/id/${naid}`);
    await expect(page.getByText("Personnel-file material examined", { exact: true }).locator(".."))
      .toContainText("No");
  });
}
