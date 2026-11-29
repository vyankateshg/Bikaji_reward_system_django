# Architecture — Bikaji Rewards Django Application

## 1. Architecture overview

The new application uses a traditional server-rendered Django architecture.

- The browser displays HTML pages rendered by Django Templates.
- Bootstrap 5 provides responsive styling and common UI components.
- Django views receive requests, validate input and coordinate application logic.
- Django forms validate user input.
- Django models and the Django ORM manage PostgreSQL records.
- Django's authentication framework manages password authentication and user sessions.

There is no separate React frontend, REST API layer or JWT-based authentication in this version.

## 2. High-level request flow

```text
Customer / Administrator Browser
              |
              | HTTP request
              v
       Django URL Router
              |
              v
         Django View
       /      |       \
      /       |        \
 Forms   Business Logic  Authentication
      \       |        /
              v
        Django ORM / Models
              |
              v
          PostgreSQL
              |
              v
       Django Template
              |
              v
        HTML response
```

## 3. Planned Django apps

| App | Main responsibility | Example files |
|---|---|---|
| `accounts` | Custom user, manager, registration, login, logout, profile and roles | `models.py`, `managers.py`, `forms.py`, `views.py`, `urls.py`, `admin.py` |
| `products` | Categories, products, MRP and points configuration | `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py` |
| `qr_codes` | Unique packet codes, batch generation, QR images, validation and redemption | `models.py`, `services.py`, `views.py`, `urls.py` |
| `wallet` | Points balance and points transaction history | `models.py`, `services.py`, `views.py`, `urls.py` |
| `rewards` | Reward catalogue and reward claims | `models.py`, `forms.py`, `views.py`, `urls.py` |
| `dashboard` | Role-based landing pages and administrative summaries | `views.py`, `urls.py`, `templates/` |

This is a proposed modular structure, not a requirement to create every app immediately. Build only the apps needed for the next milestone.

## 4. Important model relationships (conceptual)

```text
User
 | 1
 |--------------------< QRRedemption
 |                         >---- 1 QRCode
 |
 |--------------------< PointsTransaction
 |
 |--------------------< RewardRedemption

ProductCategory
       |
       | 1
       |----< Product
                  |
                  | 1
                  |----< QRCodeBatch
                  |          |
                  |          | 1
                  |          |----< QRCode
```

The final schema may differ after the models are designed. For example, a QR code may point directly to a product and optionally to a batch.

## 5. Authentication and authorization

- The custom user model extends Django's authentication base classes.
- A custom manager creates ordinary users and superusers correctly.
- The public registration form creates only `CUSTOMER` users.
- Administrator access is granted only through trusted administrative processes.
- Django sessions maintain the signed-in state.
- Login-required and role-checking logic protect restricted views.
- Templates may hide controls based on role, but views must independently enforce permissions.

**Important:** Decide the login identifier and finish the custom user model before running the first migration. Changing `AUTH_USER_MODEL` after other apps have migrated is difficult.

## 6. QR generation and redemption flow

```text
Administrator creates/chooses eligible product
                 |
                 v
       Generate a QR-code batch
                 |
                 v
  Create a unique random token for each packet
                 |
                 v
       Store code records in database
                 |
                 v
       Export/print QR code images
                 |
                 v
       QR placed inside each packet
                 |
                 v
       Customer scans QR code
                 |
                 v
       Login / register if necessary
                 |
                 v
       Server validates the token
                 |
        +--------+---------+
        |                  |
   Invalid / used       Valid / unused
        |                  |
        v                  v
  Show error         Confirm claim
                           |
                           v
                Atomic redemption operation
                           |
                 +---------+---------+
                 |                   |
                 v                   v
          Mark code redeemed   Create points entry
                 |                   |
                 +---------+---------+
                           |
                           v
                  Show updated wallet
```

The actual claim should be implemented as a service function or similarly centralized operation, rather than duplicating the business logic across multiple views.

## 7. One-time redemption and transaction safety

A safe redemption operation should:

1. Start a database transaction.
2. Retrieve and lock the relevant code record where supported.
3. Confirm the code is active and has not been redeemed.
4. Create the redemption record.
5. Mark the code as redeemed.
6. Create the points transaction.
7. Commit all changes together.

Add database-level uniqueness constraints where appropriate. If any step fails, the transaction should roll back so that the customer is not credited without a corresponding redemption or vice versa.

## 8. Points wallet design

The points transaction table should record events such as:

- Points earned from a valid QR claim.
- Points spent on a reward.
- Administrative correction, if the project supports it.

The transaction history is the source of traceability. A displayed balance may be stored for performance later, but it must remain consistent with the transaction records. For the MVP, a balance calculated from transactions may be simpler and safer.

## 9. Security basics

- Use Django's password hashing and session authentication.
- Keep CSRF protection enabled for form submissions.
- Validate all user input on the server.
- Never accept role, points value or redemption status directly from an untrusted form.
- Use unpredictable QR tokens; do not rely on sequential IDs.
- Protect administrator views with authentication and permission checks.
- Use atomic database transactions for redemption.
- Keep secrets out of Git.
- Use HTTPS in any deployed environment.

## 10. Future DRF + React architecture

After the server-rendered Django application is completed and tested, a separate DRF + React version can be developed.

```text
React Frontend
      |
      | HTTP / JSON
      v
Django REST Framework API
      |
      v
Shared Django Models / Business Services
      |
      v
PostgreSQL
```

The future version can reuse verified domain rules and model concepts. It will require API serializers, API views/viewsets, authentication decisions, permissions, React pages and frontend integration. It is a separate implementation milestone, not an automatic conversion of Django Templates into React.

## 11. Implementation order

1. Create the new repository and Django project.
2. Configure PostgreSQL and environment variables.
3. Finalize and implement the custom user model and manager.
4. Configure `AUTH_USER_MODEL` and run the initial migrations.
5. Implement registration, login, logout and profile.
6. Implement product categories and products.
7. Implement QR batch generation and unique packet codes.
8. Implement safe one-time redemption.
9. Implement wallet and points history.
10. Implement reward catalogue and redemption.
11. Add role-based dashboards, tests and deployment preparation.
