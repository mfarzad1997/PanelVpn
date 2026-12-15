/**
 * Status badge mapping English status codes to Persian labels with color.
 */
export function StatusBadge({ status }: { status: string }) {
  const map: Record<string, { cls: string; label: string }> = {
    ACTIVE: { cls: "badge-success", label: "فعال" },
    COMPLETED: { cls: "badge-success", label: "تکمیل‌شده" },
    PENDING: { cls: "badge-warning", label: "در انتظار" },
    FAILED: { cls: "badge-danger", label: "ناموفق" },
    CANCELLED: { cls: "badge-muted", label: "لغو" },
    MAINTENANCE: { cls: "badge-warning", label: "نگهداری" },
    DISABLED: { cls: "badge-muted", label: "غیرفعال" },
    FULL: { cls: "badge-warning", label: "کامل" },
    UNHEALTHY: { cls: "badge-danger", label: "بداهت" },
    HEALTHY: { cls: "badge-success", label: "سالم" },
    RUNNING: { cls: "badge-success", label: "در حال اجرا" },
    SUPER_ADMIN: { cls: "badge-info", label: "مدیر کل" },
    RESELLER: { cls: "badge-info", label: "نماینده" },
    CUSTOMER: { cls: "badge-muted", label: "مشتری" },
  };
  const item = map[status] || { cls: "badge-muted", label: status };
  return <span className={`badge ${item.cls}`}>{item.label}</span>;
}
