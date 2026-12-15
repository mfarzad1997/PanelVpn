# تست‌ها (Testing)

## تست‌های backend (FastAPI / pytest)

تمام تست‌های backend در دایرکتوری `backend/tests/` قرار دارند.

### اجرا

```bash
cd backend
python3 -m pytest -q
```

### نتیجه آخر اجرا (فاز ۸)

```
32 passed, 194 warnings in 10.78s
```

هشدارها فقط deprecation هستند و شکست Nutrition ندارند.

### گروه‌های تستی

| فایل | tém الرئيسي | تعداد تست |
|------|-------------|-----------|
| `test_security.py` | هش کردن رمز (Argon2)، تولید/تأیید JWT | 3 |
| `test_auth_flow.py` | ثبت‌نام، ورود، کنترل دسترسی نقش‌ها | 7 |
| `test_wallet.py` | شارژ، کسر، رد کسر عند ناکافی، تاریخچه immutable | 7 |
| `test_pricing.py` | قیمت مخصوص نماینده، fallback، نگهداری قیمت‌های قبلی | 4 |
| `test_server_eligibility.py` | شرایط سرور، ظرفیت | 6 |
| `test_orders.py` | teoriorder، انیکیمیت، بازپرداخت، ساخت اشتراک | 5 |

### نکات مهم

- پایگاه داده تست یک فایل sqlite است (`/tmp/opencode/panelvpn-test.db`) که در `conftest.py` تنظیم شده است.
- هر تست قبل از اجرا دیتابیس را reset می‌کند (drop_all / create_all).
- FakeProvider برای شبیه‌سازی ارائه‌دهنده استفاده می‌شود.

## تست frontend

```bash
cd frontend
npm run build
```

بیلد با موفقیت انجام می‌گیرد و ۱۷ مسیر (route) ایجاد می‌شود (داشبورد ادمین/نماینده، لاگین، مدیریت سفارشات، نمایندگان، پلن‌ها، سرورها، کیف‌پول، مشتریان، اشتراک‌ها، ایجاد سفارش).

## بررسی نهایی (승리의质量)

فاز ۸ شامل موارد زیر است:

1. اجرای migration دیتابیس (`alembic upgrade head`) — فایل migration در `backend/alembic/versions/` قرار دارد.
2. اجرای تست‌های backend — 32 تست موفق.
3. بیلد frontend — بدون خطا.
4. Health check‌های Docker Compose — در `docker-compose.yml` تنظیم شده‌اند.
5. تایید جریان کیف‌پول و قیمت‌گذاری end-to-end — از طریق API و تست‌ها.
6. دسترسی از دستگاه دیگر در همان LAN — finding IP با دستور `hostname -I`.
7. مستندات راه‌اندازی، اعتبارهای تست و رفع مشکل — در پوشه `docs/`.
