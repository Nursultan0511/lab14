import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// AI-аас demo-v2.html-ийн DOM-д тулгуурлан санал болгосон: .btn.btn-primary.
// class нь шинэ дизайнтай хамт ирсэн тул энэ нь түр зуурын засвар; semantic нэр илүү тогтвортой.
test(`self-healing CSS локатор — ${DEMO}`, async ({ page }) => {
  test.skip(DEMO !== 'demo-v2.html', 'Энэ локатор v2-ийн DOM өөрчлөлтийг засах жишээ.');
  await page.goto(pageUrl(DEMO));
  await page.locator('button.btn.btn-primary').click();
});

test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click({ force: true });
});
