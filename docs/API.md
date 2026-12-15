# مستندات API

پیشوند کل APIها: `/api/v1`

## Authentication

| متد | مسیر | توضیح |
|------|------|-------|
| POST | `/auth/login` | ورود کاربر (ادمین یا نماینده) و دریافت توکن JWT |

## Admin (نیاز به نقش `SUPER_ADMIN`)

| متد | مسیر | توضیح |
|------|------|-------|
| GET | `/admin/overview` | بررسی وضعیت پنل ادمین |
| GET | `/admin/resellers` | لیست نماینده‌ها (با موجودی کیف‌پول) |
| POST | `/admin/resellers` | ایجاد نماینده جدید |
| POST | `/admin/resellers/{id}/wallet/credit` | شارژ کیف‌پول نماینده |
| POST | `/admin/resellers/{id}/wallet/debit` | کسر از کیف‌پول نماینده |
| GET | `/admin/resellers/{id}/wallet/transactions` | تاریخچه تراکنش‌های کیف‌پول |
| POST | `/admin/plans` | ایجاد پلن جدید |
| GET | `/admin/plans` | لیست پلن‌ها |
| PATCH | `/admin/plans/{id}` | ویرایش پلن |
| PUT | `/admin/resellers/{id}/pricing/{plan_id}` | تعیین قیمت مخصوص نماینده برای یک پلن |
| GET | `/admin/orders` | لیست تمام سفارشات (با نام نمایندگان/مشتریان/پلن/سرور) |
| POST | `/admin/countries` | ایجاد کشور |
| GET | `/admin/countries` | لیست کشورها |
| POST | `/admin/providers` | ارائه‌دهنده میزبانی جدید |
| GET | `/admin/providers` | لیست ارائه‌دهندگان |
| POST | `/admin/servers` | افزودن سرور |
| GET | `/admin/servers` | لیست سرورها |
| PATCH | `/admin/servers/{id}` | به‌روزرسانی وضعیت سرور |
| POST | `/admin/server-groups` | ایجاد گروه سرور |

## Reseller (نیاز به نقش `RESELLER`)

| متد | مسیر | توضیح |
|------|------|-------|
| GET | `/reseller/wallet` | موجودی کیف‌پول نماینده |
| GET | `/reseller/wallet/transactions` | تاریخچه تراکنش‌ها |
| POST | `/reseller/customers` | ایجاد مشتری جدید |
| GET | `/reseller/customers` | لیست مشتریان خود |
| PATCH | `/reseller/customers/{id}` | ویرایش مشتری |
| GET | `/reseller/customers/{id}/subscriptions` | اشتراک‌های یک مشتری |
| POST | `/reseller/orders` | ثبت سفارش جدید (با کلید یکتا idempotency) |
| GET | `/reseller/orders` | لیست سفارشات خود |
| GET | `/reseller/subscriptions` | لیست اشتراک‌های خود |
| GET | `/reseller/subscriptions/{id}` | جزئیات یک اشتراک |
| GET | `/reseller/servers` | لیست سرورهای قابل استفاده |

## Plans (عمومی برای کاربران وارد شده)

| متد | مسیر | توضیح |
|------|------|-------|
| GET | `/plans` | پلن‌های فعال و قابل خرید (با قیمتractical) |

## Health

| متد | مسیر | توضیح |
|------|------|-------|
| GET | `/api/v1/health` | بررسی سلامت سرویس backend |

## نکات مهم

- هر پاسخ خطا شامل فیلد `detail` است.
- مبالغ مالی به صورت عدد صحیح (تومان) ارسال و دریافت می‌شوند.
- توکن JWT در هدر `Authorization: Bearer <token>` ارسال می‌شود.
- ارائه‌دهنده `FakeProvider` شبیه‌سازی شده است؛ داده‌های آن به عنوان **تستی** علامت‌گذاری می‌شوند.
