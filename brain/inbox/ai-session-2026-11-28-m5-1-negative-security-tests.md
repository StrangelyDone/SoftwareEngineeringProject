---
title: "M5.1 Negative and Security Tests"
author: "Pranay Sanjan Kanneti"
created: 2026-11-28
tags: [youtube-mcp, ai-session, security, negative-tests, m5-1]
type: ai-session
---

# M5.1 Negative and Security Tests

## Summary

This session added offline negative and security coverage for M5.1 under Issue `#69`, covering malformed inputs, prompt-injection metadata, playlist confirmation boundaries, quota failures, OAuth expiry, HTTP 429 backoff, and fixture data hygiene.

## Goal

Verify `TQ-4` and the security requirements without live network calls while preserving the existing provider, repository, and MCP interfaces.

## What Worked

- Reused `FixtureMockProvider`, temporary SQLite repositories, FastMCP in-process calls, and `httpx.MockTransport`.
- Covered structured MCP errors, the 15-minute token lifecycle, replay protection, and zero-write proposal behavior.
- Verified untrusted metadata sanitization and the read-only provider boundary.

## What Failed

- The initial private-ID fixture set included private strings that did not satisfy the 11-character validator, so `PRIVATE123A` was added as a valid synthetic private video fixture identifier.

## Project Traceability & Connections

- **Issues:** Issue `#69`; M4 references `#62`, `#63`, and `#64`.
- **Requirements:** `TQ-4`, `FR-5`, `REQ-DB-4`, `NFR-SAFE-1` through `NFR-SAFE-3`, and `NFR-SEC-1` through `NFR-SEC-4`.
- **Related Notes:** [[prompt-injection-defense-for-untrusted-youtube-metadata]], [[youtube-oauth2-flow]], [[provider-pattern-isolation]], [[youtube-api-quota-system]], [[index]].
