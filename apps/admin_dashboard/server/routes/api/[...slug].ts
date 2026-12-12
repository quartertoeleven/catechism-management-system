/**
 * Dev-only proxy from the Nuxt origin to the FastAPI BFF.
 *
 * In production the edge reverse proxy routes `/api/*` straight to the API,
 * so this route keeps the public URL contract identical locally.
 * `proxyRequest` forwards cookies, request bodies and upstream 3xx responses.
 */
export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig(event)
  const slug = getRouterParam(event, 'slug') ?? ''
  const { search } = getRequestURL(event)

  return proxyRequest(event, `${config.bffBaseUrl}/api/${slug}${search}`, {
    fetchOptions: { redirect: 'manual' }
  })
})
