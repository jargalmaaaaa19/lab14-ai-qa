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

// Ажил 3: self-healing — AI (Claude Opus 5.5) demo-v2.html-ийн DOM-оос санал болгосон
// локатор (prompts/ajil3.md). #loginBtn алга болсон тул form-ийн submit товчийг
// класс + төрөл + текстээр давхар баталгаажуулж сонгоно.
test('self-healing (AI санал) локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button.btn-primary[type="submit"]', { hasText: 'Нэвтрэх' });
  await expect(btn).toHaveCount(1);
  await btn.click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг + нэрээр (DOM бүтцээс хамааралгүй)
//   npx playwright test -g семантик                       (v1)
//   DEMO=demo-v2.html npx playwright test -g семантик     (v2)
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const btn = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(btn).toBeVisible();
  await btn.click();
});
