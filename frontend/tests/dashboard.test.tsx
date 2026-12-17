import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import i18n from '../src/app/i18n'
import * as api from '../src/services/api'

vi.mock('../src/services/api', () => ({
  baseURL: new URL('http://localhost:8000/api/v1/'),
  health: vi.fn(),
  readiness: vi.fn(),
  info: vi.fn(),
}))

function mount() {
  const client = new QueryClient({ defaultOptions: { queries: { gcTime: 0, retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

beforeEach(async () => {
  await i18n.changeLanguage('en')
  vi.mocked(api.health).mockResolvedValue({ status: 'ok' })
  vi.mocked(api.readiness).mockResolvedValue({ database: true, redis: true, worker: null })
  vi.mocked(api.info).mockResolvedValue({
    name: 'OneNation',
    version: '0.1.0',
    modules: { simulation: '0.1.0', research: '0.1.0' },
  })
})

describe('development dashboard', () => {
  it('shows only confirmed services and distinguishes planned functionality', async () => {
    mount()
    expect(screen.getByRole('heading', { name: 'Development dashboard' })).toBeVisible()
    expect(await screen.findByText('Online')).toBeVisible()
    expect(screen.getAllByText('Ready')).toHaveLength(2)
    expect(screen.getByText('Unconfirmed')).toBeVisible()
    expect(screen.getByText('Planned')).toBeVisible()
  })
  it('navigates between modules and settings', async () => {
    const user = mount()
    for (const name of ['Social', 'Simulation', 'Research', 'Settings']) {
      await user.click(screen.getByRole('link', { name }))
      expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
        name === 'Settings' ? 'Dashboard preferences' : name,
      )
    }
    const field = screen.getByRole('spinbutton')
    await user.clear(field)
    await user.type(field, '1')
    await user.click(screen.getByRole('button', { name: 'Save changes' }))
    expect(await screen.findByText(/whole number/)).toBeVisible()
  })
  it('applies both writing directions and themes', async () => {
    const user = mount()
    await user.click(screen.getByRole('button', { name: 'فارسی' }))
    expect(document.documentElement).toHaveAttribute('dir', 'rtl')
    expect(screen.getByText('داشبورد توسعه')).toBeVisible()
    await user.click(screen.getByRole('button', { name: 'English' }))
    expect(document.documentElement).toHaveAttribute('dir', 'ltr')
    await user.click(screen.getByRole('button', { name: 'Dark theme' }))
    expect(document.documentElement.dataset.theme).toBe('dark')
  })
  it('keeps unresolved checks pending', async () => {
    vi.mocked(api.health).mockReturnValue(new Promise(() => {}))
    mount()
    await waitFor(() => expect(screen.getAllByText('Checking')).toHaveLength(1))
  })
  it('reports an API failure and permits a retry', async () => {
    vi.mocked(api.health).mockRejectedValueOnce(new Error('offline'))
    vi.mocked(api.readiness).mockRejectedValueOnce(new Error('offline'))
    const user = mount()
    expect(await screen.findByRole('alert')).toHaveTextContent(/could not be reached/)
    expect(screen.getByText('Unavailable')).toBeVisible()
    await user.click(screen.getByRole('button', { name: 'Refresh' }))
    expect(await screen.findByText('Online')).toBeVisible()
  })
  it('separates a failed dependency from process health', async () => {
    vi.mocked(api.readiness).mockResolvedValue({ database: false, redis: true, worker: true })
    mount()
    expect(await screen.findByText('Online')).toBeVisible()
    expect(screen.getByText('Unavailable')).toBeVisible()
  })
})
