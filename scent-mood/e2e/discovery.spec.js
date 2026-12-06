import { expect, test } from '@playwright/test'

test('posts Mysterious + Cherry + Evening and explains the result in the browser', async ({ page, browser }) => {
  await page.goto('/')
  await page.getByRole('link', { name: 'Explore scents' }).click()
  await page.getByRole('button', { name: /Mysterious/ }).click()
  await page.getByRole('button', { name: /Cozy/ }).click()
  await page.getByRole('button', { name: /Joyful/ }).click()
  await expect(page.getByRole('button', { name: /Joyful/ })).toHaveAttribute('aria-pressed', 'false')
  await page.getByRole('button', { name: /Cozy/ }).click()
  await page.getByLabel('Preferred note').selectOption('Cherry')
  await page.getByLabel('Time of day').selectOption('Evening')
  const sent = page.waitForRequest(request =>
    request.url().endsWith('/api/recommendations') && request.method() === 'POST')
  await page.getByRole('button', { name: 'Find fragrances' }).click()
  expect((await sent).postDataJSON()).toEqual({
    moods: ['mysterious'], preferredNote: 'Cherry', family: '', timeOfDay: 'Evening',
  })
  const results = page.getByRole('region', { name: 'Your recommendations' })
  await expect(results.getByRole('article')).toHaveCount(3)
  const first = results.getByRole('article').first()
  await expect(first.getByRole('heading', { name: 'Lost Cherry' })).toBeVisible()
  await expect(first).toContainText('Mysterious')
  await expect(first).toContainText(/contains Black Cherry/i)
  await expect(results).toContainText('Does not contain Cherry.')
  await expect(results.getByRole('heading', { name: 'Warm Cotton' })).toHaveCount(0)
  await expect(results.getByRole('heading', { name: 'Whipped Cherry' })).toHaveCount(0)
  const name = await first.getByRole('heading', { level: 3 }).innerText()
  await first.getByRole('button', { name: 'Save ' + name }).click()
  await expect(first.getByRole('button', { name: 'Remove ' + name })).toBeEnabled()
  await page.getByRole('link', { name: 'Shortlist', exact: true }).click()
  await page.reload()
  await expect(page.getByRole('heading', { name, exact: true })).toBeVisible()

  const other = await browser.newPage()
  try {
    await other.goto(new URL('/shortlist', page.url()).href)
    await expect(other.getByRole('link', { name: 'Browse catalog' })).toBeVisible()
  } finally {
    await other.close()
  }

  await page.getByRole('button', { name: 'Remove ' + name }).click()
  await expect(page.getByRole('link', { name: 'Browse catalog' })).toBeVisible()
})

test('combines catalog search with all selected notes and clears the filters', async ({ page }) => {
  await page.goto('/catalog')
  await expect(page.getByRole('article').first()).toBeVisible()
  await page.getByRole('searchbox', { name: 'Fragrance or brand' }).fill('iMaGiNaRy')
  await page.locator('summary').filter({ hasText: 'Filter by notes' }).click()
  await page.getByRole('searchbox', { name: 'Search notes' }).fill('berga')
  await page.getByRole('checkbox', { name: 'Bergamot', exact: true }).check()
  await page.getByRole('searchbox', { name: 'Search notes' }).fill('grape')
  await page.getByRole('checkbox', { name: 'Grapefruit', exact: true }).check()
  await page.getByLabel('Season').selectOption('Summer')
  await page.getByLabel('Time of day').selectOption('Evening')
  await page.getByRole('button', { name: 'Search catalog' }).click()
  await expect(page.getByRole('article')).toHaveCount(1)
  await expect(page.getByRole('heading', { name: 'Falling into the Sea' })).toBeVisible()
  await page.getByLabel('Fragrance family').selectOption('Gourmand')
  await page.getByRole('button', { name: 'Search catalog' }).click()
  await expect(page.getByText('No fragrances found.', { exact: false })).toBeVisible()
  await page.getByRole('button', { name: 'Clear filters' }).click()
  await expect(page.getByRole('article').nth(4)).toBeVisible()

  await page.getByLabel('Season').selectOption('Winter')
  await page.getByLabel('Time of day').selectOption('Day')
  await page.getByRole('button', { name: 'Search catalog' }).click()
  await expect(page.getByRole('heading', { name: 'Warm Cotton' })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Lost Cherry' })).toHaveCount(0)

  await page.getByRole('button', { name: 'Clear filters' }).click()
  await page.getByRole('searchbox', { name: 'Fragrance or brand' }).fill('lOsT')
  await page.getByRole('button', { name: 'Search catalog' }).click()
  await expect(page.getByRole('article')).toHaveCount(1)
  await expect(page.getByRole('heading', { name: 'Lost Cherry' })).toBeVisible()

  const exact = await page.request.get('/api/catalog', { params: { notes: 'black cherry' } })
  expect((await exact.json()).map(item => item.id)).toEqual(['lost-cherry'])
  const generic = await page.request.get('/api/catalog', { params: { notes: 'cherry' } })
  expect(await generic.json()).toEqual([])
})

test('recovers from an incompatible refinement and fits a narrow screen', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Find your scent' })).toBeVisible()
  await page.getByRole('link', { name: 'Explore scents' }).click()
  await page.getByRole('button', { name: /Mysterious/ }).click()
  await page.getByLabel('Fragrance family').selectOption('Floral')
  await page.getByLabel('Time of day').selectOption('Evening')
  await page.getByRole('button', { name: 'Find fragrances' }).click()
  await expect(page.getByText('No fragrances match these choices.')).toBeVisible()
  await page.getByRole('button', { name: 'Clear family filter' }).click()
  await expect(page.getByRole('article').first()).toBeVisible()
  await expect(page.getByLabel('Time of day')).toHaveValue('Evening')
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
})
test('tabs opened together share one visitor, so a save is not stranded', async ({ browser, playwright, baseURL }) => {
  const context = await browser.newContext({ baseURL })
  const server = await playwright.request.newContext({ baseURL })
  try {
    // The server answers the first tab's cookie-less request at once, but the response (and its new
    // visitor cookie) reaches the browser late, as on a slow connection. Without coordination the
    // second tab gets its own visitor in the meantime, and the late cookie then strands its save.
    let held = false
    await context.route('**/api/shortlist', async route => {
      if (held || route.request().method() !== 'GET') return route.continue()
      held = true
      const response = await server.get('/api/shortlist')
      await new Promise(resolve => setTimeout(resolve, 2500))
      await route.fulfill({ response })
    })
    const first = await context.newPage()
    const second = await context.newPage()
    const firstRequest = first.waitForRequest(request => request.url().endsWith('/api/shortlist'))
    const firstLoad = first.goto('/shortlist')
    await firstRequest

    await second.goto('/catalog')
    await second.getByRole('button', { name: 'Save Lost Cherry' }).click()
    await expect(second.getByRole('button', { name: 'Remove Lost Cherry' })).toBeEnabled()
    await firstLoad
    await expect(first.getByRole('link', { name: 'Browse catalog' })
      .or(first.getByRole('heading', { name: 'Lost Cherry', exact: true }))).toBeVisible()

    await second.goto('/shortlist')
    await expect(second.getByRole('heading', { name: 'Lost Cherry', exact: true })).toBeVisible()
    await first.reload()
    await expect(first.getByRole('heading', { name: 'Lost Cherry', exact: true })).toBeVisible()
    await first.getByRole('button', { name: 'Remove Lost Cherry' }).click()
    await expect(first.getByRole('link', { name: 'Browse catalog' })).toBeVisible()
  } finally {
    await context.close()
    await server.dispose()
  }
})

test('still saves and lists the shortlist in a browser without Web Locks', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(Navigator.prototype, 'locks', { get: () => undefined }))
  await page.goto('/catalog')
  expect(await page.evaluate(() => navigator.locks)).toBeUndefined()
  await page.getByRole('button', { name: 'Save Lost Cherry' }).click()
  await expect(page.getByRole('button', { name: 'Remove Lost Cherry' })).toBeEnabled()
  await page.goto('/shortlist')
  await expect(page.getByRole('heading', { name: 'Lost Cherry', exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Remove Lost Cherry' }).click()
  await expect(page.getByRole('link', { name: 'Browse catalog' })).toBeVisible()
})

test('keeps pages usable and offers a retry while the API is unavailable', async ({ page }) => {
  let down = true
  await page.route('**/api/**', route => down
    ? route.fulfill({ status: 502, contentType: 'text/html', body: '<h1>Bad Gateway</h1>' })
    : route.continue())
  await page.goto('/shortlist')
  await expect(page.getByRole('heading', { name: 'Shortlist' })).toBeVisible()
  const alert = page.getByRole('alert').filter({ hasText: 'The fragrance service is unavailable' })
  await expect(alert).toBeVisible()

  down = false
  await alert.getByRole('button', { name: 'Try again' }).click()
  await expect(page.getByRole('link', { name: 'Browse catalog' })).toBeVisible()
  await expect(alert).toHaveCount(0)
})

test('lists the shortlist newest first from one visitor only', async ({ request, playwright, baseURL }) => {
  await request.get('/api/shortlist')
  const ids = ['lost-cherry', 'the-language-of-glaciers']
  try {
    for (const id of ids) expect((await request.put('/api/shortlist/' + id)).status()).toBe(204)
    const saved = await (await request.get('/api/shortlist')).json()
    expect(saved.map(item => item.id)).toEqual([...ids].reverse())

    const stranger = await playwright.request.newContext({ baseURL })
    try {
      expect(await (await stranger.get('/api/shortlist')).json()).toEqual([])
    } finally {
      await stranger.dispose()
    }
  } finally {
    for (const id of ids) await request.delete('/api/shortlist/' + id)
  }
})

test('loads the PostgreSQL catalog and saves an expanded catalog fragrance', async ({ request }) => {
  const catalogResponse = await request.get('/api/catalog')
  expect(catalogResponse.ok()).toBeTruthy()

  const catalog = await catalogResponse.json()
  expect(catalog.length).toBeGreaterThanOrEqual(28)

  const fragrance = catalog.find(
    item => item.id === 'the-language-of-glaciers'
  )

  expect(fragrance).toBeDefined()
  expect(fragrance.name).toBe('The Language of Glaciers')

  const initialShortlist = await request.get('/api/shortlist')
  expect(initialShortlist.ok()).toBeTruthy()

  try {
    const saveResponse = await request.put(
      '/api/shortlist/the-language-of-glaciers'
    )

    expect(saveResponse.status()).toBe(204)

    const shortlistResponse = await request.get('/api/shortlist')
    expect(shortlistResponse.ok()).toBeTruthy()

    const shortlist = await shortlistResponse.json()

    expect(shortlist).toEqual(
      expect.arrayContaining([
        expect.objectContaining({
          id: 'the-language-of-glaciers'
        })
      ])
    )
  } finally {
    const removeResponse = await request.delete(
      '/api/shortlist/the-language-of-glaciers'
    )

    expect(removeResponse.status()).toBe(204)
  }
})
