// Client-side mock dataset so the app is fully demonstrable on a static
// deployment (e.g. Vercel) with no backend running. Mirrors the shape of the
// FastAPI responses in backend/main.py.

export interface MockPatient {
  id: number | string
  name: string
  lat: number
  lng: number
  age: number
  date: string
  disease_type: string
  severity: string
  status: string
  cluster_id?: number
  _outbreak?: boolean
}

const CENTER_LAT = 22.6533
const CENTER_LNG = 92.1789
const FIRST = ['Abdul', 'Mohammad', 'Fatima', 'Ayesha', 'Kamal', 'Rashid', 'Hasina', 'Noor', 'Salim', 'Taslima']
const LAST = ['Ahmed', 'Rahman', 'Hossain', 'Islam', 'Khan', 'Begum', 'Chowdhury', 'Uddin', 'Karim']

const rand = (min: number, max: number) => Math.random() * (max - min) + min
const pick = <T,>(arr: T[]) => arr[Math.floor(Math.random() * arr.length)]
const name = () => `${pick(FIRST)} ${pick(LAST)}`

let store: MockPatient[] = buildBaseline()

function buildBaseline(): MockPatient[] {
  const patients: MockPatient[] = []
  const clusterLat = CENTER_LAT + 0.02
  const clusterLng = CENTER_LNG - 0.03

  for (let i = 0; i < 15; i++) {
    patients.push({
      id: `P-${100 + i}`,
      name: name(),
      lat: clusterLat + rand(-0.002, 0.002),
      lng: clusterLng + rand(-0.002, 0.002),
      age: Math.floor(rand(5, 75)),
      date: new Date().toISOString().slice(0, 10),
      disease_type: 'Suspected Malaria',
      severity: pick(['High', 'Critical']),
      status: 'Normal',
      _outbreak: true,
    })
  }
  for (let i = 0; i < 35; i++) {
    patients.push({
      id: `P-${200 + i}`,
      name: name(),
      lat: CENTER_LAT + rand(-0.1, 0.1),
      lng: CENTER_LNG + rand(-0.1, 0.1),
      age: Math.floor(rand(8, 80)),
      date: new Date().toISOString().slice(0, 10),
      disease_type: 'General',
      severity: pick(['Low', 'Moderate']),
      status: 'Normal',
      _outbreak: false,
    })
  }
  return patients.sort(() => Math.random() - 0.5)
}

export const mock = {
  status: () => ({ status: 'HillTrack Pulse Online (Demo Mode)', version: '1.0.0' }),

  getData: () => ({
    patients: store,
    total_count: store.length,
    background_data: store.length,
    volunteer_data: 0,
  }),

  analyze: () => {
    let cluster = false
    store = store.map((p) => {
      if (p._outbreak) {
        cluster = true
        return { ...p, cluster_id: 0, status: 'Critical' }
      }
      return { ...p, cluster_id: -1 }
    })
    return {
      success: true,
      cluster_detected: cluster,
      message: 'AI Analysis Complete. Epidemic Cluster Detected in Jurachhari Valley.',
      data: store,
    }
  },

  sync: (records: any[]) => {
    let id = store.length + 1000
    for (const r of records) {
      store.push({
        id: id++,
        name: r.patientName ?? `Patient ${id}`,
        lat: r.lat ?? CENTER_LAT,
        lng: r.lng ?? CENTER_LNG,
        age: Number(r.age) || 30,
        date: new Date().toISOString().slice(0, 10),
        disease_type: r.symptoms ?? r.diseaseType ?? 'Unknown',
        severity: r.severity ?? 'Moderate',
        status: r.status ?? 'Normal',
        _outbreak: false,
      })
    }
    return {
      status: 'success',
      synced_count: records.length,
      message: `Successfully synced ${records.length} record(s). Total patients: ${store.length}`,
    }
  },

  recentReports: () => ({
    reports: Array.from({ length: 5 }).map((_, i) => ({
      patient_name: `Patient ${String.fromCharCode(65 + i)}`,
      disease: pick(['Malaria', 'Dengue', 'Routine Checkup', 'Fever']),
      location: pick(['Rangamati', 'Khagrachari', 'Bandarban', 'Jurachhari']),
      volunteer_id: `VOL-${Math.floor(rand(100, 999))}`,
      timestamp: new Date().toISOString(),
      severity: pick(['Low', 'Moderate', 'High']),
    })),
  }),

  chat: (payload: any) => ({
    success: true,
    model: 'demo',
    has_patient_context: !!payload?.patient_data,
    response:
      `[Demo response] Based on the reported symptoms, monitor the patient's ` +
      `temperature and hydration closely. For persistent high fever consider ` +
      `antimalarial assessment and arrange evacuation if neurological symptoms ` +
      `appear. Connect a live backend (set VITE_API_URL) for full AI consultation.`,
  }),
}
