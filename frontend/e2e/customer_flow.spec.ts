import { test, expect } from '@playwright/test'

test('customer can browse restaurants and view login page', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('QuickBite')).toBeVisible()
  await page.getByRole('link', { name: 'Sign in' }).click()
  await expect(page.getByText('Sign in to QuickBite')).toBeVisible()
})
