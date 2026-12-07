# PanelVpn — Local MVP Build Specification
## Complete Development Instructions for AI Coding Agent

**Project Name:** PanelVpn  
**Project Type:** Multi-Server VPN Subscription and Reseller Management Platform  
**Development Stage:** Local MVP / Proof of Concept  
**Target OS:** Ubuntu Linux  
**Project Directory:** `~/MyData/Projects/Web/PanelVpn`  
**Initial Language:** Persian (FA)  
**Interface Direction:** RTL  
**Deployment:** Local Docker Compose, accessible through the host machine's LAN IP

---

# 1. YOUR ROLE

Act as a senior full-stack software architect, backend engineer, frontend engineer, database designer, security engineer, and QA engineer.

Build a professional, maintainable, secure, modular VPN subscription management platform named PanelVpn.

Do not merely generate a prototype UI. Implement a working application with a real database, authentication, role-based access control, wallet accounting, reseller pricing, server management, subscription ordering, audit logs, and automated tests.

The first version must run entirely on the user's own Ubuntu computer.

Do not require a cloud server, public domain, or real payment gateway for the MVP.

Do not integrate real VPN infrastructure or real customer traffic routing in this initial version. Use a clearly isolated FakeProvider implementation to simulate subscription provisioning.

The architecture must allow legitimate future integration with authorized hosting providers and VPN infrastructure through provider adapters.

# 2. CORE BUSINESS MODEL

The platform has three main user roles:

1. Super Admin
2. Reseller
3. Customer (optional in MVP; customer records can initially be created by resellers)

Business hierarchy:

Super Admin
  └── Resellers
        └── Customers
              └── Subscriptions

There is no multi-level reseller hierarchy in the first version.

## 2.1 Super Admin responsibilities

The Super Admin can:

- Create, edit, suspend, and activate resellers.
- Add credit to reseller wallets.
- Deduct credit from reseller wallets through audited administrative operations.
- View every wallet transaction.
- Create and manage countries and regions.
- Create and manage hosting providers.
- Add multiple servers.
- Organize servers into server groups.
- Define subscription products and plans.
- Define a default/base purchase price for each plan.
- Set a different purchase price for each reseller and each plan.
- Enable or disable a plan for an individual reseller.
- View all orders and subscriptions.
- View server health and capacity information.
- View audit logs.
- Suspend resellers, plans, servers, or subscriptions where permitted.

## 2.2 Reseller responsibilities

A reseller can:

- Sign in to their own dashboard.
- View their own wallet balance.
- View their own transaction history.
- Browse available countries and servers.
- Browse plans available to their account.
- See their own assigned purchase price for each plan.
- Create subscriptions using their wallet credit.
- Create and manage their own customer records.
- View their own orders and subscriptions.
- View subscription details and simulated connection information.
- Never access another reseller's private information.
- Never modify their assigned purchase prices.
- Never modify the platform's servers or provider settings.

Resellers are independent sellers.

They are free to decide how much to charge their own customers.

The platform must not calculate, control, or restrict the reseller's final retail selling price.

The platform only deducts the reseller's assigned wholesale purchase price.

# 3. RESELLER WALLET AND ACCOUNTING

This is one of the most important parts of the application.

Implement a reliable wallet ledger, not a simple editable balance field.

Each reseller must have an independent wallet.

## 3.1 Wallet operations

Supported operations:

- Admin credit
- Admin debit
- Subscription purchase
- Purchase refund
- Manual adjustment
- Reversal of an incorrect transaction

Every financial operation must create an immutable ledger entry.

Never silently overwrite wallet transaction history.

Never allow a reseller to directly edit their balance.

## 3.2 Wallet rules

1. A reseller cannot create a subscription if their available balance is lower than the assigned purchase price.
2. If the balance equals the purchase price, the purchase is allowed.
3. If the balance is insufficient, reject the order before provisioning.
4. Do not permit negative balances.
5. Wallet deduction must be atomic and protected against concurrent requests.
6. Every transaction must include its actor, amount, type, reference, timestamp, and description.
7. Incorrect financial operations must be corrected through compensating transactions, not by deleting ledger history.

Use database transactions and row-level locking or an equivalent safe concurrency mechanism.

Use idempotency keys for subscription purchase requests.

## 3.3 Wallet example

Reseller balance: 500,000 Toman

Plan purchase price: 120,000 Toman

After successful purchase:

New balance: 380,000 Toman

If the balance is 100,000 Toman:

Subscription creation must be rejected.

The API must return a clear error such as:

INSUFFICIENT_WALLET_BALANCE

The frontend must show a Persian message explaining that the reseller needs more credit.

## 3.4 Wallet reservation and provisioning

Subscription provisioning may fail after a purchase request.

Implement a safe purchase workflow:

- Validate reseller status.
- Validate plan availability.
- Validate assigned price.
- Validate server availability and capacity.
- Reserve or deduct the required wallet amount atomically.
- Create a pending order.
- Call the provider adapter.
- On success, mark the order as completed and create the subscription.
- On failure, release the reservation or create an auditable refund.
- Prevent duplicate provisioning on retries.

For the MVP, FakeProvider must simulate both success and failure scenarios.

# 4. RESELLER-SPECIFIC PRICING

The Super Admin must be able to set a unique purchase price for every reseller and every plan.

A single global price is not sufficient.

Example:

Plan: Germany / 60 GB / 30 Days

Reseller A: 100,000 Toman
Reseller B: 90,000 Toman
Reseller C: 110,000 Toman
Reseller D: 85,000 Toman

The reseller must see only their own purchase price.

They must never see another reseller's price.

## 4.1 Pricing rules

- Each plan has a default/base price.
- Each reseller may have an optional individual price override.
- If an active individual override exists, use it.
- Otherwise, use the default price only when the admin has explicitly enabled fallback pricing.
- The admin can enable or disable a plan for each reseller.
- Price changes must not alter previous orders.
- The order must preserve the exact purchase price applied at checkout.
- Store currency and amount consistently.
- Never use floating-point values for financial calculations.
- Use integer minor units or an appropriate fixed-precision decimal representation.

## 4.2 Pricing management UI

Admin must be able to:

- Select a reseller.
- View all plans.
- Set a price for each plan.
- Enable or disable individual plans.
- Set effective dates if needed.
- Review pricing change history.

The reseller dashboard must display the final assigned purchase price only.

# 5. MULTI-COUNTRY AND MULTI-SERVER MANAGEMENT

The platform must support multiple countries, hosting providers, and servers.

Do not hardcode a fixed number of servers.

The data model must support an expandable server inventory.

## 5.1 Server entities

Implement separate entities for:

- Countries
- Regions
- Hosting Providers
- Servers
- Server Groups
- Server Group Memberships
- Plan-to-Server-Group assignments
- Subscription-to-Server assignments

A server should contain fields such as:

- Name
- Country
- Region
- Hosting provider
- Hostname or private IP
- Public IP (optional)
- Port metadata where applicable
- Status
- Capacity
- Current allocation
- Health status
- Maintenance status
- Created and updated timestamps

Never expose server credentials, private keys, or internal secrets to reseller accounts.

## 5.2 Server status

Support these states:

- ACTIVE
- MAINTENANCE
- DISABLED
- FULL
- UNHEALTHY

Only eligible servers may receive new subscriptions.

## 5.3 Server groups

Admin can create groups such as:

- Germany
- Finland
- Netherlands
- Turkey

A group may contain multiple servers.

A plan may be associated with one or more permitted server groups.

For the MVP, server/group selection can be controlled by the admin and exposed to resellers as a list of available choices.

Prevent allocation beyond configured capacity.

Implement safe capacity reservation to prevent concurrent over-allocation.

Automatic intelligent placement can be a later feature.

# 6. PLANS AND PRODUCTS

The Super Admin can create plans with:

- Name
- Description
- Data quota
- Duration in days
- Allowed server groups
- Default purchase price
- Active status
- Optional limitations

Example seed plans:

1. Starter — 30 GB — 30 Days
2. Standard — 60 GB — 30 Days
3. Professional — 100 GB — 60 Days
4. Premium — 200 GB — 90 Days

Use configurable seed data, not hardcoded frontend values.

The reseller must only see plans that are active and assigned to their account or available through the explicitly enabled default pricing policy.

# 7. SUBSCRIPTION CREATION FLOW

The reseller workflow must be simple and clear.

1. Reseller opens the subscription creation page.
2. Selects a country.
3. Selects an available server or server group.
4. Selects a plan.
5. Enters or selects customer details.
6. Reviews quota, duration, server, and purchase price.
7. Confirms the order.
8. Backend validates all rules again.
9. Wallet funds are reserved or deducted atomically.
10. FakeProvider provisions the subscription.
11. On success, the subscription is displayed in the reseller dashboard.
12. The reseller can copy the simulated connection information.

Never trust prices sent by the frontend.

The backend must independently calculate the applicable reseller price.

The final order must store a snapshot of:

- Reseller ID
- Customer ID
- Plan ID
- Server ID
- Purchase price
- Currency
- Quota
- Duration
- Order status
- Provider reference
- Creation timestamp

# 8. CUSTOMER MANAGEMENT

In the MVP, customers belong to a reseller.

A reseller can:

- Create a customer.
- Edit their own customer's basic information.
- View that customer's subscriptions.
- Search their customers.

A reseller must not access customers belonging to another reseller.

Customer fields:

- Name
- Optional phone number
- Optional email
- Notes
- Created timestamp

Do not require unnecessary personal information.

# 9. AUTHENTICATION AND AUTHORIZATION

Implement secure authentication.

Requirements:

- Password hashing with Argon2 or another strong password hashing algorithm.
- Secure session or token handling.
- Role-based access control.
- Backend authorization on every protected endpoint.
- Account suspension support.
- Login rate limiting.
- Secure cookie configuration where cookie-based sessions are used.
- No passwords or secrets in logs.
- No hardcoded production credentials.

Roles:

SUPER_ADMIN
RESELLER

Customer accounts are optional for the MVP.

Do not rely on frontend route hiding as authorization.

Every backend resource query must enforce ownership and role restrictions.

# 10. AUDIT LOGGING

Record important operations:

- Login attempts
- Reseller creation and suspension
- Wallet credit/debit
- Pricing changes
- Plan creation and changes
- Server creation and status changes
- Subscription purchase
- Subscription provisioning failure
- Refund
- Administrative actions

Audit records should contain:

- Actor ID
- Action
- Target entity
- Target ID
- Timestamp
- Safe metadata
- Request correlation ID

Never store passwords, tokens, private keys, or other secrets in audit logs.

# 11. TECHNICAL STACK

Use the following architecture.

## Frontend

- Next.js
- TypeScript
- App Router
- Responsive design
- Persian RTL interface
- Professional dashboard UI
- Accessible components
- Form validation
- Server/client separation where appropriate

## Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.x
- Alembic
- REST API
- OpenAPI documentation

## Database

- PostgreSQL

## Background tasks

- Redis
- Celery where background processing is needed

Do not add unnecessary infrastructure if it does not provide value to the MVP.

## Development and deployment

- Docker
- Docker Compose
- Separate frontend and backend services
- Persistent PostgreSQL volume
- Redis service
- Health checks
- Environment-based configuration

Use supported and mutually compatible dependency versions. Do not blindly use unreleased or nonexistent package versions.

# 12. FRONTEND DESIGN

The interface must look like a professional SaaS administration platform.

Language: Persian

Direction: RTL

Use:

- Modern dashboard layout
- Responsive sidebar
- Clear navigation
- Professional data tables
- Search and filters
- Forms with clear validation
- Wallet balance cards
- Status badges
- Confirmation dialogs
- Loading and error states
- Empty states
- Toast notifications

Avoid:

- Excessive gradients
- Excessive animation
- Overcrowded dashboards
- Unnecessary decorative elements
- Fake data presented as real operational data

Suggested visual identity:

- Primary: Deep Navy #101D35
- Accent: Soft Gold #D9B66F
- Neutral backgrounds
- Clear typography
- Consistent spacing

The application must work on desktop and mobile browsers.

# 13. APPLICATION PAGES

## Admin panel

1. Login
2. Overview dashboard
3. Reseller management
4. Reseller details
5. Reseller wallet management
6. Wallet transaction history
7. Reseller-specific pricing management
8. Product and plan management
9. Country management
10. Hosting provider management
11. Server management
12. Server group management
13. Subscription management
14. Order management
15. Audit logs
16. System settings

## Reseller panel

1. Login
2. Overview dashboard
3. Wallet balance
4. Wallet transaction history
5. Available countries
6. Available servers
7. Available plans
8. Create subscription
9. Order history
10. Subscription list
11. Subscription details
12. Customer management
13. Profile and account settings

# 14. API STRUCTURE

Use a versioned API prefix:

`/api/v1`

Suggested endpoints:

Authentication:

- POST /auth/login
- POST /auth/logout
- GET /auth/me

Admin:

- GET /admin/dashboard
- GET /admin/resellers
- POST /admin/resellers
- GET /admin/resellers/{id}
- PATCH /admin/resellers/{id}
- POST /admin/resellers/{id}/wallet/credit
- POST /admin/resellers/{id}/wallet/debit
- GET /admin/resellers/{id}/wallet/transactions
- GET /admin/resellers/{id}/pricing
- PUT /admin/resellers/{id}/pricing/{plan_id}

Plans:

- GET /admin/plans
- POST /admin/plans
- PATCH /admin/plans/{id}
- GET /plans

Infrastructure:

- GET /admin/countries
- POST /admin/countries
- GET /admin/providers
- POST /admin/providers
- GET /admin/servers
- POST /admin/servers
- PATCH /admin/servers/{id}
- GET /admin/server-groups
- POST /admin/server-groups

Reseller:

- GET /reseller/dashboard
- GET /reseller/wallet
- GET /reseller/wallet/transactions
- GET /reseller/available-plans
- GET /reseller/available-servers
- POST /reseller/customers
- GET /reseller/customers
- POST /reseller/orders
- GET /reseller/orders
- GET /reseller/subscriptions
- GET /reseller/subscriptions/{id}

Audit:

- GET /admin/audit-logs

These endpoints are a starting contract. Refine them where needed, document every endpoint, and implement proper authorization.

# 15. DATABASE DESIGN

Use normalized relational tables.

At minimum, implement:

- users
- reseller_profiles
- customers
- wallets
- wallet_transactions
- countries
- regions
- hosting_providers
- servers
- server_groups
- server_group_members
- plans
- plan_server_groups
- reseller_plan_prices
- orders
- subscriptions
- subscription_assignments
- provider_operations
- audit_logs
- idempotency_records

Use:

- UUID primary keys
- Foreign keys
- Appropriate unique constraints
- Indexes for common lookups
- Created/updated timestamps
- Explicit enums or constrained status fields
- Database migrations through Alembic

Prevent duplicate reseller-plan pricing records.

Prevent invalid wallet operations.

Preserve historical purchase prices.

Do not use a single mutable balance field as the source of truth.

A cached wallet balance may be maintained only if it remains consistent with the immutable ledger.

# 16. FAKE PROVIDER

Implement a provider abstraction.

Create an interface or protocol for subscription provisioning.

Implement:

`FakeProvider`

It must support:

- Simulated successful provisioning
- Simulated provisioning failure
- Simulated connection information
- Simulated subscription expiration
- Simulated provider reference IDs

Use deterministic test behavior where possible.

The UI must clearly label simulated subscription data as test data.

Do not claim that a simulated subscription is a real VPN connection.

Keep future real-provider integrations isolated behind adapters.

Do not implement circumvention of sanctions, provider restrictions, or legal requirements.

# 17. LOCAL NETWORK ACCESS

The MVP must be accessible from the Ubuntu host and other devices on the same trusted local network.

Requirements:

- Frontend development/server binding must use `0.0.0.0`.
- Backend must bind to `0.0.0.0` inside its container.
- Configure CORS for the actual local frontend origin.
- Do not hardcode the host's IP address in application source code.
- Use environment variables for local host/origin configuration.
- Generate clear instructions for finding the host's LAN IPv4 address.
- Display the correct URL to open the frontend from another device on the same LAN.
- Configure Docker port publishing only for services that need host access.
- PostgreSQL and Redis must not be exposed to the entire LAN.
- Do not disable the system firewall.
- Do not automatically expose ports to the public internet.
- Do not configure router port forwarding.

The final instructions must distinguish:

1. Localhost access
2. LAN access through the computer's private IP
3. Public internet deployment

The MVP only requires the first two.

# 18. ENVIRONMENT CONFIGURATION

Create:

- `.env.example`
- `.gitignore`
- `docker-compose.yml`
- backend Dockerfile
- frontend Dockerfile

Use environment variables for:

- Database URL
- Redis URL
- Secret key
- Allowed frontend origins
- Admin seed account
- Application environment
- Provider mode

Never commit `.env` or actual credentials.

Use safe local development defaults, but require unique secrets outside development.

# 19. SEED DATA

Provide a safe development seed process.

Create:

- One initial Super Admin account using credentials supplied through environment variables.
- Three sample resellers.
- Different wallet balances for each reseller.
- Several countries.
- Several hosting providers (mock records only).
- At least five simulated servers across different countries.
- Several server groups.
- At least four sample plans.
- Different reseller-specific prices for the same plan.
- Sample customers.
- A small number of sample orders and subscriptions if useful.

Never hardcode a production password.

Document how the initial admin password is set and how to reset it locally.

# 20. TESTING REQUIREMENTS

Write automated tests for critical business rules.

At minimum:

Wallet tests:

- Successful wallet credit.
- Successful wallet debit.
- Reject debit when balance is insufficient.
- Reject negative amounts.
- Preserve ledger history.
- Prevent duplicate financial requests.

Pricing tests:

- Reseller-specific price takes precedence.
- Base price fallback works only when enabled.
- Disabled plan cannot be purchased.
- One reseller cannot read another reseller's prices.
- Previous order prices remain unchanged after price updates.

Subscription tests:

- Successful purchase with sufficient balance.
- Reject purchase with insufficient balance.
- Exact-balance purchase succeeds.
- Failed FakeProvider provisioning refunds or releases the reservation correctly.
- Duplicate idempotency key does not create duplicate subscriptions.
- Concurrent purchases cannot overspend wallet balance.
- Full or disabled server cannot receive new assignments.

Authorization tests:

- Reseller cannot access admin endpoints.
- Reseller cannot read another reseller's customers.
- Reseller cannot read another reseller's orders.
- Reseller cannot edit their own assigned purchase price.
- Suspended reseller cannot create subscriptions.

Run all tests and fix failures before marking a phase complete.

# 21. SECURITY REQUIREMENTS

- Validate all backend inputs.
- Enforce authorization server-side.
- Use secure password hashing.
- Protect against SQL injection through ORM and parameterized queries.
- Protect against CSRF where relevant.
- Apply login and sensitive endpoint rate limits.
- Prevent mass assignment vulnerabilities.
- Never trust frontend-calculated prices.
- Never expose credentials or private keys.
- Keep secrets out of Git.
- Restrict database and Redis network exposure.
- Use transaction-safe wallet operations.
- Record sensitive administrative actions.
- Do not create a default publicly accessible admin account.
- Do not claim production security based only on local MVP testing.

# 22. PROJECT STRUCTURE

Use a maintainable modular monolith structure.

Suggested structure:

PanelVpn/
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── docker-compose.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── SECURITY.md
│   ├── LOCAL_SETUP.md
│   └── TESTING.md
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── app/
│       ├── components/
│       ├── features/
│       ├── lib/
│       └── styles/
└── backend/
    ├── Dockerfile
    ├── pyproject.toml
    ├── alembic.ini
    ├── alembic/
    ├── tests/
    └── app/
        ├── main.py
        ├── core/
        ├── api/
        ├── models/
        ├── schemas/
        ├── repositories/
        ├── services/
        ├── providers/
        └── modules/

You may refine this structure if there is a clear technical reason. Document the final structure.

# 23. DEVELOPMENT WORKFLOW

Do not attempt to generate the entire application in one uncontrolled operation.

Work in clearly defined phases.

## Phase 0 — Inspect and plan

- Inspect the existing project directory.
- Read existing AGENTS.md and all relevant project documentation.
- Preserve existing useful work.
- Identify missing requirements.
- Produce a concise implementation plan.
- Confirm the selected stack and dependency compatibility.
- Do not delete or overwrite existing project files without inspection.

## Phase 1 — Foundation

- Create project structure.
- Configure Docker Compose.
- Set up PostgreSQL and Redis.
- Set up FastAPI.
- Set up Next.js.
- Add health checks.
- Add environment configuration.
- Verify local host access and LAN access.

## Phase 2 — Authentication and roles

- Implement login.
- Implement password hashing.
- Implement role-based access control.
- Create initial Super Admin seed process.
- Test access restrictions.

## Phase 3 — Admin and reseller management

- Create reseller management.
- Create wallet management.
- Create immutable wallet ledger.
- Implement admin credit/debit.
- Add transaction history.

## Phase 4 — Plans and pricing

- Create plan management.
- Create reseller-specific pricing.
- Implement default pricing fallback rules.
- Test reseller price isolation.

## Phase 5 — Multi-country and servers

- Create country and provider management.
- Create server management.
- Create server groups.
- Add capacity management.
- Implement server eligibility checks.

## Phase 6 — Orders and subscriptions

- Implement customer management.
- Implement reseller order flow.
- Implement wallet reservation/deduction.
- Implement FakeProvider.
- Implement refund/release logic.
- Implement idempotency.

## Phase 7 — Dashboards and UX

- Complete Persian RTL admin panel.
- Complete Persian RTL reseller panel.
- Add responsive layouts.
- Add forms, tables, filters, dialogs, and notifications.

## Phase 8 — Quality and handoff

- Run database migrations.
- Run backend tests.
- Run frontend checks and builds.
- Run Docker Compose health checks.
- Verify wallet and pricing workflows end to end.
- Verify access from another device on the same LAN.
- Document setup, test credentials, and common troubleshooting.

At the end of each phase:

1. Summarize changed files.
2. Report commands actually executed.
3. Report test results.
4. List known issues.
5. Stop and request approval before proceeding to the next phase.

Do not claim a test or build passed unless it was actually executed.

# 24. ACCEPTANCE CRITERIA

The MVP is complete only when all of the following work:

1. The application starts locally through Docker Compose.
2. The host can access the frontend.
3. Another device on the same trusted LAN can access the frontend using the host's private IP.
4. Super Admin can log in.
5. Super Admin can create a reseller.
6. Super Admin can credit a reseller wallet.
7. Super Admin can define a reseller-specific plan price.
8. Different resellers can have different prices for the same plan.
9. Reseller can log in and see only their own information.
10. Reseller can select an available plan and server.
11. Reseller sees their own purchase price.
12. Reseller cannot purchase without sufficient wallet credit.
13. Reseller can successfully purchase with sufficient credit.
14. Wallet balance and ledger remain consistent.
15. Failed provisioning does not permanently charge the reseller.
16. Duplicate requests do not create duplicate purchases.
17. Multiple countries and servers can be managed.
18. Capacity restrictions work.
19. All critical tests pass.
20. Setup and usage documentation is complete.

# 25. FINAL INSTRUCTIONS

Build this as a real, modular, testable software product, not a static dashboard mockup.

Prioritize correctness of financial operations, authorization, data integrity, and maintainability over visual effects.

Keep the first release local and isolated.

Use FakeProvider until real provider integration is separately reviewed and authorized.

Do not expose the local application to the public internet.

Do not change the project's application architecture or replace the selected stack without explaining the reason and obtaining approval.

Do not silently change important business rules.

Start with Phase 0 only. Inspect the existing project, read its instructions and documentation, and provide the implementation plan. Wait for approval before modifying the project or starting Phase 1.