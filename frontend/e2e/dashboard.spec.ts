import { test, expect } from '@playwright/test'

for (const width of [360, 1366]) {
  test('live dashboard at ' + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('/')
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl')
    await expect(page.getByText('متصل', { exact: true })).toBeVisible()
    await expect(page.locator('.service').nth(1)).toContainText('آماده')
    await expect(page.locator('.service').nth(2)).toContainText('آماده')
    await expect(page.locator('.installed')).toHaveCount(2)
    await expect(page.locator('body')).toHaveJSProperty('scrollWidth', width)
    await page.getByRole('button', { name: 'English' }).click()
    await expect(page.locator('html')).toHaveAttribute('dir', 'ltr')
    await expect(page.getByText('Online', { exact: true })).toBeVisible()
    await expect(page.locator('body')).toHaveJSProperty('scrollWidth', width)
    await page.getByRole('button', { name: 'Dark theme' }).click()
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
    await page.getByRole('link', { name: 'Simulation', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'Simulation', exact: true })).toBeVisible()
  })
}
