/**
 * Stat card: icon + label + big value. Used for dashboard metrics.
 */
export function StatCard({ label, value, icon }: { label: string; value: string | number; icon?: string }) {
  return (
    <div className="glass-card stat-card">
      <div className="row">
        <div className="stat-icon">{icon || "💠"}</div>
        <div className="stat-label">{label}</div>
      </div>
      <div className="stat-value">{value}</div>
    </div>
  );
}
