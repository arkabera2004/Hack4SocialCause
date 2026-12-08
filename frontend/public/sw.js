// Hand-written service worker: caches the app shell on install, and serves a fixed
// set of read-only API calls network-first with a cache fallback, so the citizen app
// still shows the last known risk, alert and shelters with no signal.
const CACHE_NAME = 'teestaguard-v1'
const APP_SHELL = ['/']

const CACHEABLE_API_PATHS = [
  '/api/risk/at',
  '/api/alerts/active',
  '/api/shelters/nearest',
  '/api/villages',
]

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL)))
  self.skipWaiting()
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))),
    ),
  )
  self.clients.claim()
})

async function networkFirst(request) {
  const cache = await caches.open(CACHE_NAME)
  try {
    const response = await fetch(request)
    if (response.ok) cache.put(request, response.clone())
    return response
  } catch (err) {
    const cached = await cache.match(request)
    if (cached) return cached
    throw err
  }
}

self.addEventListener('fetch', (event) => {
  const { request } = event
  if (request.method !== 'GET') return

  const url = new URL(request.url)
  if (url.pathname.startsWith('/uploads') || url.pathname.startsWith('/api/admin')) return

  const isCacheableApi = CACHEABLE_API_PATHS.some((path) => url.pathname.startsWith(path))
  if (isCacheableApi || url.origin === self.location.origin) {
    event.respondWith(networkFirst(request))
  }
})
