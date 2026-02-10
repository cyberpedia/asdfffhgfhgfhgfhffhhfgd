export function RolePanel({ role }: { role: 'super_admin' | 'admin' }) {
  return (
    <section className="brutal-card">
      <h2 className="text-xl font-semibold">{role === 'super_admin' ? 'SuperAdmin Control Plane' : 'Admin Operations'}</h2>
      <p>{role === 'super_admin' ? 'Global tenant and policy controls' : 'Challenge and moderation controls'}</p>
    </section>
  );
}
