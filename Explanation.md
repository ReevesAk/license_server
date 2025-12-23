# License Service — Explanation

## 1. Problem Overview & Requirements

group.one operates multiple WordPress-focused products under different brands (e.g. WP Rocket, RankMath, Imagify). As these brands are brought into a unified ecosystem, the group needs a centralized **License Service** that acts as the **single source of truth** for license ownership, lifecycle, and entitlements.

Each brand remains responsible for:
- User management
- Billing and subscriptions
- Payments

The License Service is responsible for:
- Managing license keys and licenses
- Enforcing license lifecycle and entitlements
- Handling product activations and seat consumption
- Exposing clear APIs for both brand systems and end-user products

The system is API-only and must support multi-brand usage, scalability, and future extensibility.

---

## 2. Architecture & High-Level Design

### Service Structure

This solution is implemented as a **single Django service** composed of multiple **domain-oriented Django apps**:

- **brands**  
  Represents tenants (e.g. RankMath, WP Rocket). A brand owns products and provisions licenses.

- **products**  
  Represents licensable products or add-ons belonging to a brand.

- **licenses**  
  The **core domain** of the system. It owns:
  - License keys
  - Licenses (entitlements)
  - License lifecycle
  - Activations and seat usage

This design follows a **modular monolith** approach: one deployable service with clear internal boundaries.

---

### Why Activations Live Inside the `licenses` App

Licensing, entitlements, and activations are tightly coupled business concepts. An activation represents the **runtime usage of a license**, and seat enforcement is a license-level concern.

Keeping activations inside the `licenses` domain:
- Keeps business rules cohesive
- Avoids premature fragmentation into many small apps
- Makes lifecycle and seat enforcement easier to reason about

This structure still allows future extraction into separate services if needed.

---

## 3. Data Model Overview

### Core Entities

- **Brand**
  - Tenant boundary
  - Owns products
  - Provisions licenses

- **Product**
  - Belongs to exactly one brand
  - Can be a main product or an add-on

- **LicenseKey**
  - Customer-facing artifact
  - Belongs to one brand
  - Associated with a customer email
  - Unlocks one or more licenses

- **License**
  - Entitlement to use a single product
  - Has a lifecycle state (`valid`, `suspended`, `cancelled`)
  - Has an expiration date
  - May optionally enforce seat limits

- **Activation**
  - Represents usage on a specific instance (site URL, host, machine ID)
  - Consumes a seat if seat limits are defined
  - Supports soft deactivation

### Key Constraints

- A license key belongs to a single brand
- All licenses under a license key must belong to the same brand
- One license key can unlock multiple licenses
- A customer may have multiple license keys across brands

---

## 4. API Design & Integration Points

### Brand-Facing APIs
Used by internal brand systems via **Brand API keys**.

- **US1 — Provision license key and licenses**
- **US6 — List licenses by customer email (internal-only)**

### Product-Facing APIs
Used by plugins, apps, or CLIs via **Product API keys**.

- **US3 — Activate license**
- **US4 — Check license status and entitlements**

Authentication is intentionally simple (API keys) to keep the focus on licensing logic.

---

## 5. Implemented User Stories

### ✅ US1 — Brand can provision a license
**Implemented**

Brands can:
- Generate a license key
- Create one or more licenses
- Associate licenses with the same key
- Retrieve the key for customer delivery

Validation ensures that all products belong to the provisioning brand.

---

### ✅ US3 — End-user product can activate a license
**Implemented**

Products can:
- Activate a license for a specific instance
- Validate license status and expiration
- Enforce seat limits if defined
- Re-activate idempotently without consuming additional seats

Activation logic is transactional and concurrency-safe.

---

### ✅ US4 — User can check license status
**Implemented**

Given a license key, the service returns:
- Brand
- Customer email
- All unlocked products
- License status
- Expiration dates
- Seat usage (if applicable)

This endpoint is read-only and suitable for future caching.

---

### ✅ US6 — Brands can list licenses by customer email
**Implemented**

Brand systems can retrieve:
- All license keys for a given email
- Across all brands
- Including associated licenses and products

This endpoint is restricted to internal brand access only.

---

### 🚧 US2 — License lifecycle changes
**Designed, not implemented**

Lifecycle operations (renew, suspend, cancel) would:
- Update license status and expiration
- Emit domain events for downstream systems
- Be exposed as brand-authenticated endpoints

---

### 🚧 US5 — Seat deactivation
**Designed, not implemented**

Deactivation would:
- Soft-deactivate an activation
- Free a seat
- Be exposed to both products and customers

The data model fully supports this flow.

---

## 6. Observability, Operability & Error Handling

- Domain-level validation errors for invalid, expired, or inactive licenses
- Transactional operations for provisioning and activation
- Idempotent activation to prevent duplicate seat consumption
- Clear separation between query logic (selectors) and business logic (services)

In a production environment, this service would integrate:
- Structured logging
- Metrics (activation counts, seat usage)
- Distributed tracing
- Health check endpoints

---

## 7. Trade-offs & Design Decisions

### Monolith vs Microservices
A modular monolith was chosen to:
- Reduce operational complexity
- Keep domain logic easy to reason about
- Allow future service extraction if scaling demands it

### API Keys vs OAuth
API keys were chosen for:
- Simplicity
- Clear separation between brand and product access
- Keeping the focus on licensing concerns

### Optional Seat Enforcement
Seat limits are designed but optional:
- Supports products with different licensing models
- Avoids forcing unnecessary constraints

---

## 8. How to Run Locally

```bash```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
make migrate
make run
