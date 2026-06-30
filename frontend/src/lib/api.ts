// Centralised API client.
//
// Configuration (Vite env vars, build-time):
//   VITE_API_URL   Base URL of the FastAPI backend, e.g. https://hilltrack-api.onrender.com
//   VITE_USE_MOCKS "true" to force the in-browser mock backend
//
// Behaviour: if mocks are forced, OR no backend URL is configured, the app
// serves realistic mock data locally so it remains fully demonstrable as a
// standalone static deployment. Otherwise it talks to the live backend and
// transparently falls back to mocks on network failure.
import axios from 'axios'
import { mock } from './mockData'

const RAW_BASE = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '')
const FORCE_MOCKS = (import.meta.env.VITE_USE_MOCKS as string | undefined) === 'true'

// In dev (vite) default to the local backend; in prod default to mocks unless a URL is set.
const BASE = RAW_BASE ?? (import.meta.env.DEV ? 'http://localhost:8000' : '')

export const USE_MOCKS = FORCE_MOCKS || BASE === ''

const http = axios.create({ baseURL: BASE, timeout: 20000 })

async function withFallback<T>(live: () => Promise<T>, fallback: () => T): Promise<T> {
  if (USE_MOCKS) return fallback()
  try {
    return await live()
  } catch (err) {
    console.warn('[api] live request failed, using mock fallback:', err)
    return fallback()
  }
}

export const api = {
  baseUrl: BASE,
  usingMocks: USE_MOCKS,

  status: () => withFallback(async () => (await http.get('/')).data, mock.status),

  getPatients: () =>
    withFallback(async () => (await http.get('/api/data')).data, mock.getData),

  analyze: () =>
    withFallback(async () => (await http.post('/api/analyze')).data, mock.analyze),

  sync: (records: any[]) =>
    withFallback(async () => (await http.post('/api/sync', records)).data, () => mock.sync(records)),

  recentReports: () =>
    withFallback(async () => (await http.get('/api/recent-reports')).data, mock.recentReports),

  chat: (payload: any) =>
    withFallback(async () => (await http.post('/api/chat', payload)).data, () => mock.chat(payload)),

  // Returns a PDF blob (live) or null when running on mocks.
  generateReport: async (): Promise<Blob | null> => {
    if (USE_MOCKS) return null
    const res = await http.get('/api/generate-report', { responseType: 'blob' })
    return res.data as Blob
  },
}
