import Link from 'next/link';

export default function HomePage() {
  return (
    <main className="mx-auto max-w-5xl p-6 grid gap-4">
      <h1 className="text-4xl font-bold">CERBERUS_UI</h1>
      <p>Swiss-grid inspired interface with accessibility-first defaults.</p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <Link href="/login" className="brutal-card">Login</Link>
        <Link href="/challenges" className="brutal-card">Challenges</Link>
        <Link href="/admin" className="brutal-card">Admin</Link>
      </div>
    </main>
  );
}
