import type { ReactNode } from "react";

/**
 * Glassmorphism card wrapper with optional header (title/subtitle/actions).
 */
export function GlassCard({ title, subtitle, actions, children, className }: { title?: string; subtitle?: string; actions?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`glass-card ${className || ""}`}>
      {(title || actions) && (
        <div className="row mb" style={{ justifyContent: "space-between" }}>
          <div>
            {title && <h3>{title}</h3>}
            {subtitle && <div className="small muted">{subtitle}</div>}
          </div>
          {actions && <div className="row">{actions}</div>}
        </div>
      )}
      {children}
    </section>
  );
}
