# Development Understanding — Bikaji Rewards

This guide explains the purpose of the project, the role of each Django app, the common files inside an app, and the order in which the features should be implemented.

## 1. Understand the application first

Bikaji Rewards is a web application for a simple packet-based loyalty workflow:

- An administrator configures products and their points.
- The system generates a unique QR code for each eligible packet.
- A customer creates an account or logs in.
- The customer scans a code inside a packet.
- Django validates the code and checks whether it has already been claimed.
- If valid, the system records the claim and credits the points.
- The customer views points and can redeem an available reward.

The first version is a traditional Django website. Django renders the pages; Bootstrap styles them. There is no separate React frontend or DRF API in this repository.

## 2. Django project folder vs Django apps

A **Django project** is the complete website configuration. It contains settings, the root URL configuration and the ASGI/WSGI entry points.

A **Django app** is a module responsible for one area of functionality, such as accounts or products.

Example planned layout:

```text
bikaji_rewards/
│
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── managers.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── products/
├── qr_codes/
├── wallet/
├── rewards/
├── dashboard/
│
├── templates/
│   ├── base.html
│   ├── accounts/
│   ├── products/
│   ├── qr_codes/
│   ├── wallet/
│   └── rewards/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── ASSUMPTIONS.md
├── ARCHITECTURE.md
├── AI_LOG.md
└── DEVELOPMENT_GUIDE.md
```

This is a target structure. It is fine if some files or apps are added later when the feature is implemented.

## 3. What each app does

### `accounts` — users and authentication

Purpose: Know who is using the website and what they are allowed to do.

Responsibilities:
- Custom user model.
- Custom user manager.
- Customer registration.
- Login and logout.
- Customer profile.
- Role handling and access restrictions.

Important files:

| File | Purpose |
|---|---|
| `models.py` | Defines the custom User database model and role choices |
| `managers.py` | Contains `create_user()` and `create_superuser()` logic |
| `forms.py` | Validates registration and profile form input |
| `views.py` | Handles registration, login, logout and profile requests |
| `urls.py` | Maps account URLs to account views |
| `admin.py` | Makes the user model manageable in Django admin |
| `tests.py` | Tests user creation, roles, passwords and authentication |

**Important learning point:** The user model must be finalized before the first migration. `AUTH_USER_MODEL` must point to it in `settings.py`.

### `products` — product catalogue

Purpose: Store the products that can participate in the rewards programme.

Responsibilities:
- Product categories.
- Product name and description.
- MRP.
- Points assigned to the product.
- Active/inactive status.
- Eligibility rule: MRP must be greater than ₹150.

Possible model concepts:
- `ProductCategory`
- `Product`

### `qr_codes` — unique packet codes

Purpose: Represent the unique code inside each eligible packet.

Responsibilities:
- Create QR-code batches.
- Generate an unpredictable unique token per packet.
- Store the product and points association.
- Generate QR image files for printing/testing.
- Validate scanned codes.
- Record one-time redemption.

Possible model concepts:
- `QRCodeBatch`
- `QRCode`
- `QRRedemption`

Possible supporting file:
- `services.py` for code generation and the redemption operation. A service file is useful when business logic should be reused by multiple views.

### `wallet` — points and history

Purpose: Show customers how many points they have earned and spent.

Responsibilities:
- Record points earned from successful code claims.
- Record points spent on rewards.
- Show transaction history.
- Calculate or display the current balance.

Possible model concept:
- `PointsTransaction`

Do not simply increase a number in a user record without recording why the points changed. A transaction history makes the balance explainable and testable.

### `rewards` — rewards catalogue

Purpose: Let customers exchange points for available rewards.

Responsibilities:
- Store reward names and descriptions.
- Store points required.
- Track availability/active status.
- Validate that the customer has enough points.
- Record reward redemption.

Possible model concepts:
- `Reward`
- `RewardRedemption`

### `dashboard` — role-based pages

Purpose: Show the right starting page and useful summaries to each role.

Responsibilities:
- Customer dashboard with points and recent activity.
- Administrator dashboard with basic product/code/reward summaries.
- Route users to the correct dashboard after login.

Avoid putting all product, QR and wallet business logic inside the dashboard app.

## 4. What common Django files mean

| File | Simple explanation |
|---|---|
| `models.py` | Defines database tables and relationships |
| `managers.py` | Defines reusable ways to create/query model objects; commonly used for custom user creation |
| `forms.py` | Defines and validates HTML form data |
| `views.py` | Receives a request, performs work and returns a response |
| `urls.py` | Connects a URL path to a view |
| `admin.py` | Configures how models appear in Django admin |
| `tests.py` | Contains automated tests |
| `services.py` | Optional place for reusable business operations |
| `templates/*.html` | HTML pages rendered by Django |
| `static/` | CSS, JavaScript and image files |
| `migrations/` | Versioned database schema changes generated by Django |

## 5. How a browser request works

Example: a customer opens the QR claim page.

1. The browser sends an HTTP request.
2. Django checks the root `config/urls.py`.
3. The root URL configuration includes the `qr_codes` app's URLs.
4. The app URL pattern selects the correct view.
5. The view checks authentication and validates the code.
6. The view uses a model or service to read/update database records.
7. Django renders a template with the result.
8. The browser receives HTML.

In short:

```text
Browser → URL → View → Form/Service/Model → Database
        ← HTML Template / Response ←
```

## 6. Recommended implementation sequence

### Milestone 1 — project foundation
- Create a new Git repository.
- Create the Django project and virtual environment.
- Configure PostgreSQL using a new database.
- Add the `accounts` app.
- Finalize the user model, manager and login identifier.
- Set `AUTH_USER_MODEL` before the first migration.
- Run migrations and test customer/superuser creation.

### Milestone 2 — authentication
- Build customer registration form.
- Build login and logout.
- Build profile page.
- Add role checks to administrator-only pages.
- Test password hashing and access restrictions.

### Milestone 3 — products
- Build category and product models.
- Add product create/update/list pages for administrators.
- Enforce the MRP eligibility rule.
- Configure points per product.

### Milestone 4 — QR codes
- Create a batch for a selected product.
- Generate unique tokens.
- Save code records.
- Generate QR images.
- Test invalid, valid and previously redeemed codes.

### Milestone 5 — points wallet
- Implement a safe redemption service.
- Create a points transaction when a code is claimed.
- Display balance and transaction history.
- Test that repeated claims never add points twice.

### Milestone 6 — rewards
- Create reward catalogue pages.
- Validate points balance before redemption.
- Record reward redemption.
- Ensure points are deducted only once.

### Milestone 7 — dashboard, testing and polish
- Build customer and administrator dashboards.
- Improve Bootstrap layout and navigation.
- Test the full customer journey.
- Prepare deployment configuration and documentation.

## 7. Important coding rules

- Keep views understandable; move repeated or multi-step business logic into services when appropriate.
- Validate input on the server even if the HTML form has validation.
- Never allow public registration to choose an administrator/system role.
- Never trust points submitted by the browser.
- Use Django's password APIs; do not save raw passwords.
- Use transactions and database constraints for one-time code redemption.
- Give each model one clear responsibility.
- Write a test for each important rule, especially eligibility and one-time redemption.

## 8. How to test the main workflow

At minimum, test these cases:

| Test | Expected result |
|---|---|
| Register a new customer | Account is created with CUSTOMER role |
| Register with an existing unique identifier | Form shows a validation error |
| Login with correct credentials | Customer session starts |
| Login with incorrect password | Login is rejected |
| Customer opens admin-only page | Access is denied or redirected |
| Product MRP is ₹150 | Product is not eligible |
| Product MRP is ₹150.01 | Product meets the price threshold |
| Generate a batch | Every packet code is unique |
| Claim an invalid code | No points are credited |
| Claim a valid code | Redemption and points transaction are created |
| Claim the same code again | No additional points are credited |
| Two requests claim the same code | Only one claim succeeds |
| Redeem a reward with insufficient points | Redemption is rejected |

## 9. Future DRF + React version

Do not try to build both interfaces at the same time. Finish and test this Django-template version first.

Afterward, the separate DRF + React repository can use the verified data model and business rules. The backend may expose API endpoints through DRF, while React handles the user interface. That future work will need its own implementation and tests; the existing Django template pages will not automatically convert into React components.
