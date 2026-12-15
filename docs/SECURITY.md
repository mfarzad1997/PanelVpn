# محدودیت‌ها و Notes امنیتی (Security)

این مقاله جزئیات امنیتی MVP را specify می‌کند.

## Authentication

- رمزهای عبور با **Argon2** (low-level API) هش شده‌اند.
- توکن دسترسی از نوع JWT است و العمر المفید کوتاه است.
- هر درخواست محافظت شده سمت-backend controll دسترسی (role-based) انجام می‌گیرد.
- پنهان کردن مسیرها در frontend اعتبار امنیتی نیست؛ هر endpoint backend اجازه دسترسی را بررسی می‌کند.

## Wallet (مالی)

- تمام عملیات مالی وارد **ثبتنام ثابت (immutable ledger)** در جدول `wallet_transactions` می‌شود.
- تاریخچه تراکنش‌ها هرگز حذف یا overwrite نمی‌شود.
- تصحیح عملیات نادرست از طریق **تراکنش جبران (compensating transaction)** است.
- مبالغ به صورت عدد صحیح minor units (تومان) ذخیره می‌شوند؛ از floating-point استفاده نمی‌شود.
- کسرWallet اتمیک است و در برابر درخواست‌های همزمان (concurrent) محافظت شده است.
- نماینده نمی‌تواند موجودی خود را مستقیم ویرایش کند.

## Network

- Backend و frontend به `0.0.0.0` bind می‌شوند (داخل کانتینر).
- PostgreSQL و Redis **به کل LAN Publish نمی‌شوند** (فقط داکر شبکه داخلی).
- CORS فقط برای آدرس‌های مجاز در `FRONTEND_ORIGINS` مجاز است.
- این برنامه به اینترنت عامه Dedisplay نمی‌شود.

## Secrets

- هیچ رمز عبور، کلید خصوصی یا رمز產 production در کد منبع Re되지ラスト.
- `SECRET_KEY` و `ADMIN_SEED_PASSWORD` از طریق `.env` باید تنظیم شوند.
- `.env` در `.gitignore` است و کامیت نمی‌شود.

## FakeProvider

- تمام داده‌های ارائه‌دهنده شبیه‌سازی شده است.
- در UI به صورت صریح labeled شده است که داده‌ها **تستی** هستند.
- نه یک اتصال VPN واقعی است و نه باید به عنوان اینگونه advertised شود.

## توصیه‌ها برای producción

- `SECRET_KEY` را به یک رشته بلند و تصادفی تغییر دهید.
- رمز عبور ادمین اولیه (`ADMIN_SEED_PASSWORD`) را بعد از اولین اجرا تغییر دهید.
- برای محیط Production، کانتینرها را با reverse proxy و HTTPS محافظت کنید.
- این MVP فقط برای محیط lokal/trusted LAN است.
