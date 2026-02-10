import { z } from 'zod';

const envSchema = z.object({
  NEXT_PUBLIC_API_BASE_URL: z.string().url(),
  NEXT_PUBLIC_REQUEST_SIGNING_KEY: z.string().min(16),
  NEXT_PUBLIC_ENABLE_PWA: z.coerce.boolean().optional().default(false)
});

export const env = envSchema.parse({
  NEXT_PUBLIC_API_BASE_URL: process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000',
  NEXT_PUBLIC_REQUEST_SIGNING_KEY: process.env.NEXT_PUBLIC_REQUEST_SIGNING_KEY ?? 'dev-signing-key-0000',
  NEXT_PUBLIC_ENABLE_PWA: process.env.NEXT_PUBLIC_ENABLE_PWA
});
