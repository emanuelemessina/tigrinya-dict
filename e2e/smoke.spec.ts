import { expect, test } from '@playwright/test';

const SHOTS = process.env.SHOTS;

test('Ge’ez search → colored results → entry', async ({ page }) => {
  await page.goto('./');
  const input = page.getByRole('searchbox', { name: 'Search' });
  await input.fill('ሰላም');
  await expect(page.locator('.mode')).toHaveText('ግዕዝ');
  const first = page.locator('.results li').first();
  await expect(first).toContainText('selam');
  // headword letters carry leg/vowel data for coloring
  await expect(first.locator('.fidel [data-l]').first()).toHaveAttribute('data-o', /\d/);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/results-geez.png` });

  await first.click();
  await expect(page).toHaveURL(/#\/w\/\d+/);
  await expect(page.locator('h1')).toHaveText('ሰላም');
  await expect(page.locator('.ipa')).toContainText('/');
  await expect(page.locator('.examples li').first()).toBeVisible();
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/entry.png`, fullPage: true });

  await page.locator('.back').click();
  await expect(input).toHaveValue('ሰላም');
});

test('English and romanized modes', async ({ page }) => {
  await page.goto('./');
  const input = page.getByRole('searchbox', { name: 'Search' });
  await expect(page.locator('.mode')).toHaveText('EN');
  await input.fill('water');
  await expect(page.locator('.results li').first()).toContainText('water');
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/results-en.png` });

  await page.locator('.mode').click();
  await expect(page.locator('.mode')).toHaveText('TI');
  await input.fill('selam');
  await expect(page.locator('.results li').first()).toContainText('ሰላም');
});

test('about page shows the color legend', async ({ page }) => {
  await page.goto('./#/about');
  await expect(page.locator('.legend td')).toHaveCount(28);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/about.png`, fullPage: true });
});
