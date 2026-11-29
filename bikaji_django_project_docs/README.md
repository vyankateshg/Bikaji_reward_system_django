# Bikaji Rewards — Django Web Application

> **Project status:** Development / academic prototype  
> **Current implementation:** Traditional Django application with Django Templates and Bootstrap 5  
> **Planned future version:** Django REST Framework (DRF) API + React frontend

Bikaji Rewards is an academic project that demonstrates a packet-based customer loyalty and rewards platform for a namkeen product range. Customers create an account, sign in, scan a unique QR code placed inside an eligible product packet, and claim the points associated with that code.

**This is an independent academic prototype and is not an official Bikaji product or service.**

## 1. Project objective

Build a working end-to-end loyalty workflow that can:

- Register and authenticate customers.
- Manage users and their roles.
- Manage eligible products and their reward points.
- Generate unique QR codes for individual product packets.
- Validate and redeem each QR code only once.
- Add earned points to a customer's wallet and maintain a points history.
- Allow customers to browse and redeem available rewards.
- Give administrators basic management and monitoring screens.

## 2. Confirmed business rules

| Rule | Decision |
|---|---|
| Initial product category | Namkeen |
| Eligible product price | MRP strictly greater than ₹150 |
| Code placement | Unique QR code inside each eligible packet |
| Code uniqueness | Every packet has its own unique code |
| Redemption | A code can be successfully claimed only once |
| Customer flow | Login or register, scan QR, validate, claim points |
| Public registration role | Customer only |
| Admin role | Created through trusted admin/superuser processes |
| Initial interface | Django Templates + Bootstrap 5 |

The project currently treats possession of a valid, unused packet code as sufficient for the MVP claim flow. This is not the same as independently proving that a packet was purchased.

## 3. Technology stack

- Python
- Django
- PostgreSQL
- Django ORM
- Django built-in authentication framework
- Django Templates
- HTML, CSS and Bootstrap 5
- QR-code generation library (to be selected/added during implementation)

**Not used in this implementation:** Django REST Framework, JWT authentication, React or a separate frontend server.

## 4. Main application areas

The exact Django app structure can be adjusted as implementation progresses. The planned separation is:

| App | Responsibility |
|---|---|
| `accounts` | Custom user model, user manager, registration, login, logout, profile and role handling |
| `products` | Product categories, products, MRP and points configuration |
| `qr_codes` | Code generation, packet-code records, validation and one-time redemption |
| `wallet` | Customer points balance, points transactions and history |
| `rewards` | Reward catalogue and customer reward redemption |
| `dashboard` | Role-based dashboard pages and summary information |

A separate app should be created only when it provides a clear responsibility. Avoid splitting the project into too many tiny apps.

## 5. User roles

- **CUSTOMER:** Uses the website, claims packet codes, views points and redeems rewards.
- **ADMINISTRATOR:** Manages products, QR-code batches, rewards and basic project operations.
- **SYSTEM:** Reserved for trusted internal/system operations if a genuine use case is required. It must not be assignable through public registration.

## 6. Customer journey

1. Customer opens the website.
2. New customer registers; an existing customer logs in.
3. Customer scans the QR code inside an eligible packet.
4. The QR code opens the project's claim page with its unique code.
5. The server checks that the code exists, is valid and has not already been redeemed.
6. The customer confirms the claim.
7. The server records the redemption and credits the configured points.
8. The customer can view the updated balance and transaction history.

The validation and points-crediting operation must be implemented safely so that two requests cannot redeem the same code or credit points twice.

## 7. Local setup (development)

These steps are a starting point; update names and commands to match the actual repository configuration.

1. Install Python and PostgreSQL.
2. Create and activate a virtual environment.
3. Install the dependencies listed in `requirements.txt`.
4. Create a new PostgreSQL database for this Django project (for example, `bikaji_rewards_db`).
5. Configure database credentials and Django secret settings in environment variables or a local `.env` file.
6. Add the custom user model setting before the first migration:
   `AUTH_USER_MODEL = "accounts.User"`
7. Run migrations, create an administrator and start the development server.

Typical commands:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Do not commit secrets, database passwords, production credentials, or a populated local `.env` file.

## 8. Important implementation notes

- Finalize the custom user model and manager before running the first migration.
- Keep public registration restricted to the `CUSTOMER` role.
- Use Django's password hashing methods; never store plain-text passwords.
- Use database constraints and transactions for one-time QR redemption and points crediting.
- Do not trust a customer-supplied points amount or role.
- Keep an immutable transaction record for points earned and spent.
- Test duplicate scans, invalid codes, already-redeemed codes and simultaneous claim attempts.
- Keep the old DRF + React experiment separate from this new repository.

## 9. Repository and future DRF + React version

This repository is the new, simpler Django web application. The earlier DRF + React project should remain separate and should not be modified while this version is being completed.

After this Django application works end to end, the DRF + React project can be revisited as a separate version. The existing Django business logic and database design can guide the API version, but templates, forms and page views will not automatically become React screens or REST endpoints. The API and React frontend will need to be implemented and tested deliberately.

## 10. Scope boundaries

The first goal is a reliable academic MVP, not a production-scale enterprise platform. POS/receipt verification, packaging-line integration, advanced fraud analytics, device fingerprinting, campaign automation and large-scale operational integrations are future enhancements.

## 11. Academic integrity and AI use

AI assistance may be used for planning, explanations, debugging and code review. Verify generated code by reading it, running it and testing the relevant workflow. Record important prompts, incorrect suggestions, how errors were detected and how they were corrected in `AI_LOG.md`.
