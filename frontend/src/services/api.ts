import axios from 'axios'
import { z } from 'zod'

export const baseURL = new URL(
  (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1/').replace(/\/?$/, '/'),
  window.location.origin,
)
const client = axios.create({ baseURL: baseURL.href, timeout: 8500 })
const checks = z.object({
  database: z.boolean(),
  redis: z.boolean(),
  worker: z.boolean().nullable(),
})
const system = z.object({
  name: z.string(),
  version: z.string(),
  modules: z.object({ simulation: z.string(), research: z.string() }),
})

export async function health() {
  return z.object({ status: z.literal('ok') }).parse((await client.get('health/')).data)
}
export async function readiness() {
  const response = await client.get('ready/', {
    validateStatus: (status) => status === 200 || status === 503,
  })
  return checks.parse(response.status === 503 ? response.data.error?.details : response.data.checks)
}
export async function info() {
  return system.parse((await client.get('system/info/')).data)
}
