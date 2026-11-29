# AI Log — Bikaji Rewards Django Application

This file records important AI-assisted decisions and debugging interactions. The examples below document the project decisions and corrections made during planning. Add exact dates, prompts and test evidence as development continues.

## Interaction 1 — Choosing the project implementation approach

**Prompt / request:** Help plan the Bikaji customer loyalty project and choose an implementation approach that can be completed within the available time.

**AI contribution:** Initially explored a Django REST Framework + React architecture.

**Outcome:** The project moved to a traditional Django application using Django Templates, Bootstrap 5, Django ORM and built-in session authentication.

**Reason:** The separate API and React frontend added implementation and integration work that was not necessary for the first working academic version.

## Interaction 2 — Authentication complexity

**Prompt / request:** Help implement authentication and JWT login/logout in the DRF project.

**AI contribution:** Suggested DRF and SimpleJWT-based authentication.

**Outcome:** That approach was later set aside for the new repository. The current version uses Django's built-in authentication and session handling.

**Learning:** A technically valid architecture is not automatically the best architecture for a time-constrained project. The implementation should match the actual deliverable and available time.

## Interaction 3 — Custom user model: first design was not sufficiently justified

**Prompt / request:** Create a custom user model and manager for customer, administrator and system roles.

**Where the AI was wrong / incomplete:** The earlier guidance continued with an `AbstractUser`-based model and a custom manager without first resolving the project's login identifier, required fields and the exact reason for replacing Django's standard user model. The earlier manager also had a role-assignment weakness: the user observed that a superuser created through the command had the `CUSTOMER` role instead of the intended administrator role.

**How the issue was noticed:** The created superuser's role was checked in the database/Django shell and did not match the intended role.

**Correction:** The manager and superuser creation rules were identified as something that must be designed and tested explicitly. The new design discussion then considered `AbstractBaseUser` + `PermissionsMixin` with a `CustomUserManager`, including explicit administrator role assignment and validation of `is_staff` and `is_superuser`.

**Current status:** The login identifier and final field requirements still need to be confirmed before writing the final model. Do not run the first migration until this is settled.

## Interaction 4 — Custom user model: architecture recommendation needed a clearer trade-off

**Prompt / request:** Recommend the custom user model foundation for the new Django project.

**Where the AI was incomplete:** It recommended `AbstractBaseUser` + `PermissionsMixin` as the next design without making the trade-off clear enough. This gives full control, but it also requires more fields, manager logic, forms and admin integration than extending `AbstractUser`.

**How the issue was noticed:** Comparing the amount of custom implementation required with the project's deadline showed that the simpler `AbstractUser` option may be sufficient if the project only needs additional role/contact fields.

**Correction / decision rule:** Before coding, compare both options against the actual requirements. Use `AbstractUser` if Django's username-based account structure is acceptable and only extra fields/roles are needed. Use `AbstractBaseUser` only if the project genuinely needs a different authentication identity or a more customized account structure. The final choice must be deliberate, not based on the assumption that a more customizable base class is always better.

## Interaction 5 — Choosing the new frontend and authentication approach

**Prompt / request:** Re-plan the project using traditional Django because DRF, JWT and React are taking too much time.

**AI contribution:** Proposed Django Templates, Bootstrap 5, Django forms, built-in authentication and PostgreSQL.

**Outcome:** Accepted as the implementation direction for the new repository.

## Interaction 6 — QR code business rules

**Prompt / request:** Clarify the flow for unique QR codes inside eligible product packets, including new and existing customers.

**AI contribution:** Helped structure the scan → login/register → validate → claim points workflow.

**Outcome:** Each eligible packet has a unique code and each code can be redeemed only once. Public users cannot set their own points or role.

## Interaction 7 — Important limitation in purchase verification

**Prompt / request:** Evaluate whether a unique code inside a packet is sufficient to verify a purchase.

**AI contribution:** Identified that a valid unused code proves possession of the code, not necessarily a verified retail purchase.

**Outcome:** The MVP accepts proof-of-possession as a stated limitation. POS or receipt verification is deferred as a future enhancement.

## Interaction 8 — Project structure and separation of responsibilities

**Prompt / request:** Plan the apps and explain what each app and its files will do.

**AI contribution:** Proposed separate areas for accounts, products, QR codes, wallet, rewards and dashboard, with models, forms, views, URLs, services and admin files as appropriate.

**Outcome:** Use this as a proposed structure and create apps progressively. Do not create unnecessary apps or files before they are needed.

## How to keep this log accurate

For each major AI-assisted task, record:

- The actual prompt or a faithful short summary.
- The suggestion provided by AI.
- Whether it worked when implemented.
- The error or incorrect assumption, if any.
- How the issue was detected (test, traceback, database inspection or documentation).
- The correction and what was learned.

Do not invent an AI mistake just to fill a quota. The custom-user/superuser role issue and the insufficiently explained user-model/architecture trade-off above are documented examples from this project's planning history. Add exact screenshots, tracebacks or commit references if available.
