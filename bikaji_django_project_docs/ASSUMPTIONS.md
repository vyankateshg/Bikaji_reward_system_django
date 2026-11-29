# Assumptions — Bikaji Rewards Django Application

This document records the business and technical assumptions used to keep the first version focused and implementable. An assumption is not a confirmed fact about Bikaji's real operations.

## 1. Business assumptions

1. The initial product category in the prototype is **namkeen**.
2. Only products with an MRP **strictly greater than ₹150** are eligible. A product priced at exactly ₹150 is not eligible.
3. Each eligible physical packet receives a different QR code.
4. The QR code is placed inside the packet, rather than being a shared QR printed on the outside.
5. A QR code identifies one packet-level claim, not a reusable product link.
6. Each code can be redeemed once globally.
7. Points are configured by the administrator for the product or packet code; the customer cannot choose the number of points.
8. A customer must be logged in to claim points. A new customer must register first.
9. Public registration always creates a `CUSTOMER` account.
10. `ADMINISTRATOR` accounts are created only through a trusted administrative process.
11. `SYSTEM` is a reserved role and is not available in public registration.
12. The MVP treats a valid unused code as proof that the customer possesses the code. It does not independently verify a retail purchase.
13. Rewards are initially catalogue entries managed by an administrator. Real-world fulfilment, shipping and payment integrations are outside the first version unless later required.

## 2. Technical assumptions

1. The new implementation is a fresh Django project and a fresh PostgreSQL database.
2. Django Templates and Bootstrap 5 provide the user interface.
3. Django's built-in authentication system handles sessions, login and logout.
4. A custom user model and custom manager are required.
5. `AUTH_USER_MODEL` is configured before the first database migration.
6. Django ORM is used for database access.
7. QR generation will use a suitable Python QR-code package.
8. The server, not the browser, is responsible for code validation and points calculation.
9. The code redemption and points-credit operation will be atomic and protected against duplicate redemption.
10. Environment-specific secrets and credentials are stored outside committed source code.
11. The old DRF + React project and its database are kept separate as a backup/earlier experiment.

## 3. User and authentication assumptions

- The current design discussion has not yet finalized whether customers sign in using username, email or mobile number. This must be decided before finalizing the custom user model.
- The initial implementation will use Django password authentication; OTP verification is not part of the first authentication milestone unless explicitly added to the plan.
- Email and mobile number can be stored as customer contact details even if they are not selected as the login identifier.
- Passwords are stored only as Django password hashes.
- Role checks are performed on the server. Hiding a button in a template is not sufficient access control.

## 4. QR and redemption assumptions

- QR codes contain an unpredictable unique token or a URL containing such a token; they should not expose sequential database IDs as the only security mechanism.
- A code has a state such as generated/active/redeemed/disabled.
- The server checks code status before claiming.
- A database transaction and appropriate uniqueness/locking strategy prevent the same code from being claimed twice.
- The system creates the redemption record and points transaction as one consistent operation.
- Repeated scans of an already-redeemed code show a clear message and do not credit points again.

## 5. Scope exclusions for the first version

The following are not assumed to exist in the MVP:

- Integration with Bikaji's production systems.
- Verification against a retailer's point-of-sale transaction.
- Receipt upload or invoice verification.
- Automated packaging-line QR printing.
- SMS/WhatsApp OTP delivery.
- Cash payouts or payment gateway integration.
- Delivery, shipping or reward fulfilment integrations.
- Advanced fraud scoring, device fingerprinting or campaign analytics.
- Production-grade multi-region infrastructure.

## 6. Risks and limitations

### Code sharing or resale
A customer may share an unused code with someone else. The one-time rule prevents repeat redemption, but does not establish who purchased the packet.

### Code copying before packaging
If a code is exposed or copied before the packet reaches a customer, another person may claim it first. Concealed placement reduces casual exposure but is not a complete anti-fraud solution.

### Simultaneous requests
Two requests may arrive for the same code at nearly the same time. Application-level checks alone are insufficient; the database operation must enforce one-time redemption safely.

### Customer contact verification
Without OTP or another verification process, the application cannot claim that a supplied mobile number or email address has been verified.

## 7. Decisions that may need confirmation

- Login identifier: username, email or mobile number.
- Whether email and mobile number must be unique and mandatory.
- Whether the `SYSTEM` role is genuinely needed in the academic MVP.
- Exact points allocation for each eligible product.
- Reward redemption rules, including points cost and stock/availability.
- Whether OTP is required for the submitted assignment or can be deferred.
