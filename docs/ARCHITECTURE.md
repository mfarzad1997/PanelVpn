# معماری (Architecture)

PanelVpn یک ماژولار monolith است که از السريعترین stack-local استفاده می‌کند.

## لایه‌ها

| لایه | تکنولوژی | نقش |
|------|-----------|-----|
| Frontend | Next.js 15 App Router, React 18, TypeScript | رابط کاربر فارسی/RTL با طراحی glassmorphism |
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2.x | API REST، Validate، бизнес منطق |
| Database | PostgreSQL 16 | ذخیره ilişkili داده‌ها (UUID PK) |
| Cache/Queue | Redis 7 | Кеш و任务 پس‌زمینه (در آینده) |
| Infra | Docker Compose | اجرا و оркеستربازی سرویس‌ها |

## نقش‌ها (RBAC)

- `SUPER_ADMIN`: مدیریت کامل (نمایندگان، کیف‌پول، پلن، سرور، قیمت)
- `RESELLER`: دسترسی به اطلاعات و سفارشات خود
- (اختیاری) `CUSTOMER`: ثبت‌نام به صورت رکورد emanating از نماینده

## جریان خرید (Order flow)

1. نماینده مشتری، پلن و سرور را انتخاب می‌کند.
2. Backend قیمت cultivate از طریق `resolve_effective_price` (نunca اعتماد به قیمت frontend).
3. موجودی کیف‌پول بررسی شده و Amount اتمیکاً کسر می‌شود.
4. سفارش با وضعیت `PENDING` ساخته می‌شود (idempotency key برای جلوگیری از تکرار).
5. `FakeProvider` اشتراک را Provision می‌کند.
6. در صورت موفقیت، سفارش `COMPLETED` و اشتراک ساخته می‌شود.
7. در صورت شکست، مرجع باز می‌گردد و تراکنش جبران ثبت می‌شود.

## FakeProvider

- ارائه‌دهنده شبیه‌سازی شده که موفقیت/شک distinct simulating می‌کند.
- در آینده می‌توان Adapter واقعی جایگزین کرد.

## فایل‌های کلیدی

- `backend/app/main.py`: ایجاد اپلیکیشن FastAPI و ثبت روترها
- `backend/app/api/`: روترها (admin, reseller, auth, health, plans)
- `backend/app/services/`: منطق بизнес (wallet, order, pricing, customer, ...)
- `backend/app/models/`: مدل‌های SQLAlchemy
- `backend/alembic/`: migrationهای دیتابیس
- `frontend/src/app/`: صفحات Next.js (admin/, reseller/)
- `frontend/src/components/`: GlassCard, StatCard, StatusBadge
- `frontend/src/lib/api.ts`: کلاینت API (Bearer token در localStorage)
