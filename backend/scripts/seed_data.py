"""Development seed data for PanelVpn MVP.

Seeds (from environment variables where possible):
- One Super Admin account (ADMIN_SEED_EMAIL / ADMIN_SEED_PASSWORD)
- Three sample resellers with different wallet balances
- Several countries
- Several hosting providers (mock records)
- At least five servers across different countries
- Several server groups
- At least four sample plans
- Different reseller-specific prices for the same plan
- Sample customers

Run:  DATABASE_URL=... python -m scripts.seed_data
Never hardcode production passwords; admin credentials come from .env.
"""

from app.core.config import settings
from app.db.session import SessionLocal
from app.services.admin_service import ensure_admin
from app.services.audit_service import log_action
from app.services.country_service import create_country
from app.services.customer_service import create_customer
from app.services.hosting_provider_service import create_provider
from app.services.order_service import create_reseller_order
from app.services.plan_service import create_plan
from app.services.pricing_service import set_reseller_plan_price
from app.services.reseller_service import create_reseller
from app.services.server_service import create_server
from app.services.wallet_service import credit_wallet
from uuid import uuid4


def main() -> None:
    session = SessionLocal()
    try:
        # 1. Super admin
        admin = ensure_admin(email=settings.ADMIN_SEED_EMAIL, password=settings.ADMIN_SEED_PASSWORD)
        print(f"Super admin ensured: {admin.email}")

        # 2. Countries
        countries = [
            create_country(session, "آلمان", "DE"),
            create_country(session, "فنلاند", "FI"),
            create_country(session, "هلند", "NL"),
            create_country(session, "ترکی", "TR"),
            create_country(session, "آمریکا", "US"),
        ]
        print(f"{len(countries)} countries seeded")

        # 3. Hosting providers
        providers = [
            create_provider(session, "Hetzner", "Mock hosting provider"),
            create_provider(session, "DigitalOcean", "Mock hosting provider"),
            create_provider(session, "Linode", "Mock hosting provider"),
        ]
        print(f"{len(providers)} providers seeded")

        # 4. Server groups
        from app.models.server import ServerGroup
        groups = []
        for name, country in [("Germany", "DE"), ("Finland", "FI"), ("Netherlands", "NL"), ("Turkey", "TR")]:
            g = ServerGroup(name=name, country=country)
            session.add(g)
            groups.append(g)
        session.flush()
        print(f"{len(groups)} server groups seeded")

        # 5. Servers (>= 5 across different countries)
        servers = []
        server_specs = [
            ("de-fra-01", countries[0].id, providers[0].id, "de-fra-01.panelvpn.local", "1.2.3.4", "ACTIVE", 10, 2, "HEALTHY", False),
            ("de-fra-02", countries[0].id, providers[0].id, "de-fra-02.panelvpn.local", "1.2.3.5", "ACTIVE", 10, 1, "HEALTHY", False),
            ("fi-hel-01", countries[1].id, providers[1].id, "fi-hel-01.panelvpn.local", "2.3.4.5", "ACTIVE", 8, 0, "HEALTHY", False),
            ("nl-ams-01", countries[2].id, providers[1].id, "nl-ams-01.panelvpn.local", "3.4.5.6", "MAINTENANCE", 5, 0, "HEALTHY", True),
            ("tr-ist-01", countries[3].id, providers[2].id, "tr-ist-01.panelvpn.local", "4.5.6.7", "ACTIVE", 12, 3, "HEALTHY", False),
            ("us-ny-01", countries[4].id, providers[2].id, "us-ny-01.panelvpn.local", "5.6.7.8", "FULL", 6, 6, "HEALTHY", False),
        ]
        for name, cid, pid, hostname, ip, status, cap, alloc, health, maint in server_specs:
            s = create_server(
                session=session,
                name=name,
                country_id=cid,
                hosting_provider_id=pid,
                hostname=hostname,
                public_ip=ip,
                status=status,
                capacity=cap,
                current_allocation=alloc,
                health_status=health,
                maintenance=maint,
            )
            servers.append(s)
            # assign server to matching group by name prefix
            for g in groups:
                if name.split("-")[0].upper() == g.country.upper() or name.split("-")[0] in g.name:
                    from app.models.server import server_group_members
                    session.execute(server_group_members.insert().values(server_group_id=g.id, server_id=s.id))
        session.flush()
        print(f"{len(servers)} servers seeded")

        # 6. Plans (>= 4)
        plans = [
            create_plan(session, "Starter", "30 GB / 30 روز", 30, 30, 60000, True, True),
            create_plan(session, "Standard", "60 GB / 30 روز", 60, 30, 100000, True, True),
            create_plan(session, "Professional", "100 GB / 60 روز", 100, 60, 180000, True, True),
            create_plan(session, "Premium", "200 GB / 90 روز", 200, 90, 300000, True, True),
        ]
        print(f"{len(plans)} plans seeded")

        # 7. Resellers (3) with different wallet balances
        resellers = []
        reseller_specs = [
            ("reseller-a@example.com", "Pass1234!", "شرکت آ", 500000),
            ("reseller-b@example.com", "Pass1234!", "شرکت ب", 200000),
            ("reseller-c@example.com", "Pass1234!", "شرکت ج", 50000),
        ]
        for email, pw, company, balance in reseller_specs:
            profile = create_reseller(session=session, email=email, password=pw, company_name=company)
            wallet = session.query(__import__("app.models.wallet", fromlist=["Wallet"]).Wallet).filter_by(reseller_id=profile.id).one()
            credit_wallet(session=session, wallet=wallet, amount=balance, actor_id=admin.id, reference=f"seed-credit-{profile.id}", description="Seed initial balance")
            resellers.append((profile, wallet))
        print(f"{len(resellers)} resellers seeded with wallets")

        # 8. Reseller-specific prices for the same plan (different per reseller)
        plan = plans[1]  # Standard
        prices = [
            (resellers[0][0].id, plan.id, 90000, True),   # Reseller A: 90,000
            (resellers[1][0].id, plan.id, 110000, True),  # Reseller B: 110,000
            (resellers[2][0].id, plan.id, 95000, True),   # Reseller C: 95,000
        ]
        for reseller_id, plan_id, price, active in prices:
            set_reseller_plan_price(session=session, reseller_id=reseller_id, plan_id=plan_id, price=price, is_active=active)
        print(f"{len(prices)} reseller-plan prices seeded")

        # 9. Sample customers (per reseller)
        customers = []
        for i, (profile, _) in enumerate(resellers):
            c = create_customer(session=session, reseller_id=profile.id, name=f"مشتری{i+1}-sample", phone="09120000000", email=f"cust{i+1}@example.com", notes="Seed customer")
            customers.append(c)
        print(f"{len(customers)} customers seeded")

        log_action(session, action="SEED_DATA", target_entity="system", actor_id=admin.id, metadata="Initial development seed data")
        session.commit()
        print("Seed data complete.")
    finally:
        session.close()


if __name__ == "__main__":
    main()
