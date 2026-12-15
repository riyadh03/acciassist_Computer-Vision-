export interface ApiHealth {
  status: 'ok'
  service: string
}

function isApiHealth(value: unknown): value is ApiHealth {
  return (
    typeof value === 'object' &&
    value !== null &&
    'status' in value &&
    value.status === 'ok' &&
    'service' in value &&
    typeof value.service === 'string'
  )
}

export async function getApiHealth(): Promise<ApiHealth> {
  const response = await fetch('/api/health')

  if (!response.ok) {
    throw new Error(`L’API a répondu avec le statut ${response.status}.`)
  }

  const payload: unknown = await response.json()

  if (!isApiHealth(payload)) {
    throw new Error('La réponse de santé de l’API est invalide.')
  }

  return payload
}
