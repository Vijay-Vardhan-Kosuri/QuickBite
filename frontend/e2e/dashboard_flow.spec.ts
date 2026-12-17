import { test, expect } from '@playwright/test'

test('unauthenticated user is redirected from dashboard to login', async ({ page }) => {
  await page.goto('/dashboard')
  await expect(page).toHaveURL(/\/login/)
})
