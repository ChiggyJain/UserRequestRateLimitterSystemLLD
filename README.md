# User Request Rate Limiter Service System (LLD)

A Python Low-Level Design (LLD) implementation of a **User Request Rate Limiter Service** commonly discussed in interviews.

The project demonstrates:
- Tier-based rate limiting
- Strategy-based limiter selection
- Two popular algorithms: **Fixed Window** and **Token Bucket**
- A simple factory-driven, extensible object-oriented design

## Problem Statement
Design a service that decides whether a user request should be allowed based on:
- user tier (e.g., `FREE`, `PREMIUM`)
- configured request policy
- selected rate-limiting algorithm

The service should support adding new algorithms and tier configurations with minimal code changes.

## Current Tier Policies
- `FREE` users use `TOKENBUCKET` with `10 requests / 60 seconds`
- `PREMIUM` users use `FIXEDWINDOW` with `100 requests / 60 seconds`

## Project Structure
- `main.py`: complete implementation (models, algorithms, factory, service, and demo)
- `README.md`: project explanation and interview notes

## LLD Components

### 1) Enums
- `UserTierType`: user tiers (`FREE`, `PREMIUM`)
- `RateLimitType`: algorithm types (`FIXEDWINDOW`, `TOKENBUCKET`)

### 2) Domain Models
- `User`
  - Holds `user_id` and `user_tier_type`
  - Exposes getters used by service layer
- `RateLimitConfig`
  - Holds `maxRequests` and `windowInSeconds`

### 3) Abstraction
- `RateLimiter` (abstract base class)
  - Contract: `allowRequest(user)`

### 4) Strategies
- `FixedWindowRateLimiter`
  - Keeps per-user request count and last request timestamp
  - Allows request if count is within limit inside window
  - Resets count when window expires

- `TokenBucketRateLimiter`
  - Keeps per-user available token count and last refill timestamp
  - Refills tokens over time (capped at bucket size)
  - Allows request only if at least one token is available

### 5) Factory
- `RateLimiterFactory`
  - Creates limiter instances from `RateLimitType`

### 6) Orchestrator / Service
- `RateLimiterService`
  - Holds tier -> limiter mapping
  - Chooses correct limiter based on user tier
  - Delegates `allowRequest` call to the selected limiter

## Request Flow
1. Client sends request with user context.
2. `RateLimiterService` reads the user tier.
3. Service finds configured limiter for that tier.
4. Chosen strategy (`FixedWindow` or `TokenBucket`) evaluates request.
5. Service returns `True` (allow) or `False` (reject).

## How To Run
Prerequisite: Python 3.x

```bash
python3 main.py
```

The demo simulates:
- 15 quick requests for a `FREE` user
- 120 quick requests for a `PREMIUM` user

## Time and Space Characteristics
- Average time per request: **O(1)** (hash map lookups/updates)
- Space: **O(U)** where `U` is number of active users tracked in memory

