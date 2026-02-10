'use client';

import { useState } from 'react';
import { api } from '@/lib/api-client';

export function GDPRControls() {
  const [message, setMessage] = useState('');

  async function downloadData() {
    const res = await api.post('/api/v1/user/request-export', { user_id: 'demo-user' });
    setMessage(`Export prepared: ${res.data.export_id}`);
  }

  async function deleteAccount() {
    const res = await api.delete('/api/v1/user/account', { data: { user_id: 'demo-user' } });
    setMessage(`Deletion requested. Grace ends: ${res.data.grace_end}`);
  }

  return (
    <section className="brutal-card grid gap-2">
      <h2 className="text-xl font-bold">GDPR Controls</h2>
      <div className="flex flex-wrap gap-2">
        <button type="button" className="border p-2" onClick={() => void downloadData()}>Download My Data</button>
        <button type="button" className="border-2 border-red-600 text-red-700 p-2" onClick={() => void deleteAccount()}>Delete Account (30-day countdown)</button>
      </div>
      {message ? <p className="text-sm" aria-live="polite">{message}</p> : null}
    </section>
  );
}
