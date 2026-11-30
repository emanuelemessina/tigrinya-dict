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

test('speaker button plays the word clip', async ({ page }) => {
  // Record what gets played: duration and peak of each decoded clip.
  await page.addInitScript(() => {
    const w = window as unknown as { clips: { seconds: number; peak: number }[] };
    w.clips = [];
    const decode = AudioContext.prototype.decodeAudioData;
    AudioContext.prototype.decodeAudioData = async function (data: ArrayBuffer) {
      const buf = await decode.call(this, data);
      let peak = 0;
      for (const v of buf.getChannelData(0)) peak = Math.max(peak, Math.abs(v));
      w.clips.push({ seconds: buf.duration, peak });
      return buf;
    } as typeof decode;
  });
  await page.goto('./');
  await page.getByRole('searchbox', { name: 'Search' }).fill('ሰላም');
  await page.locator('.results li').first().click();
  await expect(page.locator('h1')).toHaveText('ሰላም');

  const speak = page.locator('.pron .speak');
  await speak.click();
  await expect
    .poll(() => page.evaluate(() => (window as unknown as { clips: unknown[] }).clips.length), {
      timeout: 10_000,
    })
    .toBe(1);
  const [clip] = await page.evaluate(() => (window as unknown as { clips: { seconds: number; peak: number }[] }).clips);
  expect(clip!.seconds).toBeGreaterThan(0.3);
  expect(clip!.seconds).toBeLessThan(3);
  expect(clip!.peak).toBeGreaterThan(0.05);
  await expect(page.locator('.tts-error')).toHaveCount(0);
});
