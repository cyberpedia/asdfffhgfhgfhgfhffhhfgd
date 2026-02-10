import { RolePanel } from '@/components/admin/role-panel';
import { AdminPrivacyDashboard } from '@/components/privacy/AdminPrivacyDashboard';

export default function AdminPage() {
  return (
    <main className="mx-auto max-w-6xl p-6 grid gap-4">
      <h1 className="text-3xl font-bold">Admin Dashboard</h1>
      <div className="grid md:grid-cols-2 gap-4">
        <RolePanel role="super_admin" />
        <RolePanel role="admin" />
      </div>
      <AdminPrivacyDashboard />
    </main>
  );
}
