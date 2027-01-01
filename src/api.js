let csrfToken = '';
export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}
export async function refreshCsrf() {
  const response = await fetch('/api/auth/csrf', { credentials: 'include', cache: 'no-store' });
  if (!response.ok) throw new ApiError('Could not prepare a secure request.', response.status);
  const data = await response.json();
  csrfToken = data.token;
  return csrfToken;
}
export async function api(path, options = {}) {
  const method = (options.method || 'GET').toUpperCase();
  const unsafe = !['GET', 'HEAD', 'OPTIONS'].includes(method);
  const headers = { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.headers || {}) };
  if (unsafe) {
    if (!csrfToken) await refreshCsrf();
    headers['X-CSRF-Token'] = csrfToken;
  }
  const send = () => fetch(`/api${path}`, {
    ...options,
    method,
    headers,
    credentials: 'include',
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  let response = await send();
  let data = await response.json().catch(() => ({}));
  // Another tab may have refreshed the shared cookie just before this request.
  if (unsafe && response.status === 403 && data.detail === 'CSRF validation failed') {
    await refreshCsrf();
    headers['X-CSRF-Token'] = csrfToken;
    response = await send();
    data = await response.json().catch(() => ({}));
  }
  if (!response.ok) throw new ApiError(data.detail || 'Something went wrong. Please try again.', response.status);
  return data;
}
