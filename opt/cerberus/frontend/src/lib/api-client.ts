import axios from 'axios';
import { env } from '@/lib/env';

async function signRequest(payload: string): Promise<string> {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey(
    'raw',
    enc.encode(env.NEXT_PUBLIC_REQUEST_SIGNING_KEY),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign']
  );
  const signature = await crypto.subtle.sign('HMAC', key, enc.encode(payload));
  return Array.from(new Uint8Array(signature)).map((x) => x.toString(16).padStart(2, '0')).join('');
}

export const api = axios.create({
  baseURL: env.NEXT_PUBLIC_API_BASE_URL,
  headers: { 'Content-Type': 'application/json' }
});

api.interceptors.request.use(async (config) => {
  const token = typeof window !== 'undefined' ? localStorage.getItem('cerberus_token') : null;
  if (token) config.headers.Authorization = `Bearer ${token}`;

  const payload = config.data ? JSON.stringify(config.data) : '';
  config.headers['X-Cerberus-Sig'] = await signRequest(payload);
  return config;
});
