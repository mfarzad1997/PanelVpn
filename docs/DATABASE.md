# schéma دیتابیس (Database)

تمام جداول از کلید اولیه UUID استفاده می‌کنند و Timestamps `created_at` / `updated_at` دارند.

## جداول

| جدول | توضیح |
|-------|-------|
| `users` | کاربران سیستم (ایمیل، هش رمز، نقش، فعال/غیرفعال) |
| `reseller_profiles` | پروفایل نمایندگان (ارتباط ۱:۱ با users) |
| `customers` | مشتریان هر نماینده |
| `wallets` | کیف‌پول‌های نمایندگان (موجودی cached) |
| `wallet_transactions` | ثبتنام ثابتTranzactions (CHARGE, DEBIT, REFUND) |
| `countries` | کشورها |
| `hosting_providers` | ارائه‌دهندگان میزبانی |
| `servers` | سرورها (स्थितی، ظرفیت، تخصیص، سلامت) |
| `server_groups` | گروه‌های سرور |
| `server_group_members` | عضویت سرورها در گروه‌ها |
| `plans` | پلن‌های اشتراک (حجم، مدت، قیمت پایه) |
| `plan_server_groups` | ارتباط پلن با گروه‌های مجاز |
| `reseller_plan_prices` | قیمت مخصوص نماینده برای هر پلن (unik reseller+plan) |
| `orders` | سفارشات خرید (قیمت ثبت شده، کلید یکتا idempotency) |
| `subscriptions` | اشتراک‌های فعال (ارتباط ۱:۱ با سفارش) |

## قیدها (Constraints)

- `users.email` یکتا و index شده است.
- `reseller_profiles.user_id` یکتا است.
- `wallets.reseller_id` یکتا است (یک کیف‌پول برای هر نماینده).
- `orders.idempotency_key` یکتا است (جلوگیری از سفارش تکراری).
- `subscriptions.order_id` یکتا است.
- `reseller_plan_prices.reseller_id + plan_id` یکتا است.

## kept notes

- `audit_logs` و `idempotency_records` در spec#15 ذکر شده‌اند، اما در فعلی نسخه backend جدولی릭س نشده‌اند؛ عملیات idempotency از طریق `orders.idempotency_key` انجام می‌شود. این جداول در نسخه بعدی اضافه می‌شوند.
