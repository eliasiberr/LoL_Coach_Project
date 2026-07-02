# AI League of Legends Coach TDD (SOT #2)

Source spec: `/Users/elias/Desktop/LoL_Coach_Project/PLAN.md`
Bootstrap companion: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-bootstrap.md`
Architecture companion: `/Users/elias/Desktop/LoL_Coach_Project/docs/specs/lol-coach-product-architecture.md`
Generated: 2026-05-03
Scope: whole validated PLAN.md, all layers L0 through L11.

## Coverage Summary

| Metric | Count |
|---|---:|
| Total PLAN body FRs | 2423 |
| Cross-cutting FRs | 10 |
| Total FRs covered | 2433 |
| Total test IDs | 2725 |
| Generated requirement acceptance tests | 2433 |
| Manual high-risk suite tests | 292 |

| Kind | Test IDs |
|---|---:|
| CC | 289 |
| CT | 121 |
| E2E | 22 |
| IT | 314 |
| PERF | 87 |
| SEC | 208 |
| UT | 1208 |
| UX | 476 |

| Layer | Test IDs |
|---|---:|
| CC | 220 |
| L0 | 412 |
| L1 | 143 |
| L10 | 31 |
| L11 | 21 |
| L2 | 564 |
| L2.5 | 64 |
| L3A | 315 |
| L3B | 188 |
| L3.5 | 20 |
| L4 | 211 |
| L5 | 223 |
| L6 | 158 |
| L7 | 7 |
| L8 | 80 |
| L9 | 68 |

## CRITICAL Compliance Spine

The single most important test in this TDD is `T-CC-CC-900`: the exhaustive not-yet-post-game compliance matrix. If this test fails, the product can cross from post-game coaching into live-match coaching. Every layer that can emit, retrieve, schedule, render, publish, remember, share, export, or assemble coaching content must keep this test visible in its kickoff checklist.

The next two protected spine tests are `T-CC-SEC-034` for source-deletion cascade and `T-CC-IT-012` for evidence-spine universality. These do not replace `T-CC-CC-900`; they guard the other two highest-risk drift modes: deleted evidence leakage and uncited coaching claims.

## Coverage Matrix

Every FR ID from PLAN.md body plus Appendix A hard constraints maps to at least one test ID. Status is intentionally `Covered` for every row; the verification commands in the bootstrap document must fail CI if this table ever drifts.

| FR ID | Test ID(s) | Primary Layer | Primary Kind | Status |
|---|---|---|---|---|
| FR-§1.0-001 | T-L2-UX-001 | L2 | UX | Covered |
| FR-§1.0-002 | T-L2-UT-001 | L2 | UT | Covered |
| FR-§1.0-003 | T-L2-UT-002 | L2 | UT | Covered |
| FR-§1.0-004 | T-L2-UT-003 | L2 | UT | Covered |
| FR-§1.0-005 | T-L2-UX-002 | L2 | UX | Covered |
| FR-§1.0-006 | T-L2-UT-004 | L2 | UT | Covered |
| FR-§1.0-007 | T-L2-UX-003 | L2 | UX | Covered |
| FR-§1.0-008 | T-L2-UT-005 | L2 | UT | Covered |
| FR-§1.0-009 | T-L2-UX-004 | L2 | UX | Covered |
| FR-§1.0-010 | T-L2-CC-001 | L2 | CC | Covered |
| FR-§1.0-011 | T-L2-UT-006 | L2 | UT | Covered |
| FR-§1.0-012 | T-L2-UX-005 | L2 | UX | Covered |
| FR-§1.0-013 | T-L2-SEC-001 | L2 | SEC | Covered |
| FR-§1.0-014 | T-L2-SEC-002 | L2 | SEC | Covered |
| FR-§1.0-015 | T-L2-UX-006 | L2 | UX | Covered |
| FR-§1.0-016 | T-L2-CC-002 | L2 | CC | Covered |
| FR-§1.0-017 | T-L2-IT-001 | L2 | IT | Covered |
| FR-§1.0-018 | T-L2-UX-007 | L2 | UX | Covered |
| FR-§1.0-019 | T-L2-UT-007 | L2 | UT | Covered |
| FR-§1.0-020 | T-L2-UX-008 | L2 | UX | Covered |
| FR-§1.0-021 | T-L2-UT-008 | L2 | UT | Covered |
| FR-§1.0-022 | T-L2-UT-009 | L2 | UT | Covered |
| FR-§1.0-023 | T-L2-UX-009 | L2 | UX | Covered |
| FR-§1.0-024 | T-L2-IT-002 | L2 | IT | Covered |
| FR-§1.0-025 | T-L2-IT-003 | L2 | IT | Covered |
| FR-§1.0-026 | T-L2-UT-010 | L2 | UT | Covered |
| FR-§1.0-027 | T-L2-UX-010 | L2 | UX | Covered |
| FR-§1.0-028 | T-L2-SEC-003 | L2 | SEC | Covered |
| FR-§1.0-029 | T-L2-UT-011 | L2 | UT | Covered |
| FR-§1.0-030 | T-L2-UT-012 | L2 | UT | Covered |
| FR-§1.0-031 | T-L2-PERF-001 | L2 | PERF | Covered |
| FR-§1.0-032 | T-L2-UT-013 | L2 | UT | Covered |
| FR-§1.0-033 | T-L2-IT-004 | L2 | IT | Covered |
| FR-§1.0-034 | T-L2-PERF-002 | L2 | PERF | Covered |
| FR-§1.0-035 | T-L2-IT-005 | L2 | IT | Covered |
| FR-§1.0-036 | T-L2-UX-011 | L2 | UX | Covered |
| FR-§1.0-037 | T-L2-UT-014 | L2 | UT | Covered |
| FR-§1.0-038 | T-L2-PERF-003 | L2 | PERF | Covered |
| FR-§1.0-039 | T-L2-CT-001 | L2 | CT | Covered |
| FR-§1.0-040 | T-L2-PERF-004 | L2 | PERF | Covered |
| FR-§1.0-041 | T-L2-UX-012 | L2 | UX | Covered |
| FR-§1.0-042 | T-L2-SEC-004 | L2 | SEC | Covered |
| FR-§1.1-001 | T-L2-UT-015 | L2 | UT | Covered |
| FR-§1.1-002 | T-L2-UT-016 | L2 | UT | Covered |
| FR-§1.1-003 | T-L2-UT-017 | L2 | UT | Covered |
| FR-§1.1-004 | T-L2-UT-018 | L2 | UT | Covered |
| FR-§1.1-005 | T-L2-UT-019 | L2 | UT | Covered |
| FR-§1.1-006 | T-L2-UT-020 | L2 | UT | Covered |
| FR-§1.1-007 | T-L2-UT-021 | L2 | UT | Covered |
| FR-§1.1-008 | T-L2-UX-013 | L2 | UX | Covered |
| FR-§1.2-001 | T-L2-UX-014 | L2 | UX | Covered |
| FR-§1.2-002 | T-L2-UT-022 | L2 | UT | Covered |
| FR-§1.2-003 | T-L2-UT-023 | L2 | UT | Covered |
| FR-§1.2-004 | T-L2-UT-024 | L2 | UT | Covered |
| FR-§1.2-005 | T-L2-UT-025 | L2 | UT | Covered |
| FR-§1.2-006 | T-L2-UT-026 | L2 | UT | Covered |
| FR-§1.2-007 | T-L2-UT-027 | L2 | UT | Covered |
| FR-§1.2-008 | T-L2-UT-028 | L2 | UT | Covered |
| FR-§1.2-009 | T-L2-CC-003 | L2 | CC | Covered |
| FR-§1.2-010 | T-L2-UX-015 | L2 | UX | Covered |
| FR-§1.2-011 | T-L2-UT-029 | L2 | UT | Covered |
| FR-§1.2-012 | T-L2-UX-016 | L2 | UX | Covered |
| FR-§1.2-013 | T-L2-UT-030 | L2 | UT | Covered |
| FR-§1.2-014 | T-L2-UX-017 | L2 | UX | Covered |
| FR-§1.2-015 | T-L2-UT-031 | L2 | UT | Covered |
| FR-§1.2-016 | T-L2-UT-032 | L2 | UT | Covered |
| FR-§1.2-017 | T-L2-UT-033 | L2 | UT | Covered |
| FR-§1.2-018 | T-L2-UT-034 | L2 | UT | Covered |
| FR-§1.2-019 | T-L2-UT-035 | L2 | UT | Covered |
| FR-§1.2-020 | T-L2-UX-018 | L2 | UX | Covered |
| FR-§1.2-021 | T-L2-UX-019 | L2 | UX | Covered |
| FR-§1.2-022 | T-L2-UX-020 | L2 | UX | Covered |
| FR-§1.2-023 | T-L2-UT-036 | L2 | UT | Covered |
| FR-§1.2-024 | T-L2-UT-037 | L2 | UT | Covered |
| FR-§1.3-001 | T-L2-UT-038 | L2 | UT | Covered |
| FR-§1.3-002 | T-L2-UT-039 | L2 | UT | Covered |
| FR-§1.3-003 | T-L2-UT-040 | L2 | UT | Covered |
| FR-§1.3-004 | T-L2-UT-041 | L2 | UT | Covered |
| FR-§1.3-005 | T-L2-UT-042 | L2 | UT | Covered |
| FR-§1.3-006 | T-L2-UT-043 | L2 | UT | Covered |
| FR-§1.3-007 | T-L2-UT-044 | L2 | UT | Covered |
| FR-§1.3-008 | T-L2-UT-045 | L2 | UT | Covered |
| FR-§1.3-009 | T-L2-UT-046 | L2 | UT | Covered |
| FR-§1.3-010 | T-L2-UT-047 | L2 | UT | Covered |
| FR-§1.3-011 | T-L2-UX-021 | L2 | UX | Covered |
| FR-§1.3-012 | T-L2-UX-022 | L2 | UX | Covered |
| FR-§1.3-013 | T-L2-UX-023 | L2 | UX | Covered |
| FR-§1.3-014 | T-L2-UX-024 | L2 | UX | Covered |
| FR-§1.4-001 | T-L2-UX-025 | L2 | UX | Covered |
| FR-§1.4-002 | T-L2-UX-026 | L2 | UX | Covered |
| FR-§1.4-003 | T-L2-CC-004 | L2 | CC | Covered |
| FR-§1.4-004 | T-L2-CC-005 | L2 | CC | Covered |
| FR-§1.4-005 | T-L2-UT-048 | L2 | UT | Covered |
| FR-§1.4-006 | T-L2-CC-006 | L2 | CC | Covered |
| FR-§1.4-007 | T-L2-UT-049 | L2 | UT | Covered |
| FR-§1.4-008 | T-L2-PERF-005 | L2 | PERF | Covered |
| FR-§1.4-009 | T-L2-UX-027 | L2 | UX | Covered |
| FR-§2.0-001 | T-L2-UT-050 | L2 | UT | Covered |
| FR-§2.0-002 | T-L2-UX-028 | L2 | UX | Covered |
| FR-§2.0-003 | T-L2-UT-051 | L2 | UT | Covered |
| FR-§2.0-004 | T-L2-UT-052 | L2 | UT | Covered |
| FR-§2.0-005 | T-L2-UT-053 | L2 | UT | Covered |
| FR-§2.0-006 | T-L2-UT-054 | L2 | UT | Covered |
| FR-§2.0-007 | T-L2-UT-055 | L2 | UT | Covered |
| FR-§2.0-008 | T-L2-UT-056 | L2 | UT | Covered |
| FR-§2.0-009 | T-L2-UT-057 | L2 | UT | Covered |
| FR-§2.0-010 | T-L2-UT-058 | L2 | UT | Covered |
| FR-§2.0-011 | T-L2-UX-029 | L2 | UX | Covered |
| FR-§2.0-012 | T-L2-UT-059 | L2 | UT | Covered |
| FR-§2.0-013 | T-L2-UX-030 | L2 | UX | Covered |
| FR-§2.0-014 | T-L2-IT-006 | L2 | IT | Covered |
| FR-§2.0-015 | T-L2-UX-031 | L2 | UX | Covered |
| FR-§2.0-016 | T-L2-IT-007 | L2 | IT | Covered |
| FR-§2.0-017 | T-L2-UX-032 | L2 | UX | Covered |
| FR-§2.0-018 | T-L2-CC-007 | L2 | CC | Covered |
| FR-§2.0-019 | T-L2-UX-033 | L2 | UX | Covered |
| FR-§2.0-020 | T-L2-UT-060 | L2 | UT | Covered |
| FR-§2.0-021 | T-L2-UT-061 | L2 | UT | Covered |
| FR-§2.0-022 | T-L2-UT-062 | L2 | UT | Covered |
| FR-§2.0-023 | T-L2-UT-063 | L2 | UT | Covered |
| FR-§2.0-024 | T-L2-UT-064 | L2 | UT | Covered |
| FR-§2.0-025 | T-L2-UT-065 | L2 | UT | Covered |
| FR-§2.1-001 | T-L2-UT-066 | L2 | UT | Covered |
| FR-§2.1-002 | T-L2-UT-067 | L2 | UT | Covered |
| FR-§2.1-003 | T-L2-UX-034 | L2 | UX | Covered |
| FR-§2.1-004 | T-L2-UX-035 | L2 | UX | Covered |
| FR-§2.1-005 | T-L2-UT-068 | L2 | UT | Covered |
| FR-§2.1-006 | T-L2-UT-069 | L2 | UT | Covered |
| FR-§2.1-007 | T-L2-UT-070 | L2 | UT | Covered |
| FR-§2.1-008 | T-L2-UT-071 | L2 | UT | Covered |
| FR-§2.1-009 | T-L2-UT-072 | L2 | UT | Covered |
| FR-§2.1-010 | T-L2-UT-073 | L2 | UT | Covered |
| FR-§2.1-011 | T-L2-UT-074 | L2 | UT | Covered |
| FR-§2.1-012 | T-L2-SEC-005 | L2 | SEC | Covered |
| FR-§2.1-013 | T-L2-UX-036 | L2 | UX | Covered |
| FR-§2.1-014 | T-L2-UX-037 | L2 | UX | Covered |
| FR-§2.1-015 | T-L2-UX-038 | L2 | UX | Covered |
| FR-§2.1-016 | T-L2-UX-039 | L2 | UX | Covered |
| FR-§2.2-001 | T-L2-UT-075 | L2 | UT | Covered |
| FR-§2.2-002 | T-L2-SEC-006 | L2 | SEC | Covered |
| FR-§2.2-003 | T-L2-SEC-007 | L2 | SEC | Covered |
| FR-§2.2-004 | T-L2-UT-076 | L2 | UT | Covered |
| FR-§2.2-005 | T-L2-UT-077 | L2 | UT | Covered |
| FR-§2.2-006 | T-L2-UT-078 | L2 | UT | Covered |
| FR-§2.2-007 | T-L2-UT-079 | L2 | UT | Covered |
| FR-§2.2-008 | T-L2-UT-080 | L2 | UT | Covered |
| FR-§2.2-009 | T-L2-UT-081 | L2 | UT | Covered |
| FR-§2.2-010 | T-L2-UT-082 | L2 | UT | Covered |
| FR-§2.2-011 | T-L2-UT-083 | L2 | UT | Covered |
| FR-§2.2-012 | T-L2-UT-084 | L2 | UT | Covered |
| FR-§2.2-013 | T-L2-UT-085 | L2 | UT | Covered |
| FR-§2.2-014 | T-L2-UT-086 | L2 | UT | Covered |
| FR-§2.2-015 | T-L2-UT-087 | L2 | UT | Covered |
| FR-§2.2-016 | T-L2-UT-088 | L2 | UT | Covered |
| FR-§2.2-017 | T-L2-UT-089 | L2 | UT | Covered |
| FR-§2.3-001 | T-L2-UT-090 | L2 | UT | Covered |
| FR-§2.3-002 | T-L2-UT-091 | L2 | UT | Covered |
| FR-§2.3-003 | T-L2-UT-092 | L2 | UT | Covered |
| FR-§2.3-004 | T-L2-UT-093 | L2 | UT | Covered |
| FR-§2.3-005 | T-L2-UT-094 | L2 | UT | Covered |
| FR-§2.3-006 | T-L2-UT-095 | L2 | UT | Covered |
| FR-§2.3-007 | T-L2-UT-096 | L2 | UT | Covered |
| FR-§2.3-008 | T-L2-UT-097 | L2 | UT | Covered |
| FR-§2.3-009 | T-L2-UT-098 | L2 | UT | Covered |
| FR-§2.3-010 | T-L2-UT-099 | L2 | UT | Covered |
| FR-§2.3-011 | T-L2-UT-100 | L2 | UT | Covered |
| FR-§2.3-012 | T-L2-IT-008 | L2 | IT | Covered |
| FR-§2.3-013 | T-L2-UT-101 | L2 | UT | Covered |
| FR-§2.3-014 | T-L2-IT-009 | L2 | IT | Covered |
| FR-§2.3-015 | T-L2-UT-102 | L2 | UT | Covered |
| FR-§2.3-016 | T-L2-UT-103 | L2 | UT | Covered |
| FR-§2.3-017 | T-L2-UT-104 | L2 | UT | Covered |
| FR-§2.3-018 | T-L2-UT-105 | L2 | UT | Covered |
| FR-§2.3-019 | T-L2-UX-040 | L2 | UX | Covered |
| FR-§2.3-020 | T-L2-UT-106 | L2 | UT | Covered |
| FR-§2.3-021 | T-L2-UT-107 | L2 | UT | Covered |
| FR-§2.3-022 | T-L2-UT-108 | L2 | UT | Covered |
| FR-§2.3-023 | T-L2-UT-109 | L2 | UT | Covered |
| FR-§2.3-024 | T-L2-UT-110 | L2 | UT | Covered |
| FR-§2.3-025 | T-L2-UT-111 | L2 | UT | Covered |
| FR-§2.3-026 | T-L2-UT-112 | L2 | UT | Covered |
| FR-§2.3-027 | T-L2-UT-113 | L2 | UT | Covered |
| FR-§2.3-028 | T-L2-UT-114 | L2 | UT | Covered |
| FR-§2.4-001 | T-L2-UT-115 | L2 | UT | Covered |
| FR-§2.4-002 | T-L2-UT-116 | L2 | UT | Covered |
| FR-§2.4-003 | T-L2-UX-041 | L2 | UX | Covered |
| FR-§2.4-004 | T-L2-UT-117 | L2 | UT | Covered |
| FR-§2.4-005 | T-L2-UT-118 | L2 | UT | Covered |
| FR-§2.4-006 | T-L2-UT-119 | L2 | UT | Covered |
| FR-§2.4-007 | T-L2-UT-120 | L2 | UT | Covered |
| FR-§2.4-008 | T-L2-UT-121 | L2 | UT | Covered |
| FR-§2.4-009 | T-L2-UT-122 | L2 | UT | Covered |
| FR-§2.4-010 | T-L2-UT-123 | L2 | UT | Covered |
| FR-§2.4-011 | T-L2-UT-124 | L2 | UT | Covered |
| FR-§2.4-012 | T-L2-UT-125 | L2 | UT | Covered |
| FR-§3.1-001 | T-CC-UT-001 | CC | UT | Covered |
| FR-§3.1-002 | T-CC-UT-002 | CC | UT | Covered |
| FR-§3.1-003 | T-CC-UT-003 | CC | UT | Covered |
| FR-§3.1-004 | T-CC-UX-001 | CC | UX | Covered |
| FR-§3.1-005 | T-CC-UT-004 | CC | UT | Covered |
| FR-§3.2-001 | T-CC-CC-001 | CC | CC | Covered |
| FR-§3.2-002 | T-CC-UT-005 | CC | UT | Covered |
| FR-§3.2-003 | T-CC-UX-002 | CC | UX | Covered |
| FR-§3.2-004 | T-CC-UT-006 | CC | UT | Covered |
| FR-§3.2-005 | T-CC-UT-007 | CC | UT | Covered |
| FR-§3.2-006 | T-CC-UX-003 | CC | UX | Covered |
| FR-§3.2-007 | T-CC-UX-004 | CC | UX | Covered |
| FR-§3.2-008 | T-CC-SEC-001 | CC | SEC | Covered |
| FR-§3.3-001 | T-CC-CC-002 | CC | CC | Covered |
| FR-§3.3-002 | T-CC-UT-008 | CC | UT | Covered |
| FR-§3.3-003 | T-CC-UT-009 | CC | UT | Covered |
| FR-§3.3-004 | T-CC-IT-001 | CC | IT | Covered |
| FR-§3.3-005 | T-CC-CC-003 | CC | CC | Covered |
| FR-§3.3-006 | T-CC-SEC-002 | CC | SEC | Covered |
| FR-§3.5-001 | T-CC-PERF-001 | CC | PERF | Covered |
| FR-§3.5-002 | T-CC-CC-004 | CC | CC | Covered |
| FR-§3.5-003 | T-CC-UT-010 | CC | UT | Covered |
| FR-§3.5-004 | T-CC-PERF-002 | CC | PERF | Covered |
| FR-§3.5-005 | T-CC-IT-002 | CC | IT | Covered |
| FR-§3.5-006 | T-CC-PERF-003 | CC | PERF | Covered |
| FR-§3.5-007 | T-CC-CC-005 | CC | CC | Covered |
| FR-§3.5-008 | T-CC-IT-003 | CC | IT | Covered |
| FR-§3.5-009 | T-CC-UT-011 | CC | UT | Covered |
| FR-§3.5-010 | T-CC-UT-012 | CC | UT | Covered |
| FR-§3.6-001 | T-CC-CC-006 | CC | CC | Covered |
| FR-§3.6-002 | T-CC-CC-007 | CC | CC | Covered |
| FR-§3.6-003 | T-CC-UT-013 | CC | UT | Covered |
| FR-§3.6-004 | T-CC-CC-008 | CC | CC | Covered |
| FR-§3.6-005 | T-CC-UT-014 | CC | UT | Covered |
| FR-§3.6-006 | T-CC-CC-009 | CC | CC | Covered |
| FR-§3.6-007 | T-CC-SEC-003 | CC | SEC | Covered |
| FR-§3.6-008 | T-CC-SEC-004 | CC | SEC | Covered |
| FR-§3.6-009 | T-CC-SEC-005 | CC | SEC | Covered |
| FR-§3.6-010 | T-CC-CC-010 | CC | CC | Covered |
| FR-§3.6-011 | T-CC-CC-011 | CC | CC | Covered |
| FR-§4.1-001 | T-L1-CC-001 | L1 | CC | Covered |
| FR-§4.1-002 | T-L1-UX-001 | L1 | UX | Covered |
| FR-§4.1-003 | T-L1-UX-002 | L1 | UX | Covered |
| FR-§4.1-004 | T-L1-UT-001 | L1 | UT | Covered |
| FR-§4.1-005 | T-L1-UT-002 | L1 | UT | Covered |
| FR-§4.1-006 | T-L1-UT-003 | L1 | UT | Covered |
| FR-§4.1-007 | T-L1-UT-004 | L1 | UT | Covered |
| FR-§4.1-008 | T-L1-UT-005 | L1 | UT | Covered |
| FR-§4.1-009 | T-L1-UT-006 | L1 | UT | Covered |
| FR-§4.1-010 | T-L1-UT-007 | L1 | UT | Covered |
| FR-§4.1-011 | T-L1-UX-003 | L1 | UX | Covered |
| FR-§4.1-012 | T-L1-CC-002 | L1 | CC | Covered |
| FR-§4.2-001 | T-L1-CC-003 | L1 | CC | Covered |
| FR-§4.2-002 | T-L1-UT-008 | L1 | UT | Covered |
| FR-§4.2-003 | T-L1-SEC-001 | L1 | SEC | Covered |
| FR-§4.2-004 | T-L1-PERF-001 | L1 | PERF | Covered |
| FR-§4.2-005 | T-L1-SEC-002 | L1 | SEC | Covered |
| FR-§4.2-006 | T-L1-UX-004 | L1 | UX | Covered |
| FR-§4.2-007 | T-L1-SEC-003 | L1 | SEC | Covered |
| FR-§4.2-008 | T-L1-UX-005 | L1 | UX | Covered |
| FR-§4.2-009 | T-L1-CC-004 | L1 | CC | Covered |
| FR-§4.2-010 | T-L1-UT-009 | L1 | UT | Covered |
| FR-§4.2-011 | T-L1-UX-006 | L1 | UX | Covered |
| FR-§4.2-012 | T-L1-UX-007 | L1 | UX | Covered |
| FR-§4.2-013 | T-L1-UT-010 | L1 | UT | Covered |
| FR-§4.2-014 | T-L1-UT-011 | L1 | UT | Covered |
| FR-§4.2-015 | T-L1-SEC-004 | L1 | SEC | Covered |
| FR-§4.3-001 | T-L8-UT-001 | L8 | UT | Covered |
| FR-§4.3-002 | T-L8-UT-002 | L8 | UT | Covered |
| FR-§4.3-003 | T-L8-UT-003 | L8 | UT | Covered |
| FR-§4.3-004 | T-L8-UT-004 | L8 | UT | Covered |
| FR-§4.3-005 | T-L8-UT-005 | L8 | UT | Covered |
| FR-§4.3-006 | T-L8-UT-006 | L8 | UT | Covered |
| FR-§4.3-007 | T-L8-UT-007 | L8 | UT | Covered |
| FR-§4.3-008 | T-L8-UT-008 | L8 | UT | Covered |
| FR-§4.3-009 | T-L8-IT-001 | L8 | IT | Covered |
| FR-§4.3-010 | T-L8-CC-001 | L8 | CC | Covered |
| FR-§4.3-011 | T-L8-CC-002 | L8 | CC | Covered |
| FR-§4.3-012 | T-L8-CC-003 | L8 | CC | Covered |
| FR-§4.3-013 | T-L8-CC-004 | L8 | CC | Covered |
| FR-§4.3-014 | T-L8-SEC-001 | L8 | SEC | Covered |
| FR-§4.3-015 | T-L8-SEC-002 | L8 | SEC | Covered |
| FR-§4.3-016 | T-L8-IT-002 | L8 | IT | Covered |
| FR-§4.4-001 | T-L3B-IT-001 | L3B | IT | Covered |
| FR-§4.4-002 | T-L3B-IT-002 | L3B | IT | Covered |
| FR-§4.4-003 | T-L3B-IT-003 | L3B | IT | Covered |
| FR-§4.4-004 | T-L3B-UT-001 | L3B | UT | Covered |
| FR-§4.4-005 | T-L3B-UX-001 | L3B | UX | Covered |
| FR-§4.4-006 | T-L3B-SEC-001 | L3B | SEC | Covered |
| FR-§4.4-007 | T-L3B-PERF-001 | L3B | PERF | Covered |
| FR-§4.4-008 | T-L3B-CT-001 | L3B | CT | Covered |
| FR-§4.4-009 | T-L3B-CT-002 | L3B | CT | Covered |
| FR-§4.4-010 | T-L3B-CC-001 | L3B | CC | Covered |
| FR-§4.4-011 | T-L3B-UX-002 | L3B | UX | Covered |
| FR-§4.4-012 | T-L3B-CC-002 | L3B | CC | Covered |
| FR-§4.4-013 | T-L3B-CT-003 | L3B | CT | Covered |
| FR-§4.4-014 | T-L3B-CC-003 | L3B | CC | Covered |
| FR-§4.4-015 | T-L3B-PERF-002 | L3B | PERF | Covered |
| FR-§4.4-016 | T-L3B-CC-004 | L3B | CC | Covered |
| FR-§4.5-001 | T-L3A-UX-001 | L3A | UX | Covered |
| FR-§4.5-002 | T-L3A-UT-001 | L3A | UT | Covered |
| FR-§4.5-003 | T-L3A-UT-002 | L3A | UT | Covered |
| FR-§4.5-004 | T-L3A-UT-003 | L3A | UT | Covered |
| FR-§4.5-005 | T-L3A-IT-001 | L3A | IT | Covered |
| FR-§4.5-006 | T-L3A-IT-002 | L3A | IT | Covered |
| FR-§4.5-007 | T-L3A-UT-004 | L3A | UT | Covered |
| FR-§4.5-008 | T-L3A-PERF-001 | L3A | PERF | Covered |
| FR-§4.5-009 | T-L3A-UT-005 | L3A | UT | Covered |
| FR-§4.5-010 | T-L3A-UT-006 | L3A | UT | Covered |
| FR-§4.5-011 | T-L3A-UT-007 | L3A | UT | Covered |
| FR-§4.5-012 | T-L3A-UT-008 | L3A | UT | Covered |
| FR-§4.6-001 | T-CC-UT-015 | CC | UT | Covered |
| FR-§4.6-002 | T-CC-SEC-006, T-CC-SEC-034 | CC | SEC | Covered |
| FR-§4.6-003 | T-CC-SEC-007, T-CC-SEC-034 | CC | SEC | Covered |
| FR-§4.6-004 | T-CC-CC-012 | CC | CC | Covered |
| FR-§4.6-005 | T-CC-SEC-008 | CC | SEC | Covered |
| FR-§4.6-006 | T-CC-SEC-009 | CC | SEC | Covered |
| FR-§4.6-007 | T-CC-SEC-010 | CC | SEC | Covered |
| FR-§4.6-008 | T-CC-SEC-011 | CC | SEC | Covered |
| FR-§4.6-009 | T-CC-SEC-012 | CC | SEC | Covered |
| FR-§5.0-001 | T-L5-UT-001 | L5 | UT | Covered |
| FR-§5.0-002 | T-L5-UX-001 | L5 | UX | Covered |
| FR-§5.0-003 | T-L5-UT-002 | L5 | UT | Covered |
| FR-§5.0-004 | T-L5-UX-002 | L5 | UX | Covered |
| FR-§5.0-005 | T-L5-UX-003 | L5 | UX | Covered |
| FR-§5.0-006 | T-L5-UX-004 | L5 | UX | Covered |
| FR-§5.0-007 | T-L5-UT-003 | L5 | UT | Covered |
| FR-§5.0-008 | T-L5-UX-005 | L5 | UX | Covered |
| FR-§5.0-009 | T-L5-UX-006 | L5 | UX | Covered |
| FR-§5.0-010 | T-L5-UX-007 | L5 | UX | Covered |
| FR-§5.0-011 | T-L5-UX-008 | L5 | UX | Covered |
| FR-§5.0-012 | T-L5-SEC-001 | L5 | SEC | Covered |
| FR-§5.1-001 | T-L5-UX-009 | L5 | UX | Covered |
| FR-§5.1-002 | T-L5-UT-004 | L5 | UT | Covered |
| FR-§5.1-003 | T-L5-UT-005 | L5 | UT | Covered |
| FR-§5.1-004 | T-L5-UT-006 | L5 | UT | Covered |
| FR-§5.1-005 | T-L5-UT-007 | L5 | UT | Covered |
| FR-§5.1-006 | T-L5-UX-010 | L5 | UX | Covered |
| FR-§5.1-007 | T-L5-CC-001 | L5 | CC | Covered |
| FR-§5.1-008 | T-L5-IT-001 | L5 | IT | Covered |
| FR-§5.1-009 | T-L5-UT-008 | L5 | UT | Covered |
| FR-§5.1-010 | T-L5-UT-009 | L5 | UT | Covered |
| FR-§5.1-011 | T-L5-PERF-001 | L5 | PERF | Covered |
| FR-§5.1-012 | T-L5-UT-010 | L5 | UT | Covered |
| FR-§5.1-013 | T-L5-UT-011 | L5 | UT | Covered |
| FR-§5.1-014 | T-L5-UT-012 | L5 | UT | Covered |
| FR-§5.1-015 | T-L5-UT-013 | L5 | UT | Covered |
| FR-§5.1-016 | T-L5-UT-014 | L5 | UT | Covered |
| FR-§5.1-017 | T-L5-UX-011 | L5 | UX | Covered |
| FR-§5.1-018 | T-L5-UT-015 | L5 | UT | Covered |
| FR-§5.1-019 | T-L5-UX-012 | L5 | UX | Covered |
| FR-§5.1-020 | T-L5-UX-013 | L5 | UX | Covered |
| FR-§5.1-021 | T-L5-UT-016 | L5 | UT | Covered |
| FR-§5.1-022 | T-L5-UT-017 | L5 | UT | Covered |
| FR-§5.1-023 | T-L5-UX-014 | L5 | UX | Covered |
| FR-§5.1-024 | T-L5-CC-002 | L5 | CC | Covered |
| FR-§5.1-025 | T-L5-SEC-002 | L5 | SEC | Covered |
| FR-§5.1-026 | T-L5-UT-018 | L5 | UT | Covered |
| FR-§5.1-027 | T-L5-UT-019 | L5 | UT | Covered |
| FR-§5.1-028 | T-L5-UX-015 | L5 | UX | Covered |
| FR-§5.1-029 | T-L5-UT-020 | L5 | UT | Covered |
| FR-§5.1-030 | T-L5-E2E-001 | L5 | E2E | Covered |
| FR-§5.1-031 | T-L5-UX-016 | L5 | UX | Covered |
| FR-§5.1-032 | T-L5-UT-021 | L5 | UT | Covered |
| FR-§5.1-033 | T-L5-UT-022 | L5 | UT | Covered |
| FR-§5.2-001 | T-L5-UT-023 | L5 | UT | Covered |
| FR-§5.2-002 | T-L5-UX-017 | L5 | UX | Covered |
| FR-§5.2-003 | T-L5-UX-018 | L5 | UX | Covered |
| FR-§5.2-004 | T-L5-UT-024 | L5 | UT | Covered |
| FR-§5.2-005 | T-L5-CC-003 | L5 | CC | Covered |
| FR-§5.2-006 | T-L5-IT-002 | L5 | IT | Covered |
| FR-§5.2-007 | T-L5-PERF-002 | L5 | PERF | Covered |
| FR-§5.2-008 | T-L5-UT-025 | L5 | UT | Covered |
| FR-§5.2-009 | T-L5-UT-026 | L5 | UT | Covered |
| FR-§5.2-010 | T-L5-UT-027 | L5 | UT | Covered |
| FR-§5.2-011 | T-L5-UX-019 | L5 | UX | Covered |
| FR-§5.2-012 | T-L5-UX-020 | L5 | UX | Covered |
| FR-§5.2-013 | T-L5-UT-028 | L5 | UT | Covered |
| FR-§5.2-014 | T-L5-UX-021 | L5 | UX | Covered |
| FR-§5.2-015 | T-L5-UX-022 | L5 | UX | Covered |
| FR-§5.2-016 | T-L5-UT-029 | L5 | UT | Covered |
| FR-§5.2-017 | T-L5-UT-030 | L5 | UT | Covered |
| FR-§5.2-018 | T-L5-UT-031 | L5 | UT | Covered |
| FR-§5.2-019 | T-L5-UT-032 | L5 | UT | Covered |
| FR-§5.2-020 | T-L5-UT-033 | L5 | UT | Covered |
| FR-§5.2-021 | T-L5-UT-034 | L5 | UT | Covered |
| FR-§5.2-022 | T-L5-UT-035 | L5 | UT | Covered |
| FR-§5.2-023 | T-L5-UT-036 | L5 | UT | Covered |
| FR-§5.2-024 | T-L5-UT-037 | L5 | UT | Covered |
| FR-§5.2-025 | T-L5-UT-038 | L5 | UT | Covered |
| FR-§5.2-026 | T-L5-UT-039 | L5 | UT | Covered |
| FR-§5.2-027 | T-L5-UT-040 | L5 | UT | Covered |
| FR-§5.2-028 | T-L5-UT-041 | L5 | UT | Covered |
| FR-§5.2-029 | T-L5-UX-023 | L5 | UX | Covered |
| FR-§5.2-030 | T-L5-UX-024 | L5 | UX | Covered |
| FR-§5.2-031 | T-L5-UX-025 | L5 | UX | Covered |
| FR-§5.2-032 | T-L5-UX-026 | L5 | UX | Covered |
| FR-§5.2-033 | T-L5-UT-042 | L5 | UT | Covered |
| FR-§5.2-034 | T-L5-UT-043 | L5 | UT | Covered |
| FR-§5.2-035 | T-L5-UX-027 | L5 | UX | Covered |
| FR-§5.2-036 | T-L5-UX-028 | L5 | UX | Covered |
| FR-§5.2-037 | T-L5-UX-029 | L5 | UX | Covered |
| FR-§5.2-038 | T-L5-UT-044 | L5 | UT | Covered |
| FR-§5.2-039 | T-L5-UT-045 | L5 | UT | Covered |
| FR-§5.2-040 | T-L5-UT-046 | L5 | UT | Covered |
| FR-§5.2-041 | T-L5-UT-047 | L5 | UT | Covered |
| FR-§5.2-042 | T-L5-UX-030 | L5 | UX | Covered |
| FR-§5.2-043 | T-L5-UT-048 | L5 | UT | Covered |
| FR-§5.2-044 | T-L5-UX-031 | L5 | UX | Covered |
| FR-§5.2-045 | T-L5-UX-032 | L5 | UX | Covered |
| FR-§5.2-046 | T-L5-UX-033 | L5 | UX | Covered |
| FR-§5.3-001 | T-L5-UX-034 | L5 | UX | Covered |
| FR-§5.3-002 | T-L5-UX-035 | L5 | UX | Covered |
| FR-§5.3-003 | T-L5-UX-036 | L5 | UX | Covered |
| FR-§5.3-004 | T-L5-IT-003 | L5 | IT | Covered |
| FR-§5.3-005 | T-L5-UT-049 | L5 | UT | Covered |
| FR-§5.3-006 | T-L5-UT-050 | L5 | UT | Covered |
| FR-§5.3-007 | T-L5-UT-051 | L5 | UT | Covered |
| FR-§5.3-008 | T-L5-UT-052 | L5 | UT | Covered |
| FR-§5.3-009 | T-L5-UX-037 | L5 | UX | Covered |
| FR-§5.3-010 | T-L5-UT-053 | L5 | UT | Covered |
| FR-§5.3-011 | T-L5-SEC-003 | L5 | SEC | Covered |
| FR-§5.3-012 | T-L5-UX-038 | L5 | UX | Covered |
| FR-§5.3-013 | T-L5-UT-054 | L5 | UT | Covered |
| FR-§5.3-014 | T-L5-UX-039 | L5 | UX | Covered |
| FR-§5.3-015 | T-L5-SEC-004 | L5 | SEC | Covered |
| FR-§5.3-016 | T-L5-UT-055 | L5 | UT | Covered |
| FR-§5.3-017 | T-L5-UX-040 | L5 | UX | Covered |
| FR-§5.3-018 | T-L5-IT-004 | L5 | IT | Covered |
| FR-§5.3-019 | T-L5-CT-001 | L5 | CT | Covered |
| FR-§5.3-020 | T-L5-UT-056 | L5 | UT | Covered |
| FR-§5.4-001 | T-L5-UX-041 | L5 | UX | Covered |
| FR-§5.4-002 | T-L5-UX-042 | L5 | UX | Covered |
| FR-§5.4-003 | T-L5-UX-043 | L5 | UX | Covered |
| FR-§5.4-004 | T-L5-UT-057 | L5 | UT | Covered |
| FR-§5.4-005 | T-L5-UX-044 | L5 | UX | Covered |
| FR-§5.4-006 | T-L5-UX-045 | L5 | UX | Covered |
| FR-§5.4-007 | T-L5-IT-005 | L5 | IT | Covered |
| FR-§5.4-008 | T-L5-CT-002 | L5 | CT | Covered |
| FR-§5.4-009 | T-L5-SEC-005 | L5 | SEC | Covered |
| FR-§5.4-010 | T-L5-UT-058 | L5 | UT | Covered |
| FR-§5.4-011 | T-L5-UX-046 | L5 | UX | Covered |
| FR-§5.4-012 | T-L5-UX-047 | L5 | UX | Covered |
| FR-§5.4-013 | T-L5-UX-048 | L5 | UX | Covered |
| FR-§5.4-014 | T-L5-UT-059 | L5 | UT | Covered |
| FR-§5.4-015 | T-L5-UT-060 | L5 | UT | Covered |
| FR-§5.4-016 | T-L5-PERF-003 | L5 | PERF | Covered |
| FR-§5.4-017 | T-L5-IT-006 | L5 | IT | Covered |
| FR-§5.4-018 | T-L5-UX-049 | L5 | UX | Covered |
| FR-§5.4-019 | T-L5-UX-050 | L5 | UX | Covered |
| FR-§5.4-020 | T-L5-UT-061 | L5 | UT | Covered |
| FR-§5.4-021 | T-L5-UX-051 | L5 | UX | Covered |
| FR-§5.4-022 | T-L5-CT-003 | L5 | CT | Covered |
| FR-§5.4-023 | T-L5-UX-052 | L5 | UX | Covered |
| FR-§5.4-024 | T-L5-UX-053 | L5 | UX | Covered |
| FR-§5.4-025 | T-L5-UT-062 | L5 | UT | Covered |
| FR-§5.4-026 | T-L5-UT-063 | L5 | UT | Covered |
| FR-§5.4-027 | T-L5-SEC-006 | L5 | SEC | Covered |
| FR-§5.4-028 | T-L5-SEC-007 | L5 | SEC | Covered |
| FR-§5.4-029 | T-L5-UT-064 | L5 | UT | Covered |
| FR-§5.4-030 | T-L5-UX-054 | L5 | UX | Covered |
| FR-§5.4-031 | T-L5-UT-065 | L5 | UT | Covered |
| FR-§5.4-032 | T-L5-PERF-004 | L5 | PERF | Covered |
| FR-§5.4-033 | T-L5-PERF-005 | L5 | PERF | Covered |
| FR-§5.4-034 | T-L5-UX-055 | L5 | UX | Covered |
| FR-§5.4-035 | T-L5-UX-056 | L5 | UX | Covered |
| FR-§5.4-036 | T-L5-UT-066 | L5 | UT | Covered |
| FR-§5.4-037 | T-L5-UT-067 | L5 | UT | Covered |
| FR-§5.5-001 | T-L5-PERF-006 | L5 | PERF | Covered |
| FR-§5.5-002 | T-L5-UT-068 | L5 | UT | Covered |
| FR-§5.5-003 | T-L5-UT-069 | L5 | UT | Covered |
| FR-§5.5-004 | T-L5-UT-070 | L5 | UT | Covered |
| FR-§5.5-005 | T-L5-IT-007 | L5 | IT | Covered |
| FR-§5.5-006 | T-L5-UT-071 | L5 | UT | Covered |
| FR-§5.5-007 | T-L5-PERF-007 | L5 | PERF | Covered |
| FR-§5.5-008 | T-L5-IT-008 | L5 | IT | Covered |
| FR-§5.5-009 | T-L5-SEC-008 | L5 | SEC | Covered |
| FR-§5.5-010 | T-L5-UT-072 | L5 | UT | Covered |
| FR-§5.5-011 | T-L5-SEC-009 | L5 | SEC | Covered |
| FR-§5.5-012 | T-L5-CC-004 | L5 | CC | Covered |
| FR-§5.6-001 | T-L5-UX-057 | L5 | UX | Covered |
| FR-§5.6-002 | T-L5-UX-058 | L5 | UX | Covered |
| FR-§5.6-003 | T-L5-UT-073 | L5 | UT | Covered |
| FR-§5.6-004 | T-L5-UT-074 | L5 | UT | Covered |
| FR-§5.6-005 | T-L5-UT-075 | L5 | UT | Covered |
| FR-§5.6-006 | T-L5-UT-076 | L5 | UT | Covered |
| FR-§5.6-007 | T-L5-UT-077 | L5 | UT | Covered |
| FR-§5.6-008 | T-L5-UX-059 | L5 | UX | Covered |
| FR-§5.6-009 | T-L5-UT-078 | L5 | UT | Covered |
| FR-§5.7-001 | T-L5-UX-060 | L5 | UX | Covered |
| FR-§5.7-002 | T-L5-UX-061 | L5 | UX | Covered |
| FR-§5.7-003 | T-L5-UX-062 | L5 | UX | Covered |
| FR-§5.7-004 | T-L5-UX-063 | L5 | UX | Covered |
| FR-§5.7-005 | T-L5-IT-009 | L5 | IT | Covered |
| FR-§5.7-006 | T-L5-UX-064 | L5 | UX | Covered |
| FR-§5.7-007 | T-L5-UX-065 | L5 | UX | Covered |
| FR-§5.7-008 | T-L5-UX-066 | L5 | UX | Covered |
| FR-§5.7-009 | T-L5-UX-067 | L5 | UX | Covered |
| FR-§5.7-010 | T-L5-UX-068 | L5 | UX | Covered |
| FR-§5.7-011 | T-L5-UT-079 | L5 | UT | Covered |
| FR-§5.7-012 | T-L5-UX-069 | L5 | UX | Covered |
| FR-§5.7-013 | T-L5-UX-070 | L5 | UX | Covered |
| FR-§5.7-014 | T-L5-UT-080 | L5 | UT | Covered |
| FR-§5.7-015 | T-L5-UX-071 | L5 | UX | Covered |
| FR-§5.7-016 | T-L5-UX-072 | L5 | UX | Covered |
| FR-§5.7-017 | T-L5-UT-081 | L5 | UT | Covered |
| FR-§5.7-018 | T-L5-UX-073 | L5 | UX | Covered |
| FR-§5.7-019 | T-L5-UX-074 | L5 | UX | Covered |
| FR-§5.7-020 | T-L5-UX-075 | L5 | UX | Covered |
| FR-§5.7-021 | T-L5-UX-076 | L5 | UX | Covered |
| FR-§5.7-022 | T-L5-UX-077 | L5 | UX | Covered |
| FR-§5.7-023 | T-L5-IT-010 | L5 | IT | Covered |
| FR-§5.7-024 | T-L5-UX-078 | L5 | UX | Covered |
| FR-§5.7-025 | T-L5-UX-079 | L5 | UX | Covered |
| FR-§6.1-001 | T-L0-UT-001 | L0 | UT | Covered |
| FR-§6.1-002 | T-L0-UT-002 | L0 | UT | Covered |
| FR-§6.1-003 | T-L0-UT-003 | L0 | UT | Covered |
| FR-§6.1-004 | T-L0-SEC-001 | L0 | SEC | Covered |
| FR-§6.1-005 | T-L0-IT-001 | L0 | IT | Covered |
| FR-§6.1-006 | T-L0-UT-004 | L0 | UT | Covered |
| FR-§6.1-007 | T-L0-SEC-002 | L0 | SEC | Covered |
| FR-§6.1-008 | T-L0-IT-002 | L0 | IT | Covered |
| FR-§6.1-009 | T-L0-IT-003 | L0 | IT | Covered |
| FR-§6.1-010 | T-L0-IT-004 | L0 | IT | Covered |
| FR-§6.1-011 | T-L0-IT-005 | L0 | IT | Covered |
| FR-§6.1-012 | T-L0-CT-001 | L0 | CT | Covered |
| FR-§6.1-013 | T-L0-IT-006 | L0 | IT | Covered |
| FR-§6.1-014 | T-L0-IT-007 | L0 | IT | Covered |
| FR-§6.1-015 | T-L0-UX-001 | L0 | UX | Covered |
| FR-§6.1-016 | T-L0-IT-008 | L0 | IT | Covered |
| FR-§6.1-017 | T-L0-IT-009 | L0 | IT | Covered |
| FR-§6.1-018 | T-L0-UX-002 | L0 | UX | Covered |
| FR-§6.1-019 | T-L0-SEC-003 | L0 | SEC | Covered |
| FR-§6.2-001 | T-L0-UX-003 | L0 | UX | Covered |
| FR-§6.2-002 | T-L0-CC-001 | L0 | CC | Covered |
| FR-§6.2-003 | T-L0-IT-010 | L0 | IT | Covered |
| FR-§6.2-004 | T-L0-UT-005 | L0 | UT | Covered |
| FR-§6.2-005 | T-L0-UT-006 | L0 | UT | Covered |
| FR-§6.2-006 | T-L0-UT-007 | L0 | UT | Covered |
| FR-§6.2-007 | T-L0-UX-004 | L0 | UX | Covered |
| FR-§6.2-008 | T-L0-UX-005 | L0 | UX | Covered |
| FR-§6.2-009 | T-L0-SEC-004 | L0 | SEC | Covered |
| FR-§6.2-010 | T-L0-SEC-005 | L0 | SEC | Covered |
| FR-§6.2-011 | T-L0-SEC-006 | L0 | SEC | Covered |
| FR-§6.3-001 | T-L0-IT-011 | L0 | IT | Covered |
| FR-§6.3-002 | T-L0-IT-012 | L0 | IT | Covered |
| FR-§6.3-003 | T-L0-UX-006 | L0 | UX | Covered |
| FR-§6.3-004 | T-L0-IT-013 | L0 | IT | Covered |
| FR-§6.3-005 | T-L0-IT-014 | L0 | IT | Covered |
| FR-§6.3-006 | T-L0-SEC-007 | L0 | SEC | Covered |
| FR-§6.3-007 | T-L0-SEC-008 | L0 | SEC | Covered |
| FR-§6.3-008 | T-L0-SEC-009 | L0 | SEC | Covered |
| FR-§6.3-009 | T-L0-IT-015 | L0 | IT | Covered |
| FR-§7.1-001 | T-L0-UT-008 | L0 | UT | Covered |
| FR-§7.1-002 | T-L0-UT-009 | L0 | UT | Covered |
| FR-§7.1-003 | T-L0-SEC-010 | L0 | SEC | Covered |
| FR-§7.1-004 | T-L0-UT-010 | L0 | UT | Covered |
| FR-§7.1-005 | T-L0-UT-011 | L0 | UT | Covered |
| FR-§7.1-006 | T-L0-UX-007 | L0 | UX | Covered |
| FR-§7.1-007 | T-L0-IT-016 | L0 | IT | Covered |
| FR-§7.1-008 | T-L0-UT-012 | L0 | UT | Covered |
| FR-§7.1-009 | T-L0-SEC-011 | L0 | SEC | Covered |
| FR-§7.1-010 | T-L0-SEC-012 | L0 | SEC | Covered |
| FR-§7.1-011 | T-L0-CT-002 | L0 | CT | Covered |
| FR-§7.1-012 | T-L0-IT-017 | L0 | IT | Covered |
| FR-§7.1-013 | T-L0-UX-008 | L0 | UX | Covered |
| FR-§7.1-014 | T-L0-SEC-013, T-CC-SEC-034 | L0 | SEC | Covered |
| FR-§7.1-015 | T-L0-CC-002 | L0 | CC | Covered |
| FR-§7.1-016 | T-L0-UT-013 | L0 | UT | Covered |
| FR-§7.1-017 | T-L0-CT-003 | L0 | CT | Covered |
| FR-§7.1-018 | T-L0-UT-014 | L0 | UT | Covered |
| FR-§7.1-019 | T-L0-IT-018 | L0 | IT | Covered |
| FR-§7.1-020 | T-L0-CC-003 | L0 | CC | Covered |
| FR-§7.1-021 | T-L0-IT-019 | L0 | IT | Covered |
| FR-§7.1-022 | T-L0-UT-015 | L0 | UT | Covered |
| FR-§7.1-023 | T-L0-UT-016 | L0 | UT | Covered |
| FR-§8.1-001 | T-L0-UT-017 | L0 | UT | Covered |
| FR-§8.1-002 | T-L0-SEC-014 | L0 | SEC | Covered |
| FR-§8.1-003 | T-L0-SEC-015 | L0 | SEC | Covered |
| FR-§8.1-004 | T-L0-UT-018 | L0 | UT | Covered |
| FR-§8.1-005 | T-L0-UT-019 | L0 | UT | Covered |
| FR-§8.1-006 | T-L0-UT-020 | L0 | UT | Covered |
| FR-§8.1-007 | T-L0-IT-020 | L0 | IT | Covered |
| FR-§8.1-008 | T-L0-CC-004 | L0 | CC | Covered |
| FR-§8.1-009 | T-L0-CC-005 | L0 | CC | Covered |
| FR-§8.1-010 | T-L0-UT-021 | L0 | UT | Covered |
| FR-§8.1-011 | T-L0-UT-022 | L0 | UT | Covered |
| FR-§8.1-012 | T-L0-CC-006 | L0 | CC | Covered |
| FR-§8.1-013 | T-L0-UT-023 | L0 | UT | Covered |
| FR-§8.1-014 | T-L0-UT-024 | L0 | UT | Covered |
| FR-§8.1-015 | T-L0-UT-025 | L0 | UT | Covered |
| FR-§8.1-016 | T-L0-IT-021 | L0 | IT | Covered |
| FR-§8.1-017 | T-L0-UX-009 | L0 | UX | Covered |
| FR-§8.1-018 | T-L0-UX-010 | L0 | UX | Covered |
| FR-§8.1-019 | T-L0-UT-026 | L0 | UT | Covered |
| FR-§8.1-020 | T-L0-UT-027 | L0 | UT | Covered |
| FR-§8.1-021 | T-L0-UT-028 | L0 | UT | Covered |
| FR-§8.1-022 | T-L0-UT-029 | L0 | UT | Covered |
| FR-§8.1-023 | T-L0-UT-030 | L0 | UT | Covered |
| FR-§8.1-024 | T-L0-UT-031 | L0 | UT | Covered |
| FR-§8.1-025 | T-L0-UT-032 | L0 | UT | Covered |
| FR-§8.1-026 | T-L0-UT-033 | L0 | UT | Covered |
| FR-§8.1-027 | T-L0-UT-034 | L0 | UT | Covered |
| FR-§8.1-028 | T-L0-CT-004 | L0 | CT | Covered |
| FR-§8.1-029 | T-L0-UX-011 | L0 | UX | Covered |
| FR-§8.1-030 | T-L0-UT-035 | L0 | UT | Covered |
| FR-§8.1-031 | T-L0-SEC-016 | L0 | SEC | Covered |
| FR-§8.1-032 | T-L0-UX-012 | L0 | UX | Covered |
| FR-§8.1-033 | T-L0-PERF-001 | L0 | PERF | Covered |
| FR-§8.1-034 | T-L0-UX-013 | L0 | UX | Covered |
| FR-§8.1-056 | T-L0-SEC-017, T-L0-IT-066, T-L0-IT-067, T-L0-IT-068 | L0 | SEC | Covered |
| FR-§8.1-057 | T-L0-CC-007, T-L1-IT-008, T-L1-IT-009, T-L1-IT-010, T-L1-IT-011 | L0 | CC | Covered |
| FR-§8.1-058 | T-L0-CT-005, T-L2-IT-025, T-L2-IT-026, T-L2-IT-027 | L0 | CT | Covered |
| FR-§8.1-059 | T-L0-SEC-018, T-L2.5-IT-006, T-L2.5-IT-007, T-L2.5-IT-008 | L0 | SEC | Covered |
| FR-§8.1-060 | T-L0-SEC-019, T-L3A-IT-070, T-L3A-IT-071, T-L3A-IT-072 | L0 | SEC | Covered |
| FR-§8.1-061 | T-L0-PERF-002, T-L4-IT-011, T-L4-IT-012, T-L4-IT-013, T-L4-IT-014 | L0 | PERF | Covered |
| FR-§8.1-035 | T-L0-SEC-020 | L0 | SEC | Covered |
| FR-§8.1-036 | T-L0-CT-006 | L0 | CT | Covered |
| FR-§8.1-037 | T-L0-CC-008 | L0 | CC | Covered |
| FR-§8.1-038 | T-L0-IT-022 | L0 | IT | Covered |
| FR-§8.1-039 | T-L0-CT-007 | L0 | CT | Covered |
| FR-§8.1-040 | T-L0-CT-008 | L0 | CT | Covered |
| FR-§8.1-041 | T-L0-SEC-021 | L0 | SEC | Covered |
| FR-§8.1-042 | T-L0-CC-009 | L0 | CC | Covered |
| FR-§8.1-043 | T-L0-CC-010 | L0 | CC | Covered |
| FR-§8.1-044 | T-L0-CT-009 | L0 | CT | Covered |
| FR-§8.1-045 | T-L0-UT-036 | L0 | UT | Covered |
| FR-§8.1-046 | T-L0-IT-023 | L0 | IT | Covered |
| FR-§8.1-047 | T-L0-UT-037 | L0 | UT | Covered |
| FR-§8.1-048 | T-L0-UT-038 | L0 | UT | Covered |
| FR-§8.1-049 | T-L0-CC-011 | L0 | CC | Covered |
| FR-§8.1-050 | T-L0-CT-010 | L0 | CT | Covered |
| FR-§8.1-051 | T-L0-CC-012 | L0 | CC | Covered |
| FR-§8.1-052 | T-L0-UX-014 | L0 | UX | Covered |
| FR-§8.1-053 | T-L0-SEC-022 | L0 | SEC | Covered |
| FR-§8.1-054 | T-L0-UT-039 | L0 | UT | Covered |
| FR-§8.1-055 | T-L0-CT-011 | L0 | CT | Covered |
| FR-§8.2-001 | T-L0-UX-015 | L0 | UX | Covered |
| FR-§8.2-002 | T-L0-CC-013 | L0 | CC | Covered |
| FR-§8.2-003 | T-L0-IT-024 | L0 | IT | Covered |
| FR-§8.2-004 | T-L0-UT-040 | L0 | UT | Covered |
| FR-§8.2-005 | T-L0-UX-016 | L0 | UX | Covered |
| FR-§8.2-006 | T-L0-IT-025 | L0 | IT | Covered |
| FR-§8.2-044 | T-L0-CC-014 | L0 | CC | Covered |
| FR-§8.2-007 | T-L0-SEC-023 | L0 | SEC | Covered |
| FR-§8.2-008 | T-L0-CC-015 | L0 | CC | Covered |
| FR-§8.2-009 | T-L0-UX-017 | L0 | UX | Covered |
| FR-§8.2-010 | T-L0-UX-018 | L0 | UX | Covered |
| FR-§8.2-011 | T-L0-UT-041 | L0 | UT | Covered |
| FR-§8.2-012 | T-L0-UT-042 | L0 | UT | Covered |
| FR-§8.2-013 | T-L0-CC-016 | L0 | CC | Covered |
| FR-§8.2-014 | T-L0-UT-043 | L0 | UT | Covered |
| FR-§8.2-015 | T-L0-UX-019 | L0 | UX | Covered |
| FR-§8.2-016 | T-L0-UX-020 | L0 | UX | Covered |
| FR-§8.2-017 | T-L0-UX-021 | L0 | UX | Covered |
| FR-§8.2-018 | T-L0-IT-026 | L0 | IT | Covered |
| FR-§8.2-019 | T-L0-UT-044 | L0 | UT | Covered |
| FR-§8.2-020 | T-L0-UX-022 | L0 | UX | Covered |
| FR-§8.2-021 | T-L0-UT-045 | L0 | UT | Covered |
| FR-§8.2-022 | T-L0-UT-046 | L0 | UT | Covered |
| FR-§8.2-023 | T-L0-UT-047 | L0 | UT | Covered |
| FR-§8.2-024 | T-L0-UT-048 | L0 | UT | Covered |
| FR-§8.2-025 | T-L0-UT-049 | L0 | UT | Covered |
| FR-§8.2-026 | T-L0-UX-023 | L0 | UX | Covered |
| FR-§8.2-027 | T-L0-UT-050 | L0 | UT | Covered |
| FR-§8.2-028 | T-L0-UT-051 | L0 | UT | Covered |
| FR-§8.2-029 | T-L0-UT-052 | L0 | UT | Covered |
| FR-§8.2-030 | T-L0-UT-053 | L0 | UT | Covered |
| FR-§8.2-031 | T-L0-UT-054 | L0 | UT | Covered |
| FR-§8.2-032 | T-L0-UT-055 | L0 | UT | Covered |
| FR-§8.2-033 | T-L0-UT-056 | L0 | UT | Covered |
| FR-§8.2-034 | T-L0-UT-057 | L0 | UT | Covered |
| FR-§8.2-035 | T-L0-UT-058 | L0 | UT | Covered |
| FR-§8.2-036 | T-L0-UT-059 | L0 | UT | Covered |
| FR-§8.2-037 | T-L0-CC-017 | L0 | CC | Covered |
| FR-§8.2-038 | T-L0-UX-024 | L0 | UX | Covered |
| FR-§8.2-039 | T-L0-UT-060 | L0 | UT | Covered |
| FR-§8.2-040 | T-L0-UT-061 | L0 | UT | Covered |
| FR-§8.2-041 | T-L0-UT-062 | L0 | UT | Covered |
| FR-§8.2-042 | T-L0-UX-025 | L0 | UX | Covered |
| FR-§8.2-043 | T-L0-UT-063 | L0 | UT | Covered |
| FR-§8.3-001 | T-L0-UT-064 | L0 | UT | Covered |
| FR-§8.3-002 | T-L0-UT-065 | L0 | UT | Covered |
| FR-§8.3-003 | T-L0-UT-066 | L0 | UT | Covered |
| FR-§8.3-004 | T-L0-UX-026 | L0 | UX | Covered |
| FR-§8.3-005 | T-L0-UT-067 | L0 | UT | Covered |
| FR-§8.3-006 | T-L0-UT-068 | L0 | UT | Covered |
| FR-§8.3-007 | T-L0-UT-069 | L0 | UT | Covered |
| FR-§8.3-008 | T-L0-UT-070 | L0 | UT | Covered |
| FR-§8.3-009 | T-L0-UT-071 | L0 | UT | Covered |
| FR-§8.3-010 | T-L0-UT-072 | L0 | UT | Covered |
| FR-§8.3-011 | T-L0-UT-073 | L0 | UT | Covered |
| FR-§8.3-012 | T-L0-UX-027 | L0 | UX | Covered |
| FR-§8.3-013 | T-L0-UT-074 | L0 | UT | Covered |
| FR-§8.3-014 | T-L0-UT-075 | L0 | UT | Covered |
| FR-§8.3-015 | T-L0-UT-076 | L0 | UT | Covered |
| FR-§8.3-016 | T-L0-UT-077 | L0 | UT | Covered |
| FR-§8.3-017 | T-L0-UT-078 | L0 | UT | Covered |
| FR-§8.3-018 | T-L0-UX-028 | L0 | UX | Covered |
| FR-§8.3-019 | T-L0-UX-029 | L0 | UX | Covered |
| FR-§8.3-020 | T-L0-UT-079 | L0 | UT | Covered |
| FR-§8.3-021 | T-L0-CC-018 | L0 | CC | Covered |
| FR-§8.3-022 | T-L0-UT-080 | L0 | UT | Covered |
| FR-§8.3-023 | T-L0-UX-030 | L0 | UX | Covered |
| FR-§8.3-024 | T-L0-UT-081 | L0 | UT | Covered |
| FR-§8.3-025 | T-L0-CC-019 | L0 | CC | Covered |
| FR-§8.3-026 | T-L0-CT-012 | L0 | CT | Covered |
| FR-§8.3-027 | T-L0-UT-082 | L0 | UT | Covered |
| FR-§8.3-028 | T-L0-UT-083 | L0 | UT | Covered |
| FR-§8.3-029 | T-L0-IT-027 | L0 | IT | Covered |
| FR-§8.3-030 | T-L0-UT-084 | L0 | UT | Covered |
| FR-§8.3-031 | T-L0-UT-085 | L0 | UT | Covered |
| FR-§8.3-032 | T-L0-UT-086 | L0 | UT | Covered |
| FR-§8.3-033 | T-L0-UT-087 | L0 | UT | Covered |
| FR-§8.3-034 | T-L0-UX-031 | L0 | UX | Covered |
| FR-§8.3-035 | T-L0-UX-032 | L0 | UX | Covered |
| FR-§8.3-036 | T-L0-UX-033 | L0 | UX | Covered |
| FR-§8.3-037 | T-L0-UX-034 | L0 | UX | Covered |
| FR-§8.3-038 | T-L0-UT-088 | L0 | UT | Covered |
| FR-§8.3-039 | T-L0-UT-089 | L0 | UT | Covered |
| FR-§8.3-040 | T-L0-UT-090 | L0 | UT | Covered |
| FR-§8.3-041 | T-L0-UT-091 | L0 | UT | Covered |
| FR-§8.3-042 | T-L0-UT-092 | L0 | UT | Covered |
| FR-§8.3-043 | T-L0-UT-093 | L0 | UT | Covered |
| FR-§8.3-044 | T-L0-IT-028 | L0 | IT | Covered |
| FR-§8.3-045 | T-L0-UX-035 | L0 | UX | Covered |
| FR-§8.3-046 | T-L0-UT-094 | L0 | UT | Covered |
| FR-§8.3-047 | T-L0-UX-036 | L0 | UX | Covered |
| FR-§8.3-048 | T-L0-UT-095 | L0 | UT | Covered |
| FR-§8.3-049 | T-L0-UT-096 | L0 | UT | Covered |
| FR-§8.3-050 | T-L0-UT-097 | L0 | UT | Covered |
| FR-§8.4-001 | T-L4-UT-001 | L4 | UT | Covered |
| FR-§8.4-002 | T-L4-UT-002 | L4 | UT | Covered |
| FR-§8.4-003 | T-L4-UT-003 | L4 | UT | Covered |
| FR-§8.4-004 | T-L4-UT-004 | L4 | UT | Covered |
| FR-§8.4-005 | T-L4-UT-005 | L4 | UT | Covered |
| FR-§8.4-006 | T-L4-UT-006 | L4 | UT | Covered |
| FR-§8.4-007 | T-L4-UT-007 | L4 | UT | Covered |
| FR-§8.4-008 | T-L4-UT-008 | L4 | UT | Covered |
| FR-§8.4-009 | T-L4-UT-009 | L4 | UT | Covered |
| FR-§8.4-010 | T-L4-UT-010 | L4 | UT | Covered |
| FR-§8.4-011 | T-L4-UT-011 | L4 | UT | Covered |
| FR-§8.4-012 | T-L4-UT-012 | L4 | UT | Covered |
| FR-§8.4-013 | T-L4-UT-013 | L4 | UT | Covered |
| FR-§8.4-014 | T-L4-UT-014 | L4 | UT | Covered |
| FR-§8.4-015 | T-L4-UX-001 | L4 | UX | Covered |
| FR-§8.4-016 | T-L4-UT-015 | L4 | UT | Covered |
| FR-§8.4-017 | T-L4-SEC-001 | L4 | SEC | Covered |
| FR-§8.4-018 | T-L4-IT-001 | L4 | IT | Covered |
| FR-§8.4-019 | T-L4-UT-016 | L4 | UT | Covered |
| FR-§8.4-020 | T-L4-UT-017 | L4 | UT | Covered |
| FR-§8.4-021 | T-L4-UT-018 | L4 | UT | Covered |
| FR-§8.4-022 | T-L4-UT-019 | L4 | UT | Covered |
| FR-§8.4-023 | T-L4-UT-020 | L4 | UT | Covered |
| FR-§8.4-024 | T-L4-UT-021 | L4 | UT | Covered |
| FR-§8.4-025 | T-L4-UT-022 | L4 | UT | Covered |
| FR-§8.4-026 | T-L4-UT-023 | L4 | UT | Covered |
| FR-§8.4-027 | T-L4-UT-024 | L4 | UT | Covered |
| FR-§8.4-028 | T-L4-UT-025 | L4 | UT | Covered |
| FR-§8.4-029 | T-L4-UT-026 | L4 | UT | Covered |
| FR-§8.4-030 | T-L4-UT-027 | L4 | UT | Covered |
| FR-§8.4-031 | T-L4-UT-028 | L4 | UT | Covered |
| FR-§8.4-032 | T-L4-UT-029 | L4 | UT | Covered |
| FR-§8.4-033 | T-L4-UT-030, T-L4-UT-141 | L4 | UT | Covered |
| FR-§8.4-034 | T-L4-UX-002 | L4 | UX | Covered |
| FR-§8.4-035 | T-L4-UT-031, T-L4-UT-141 | L4 | UT | Covered |
| FR-§8.4-036 | T-L4-CC-001 | L4 | CC | Covered |
| FR-§8.4-037 | T-L4-UT-032 | L4 | UT | Covered |
| FR-§8.4-038 | T-L4-UT-033 | L4 | UT | Covered |
| FR-§8.4-039 | T-L4-UT-034, T-L4-UT-140 | L4 | UT | Covered |
| FR-§8.4-040 | T-L4-UT-035, T-L4-UT-140 | L4 | UT | Covered |
| FR-§8.4-041 | T-L4-UT-036, T-L4-UT-140 | L4 | UT | Covered |
| FR-§8.4-042 | T-L4-UT-037 | L4 | UT | Covered |
| FR-§8.4-043 | T-L4-UT-038 | L4 | UT | Covered |
| FR-§8.4-044 | T-L4-SEC-002 | L4 | SEC | Covered |
| FR-§8.4-045 | T-L4-SEC-003 | L4 | SEC | Covered |
| FR-§8.4-046 | T-L4-SEC-004 | L4 | SEC | Covered |
| FR-§8.4-047 | T-L4-UT-039, T-L4-UT-141 | L4 | UT | Covered |
| FR-§8.4-048 | T-L4-PERF-001, T-L4-UT-141 | L4 | PERF | Covered |
| FR-§8.4-049 | T-L4-UT-040 | L4 | UT | Covered |
| FR-§8.4-050 | T-L4-UT-041 | L4 | UT | Covered |
| FR-§8.4-051 | T-L4-PERF-002 | L4 | PERF | Covered |
| FR-§8.5-001 | T-L4-UT-042 | L4 | UT | Covered |
| FR-§8.5-002 | T-L4-UX-003 | L4 | UX | Covered |
| FR-§8.5-003 | T-L4-UT-043 | L4 | UT | Covered |
| FR-§8.5-004 | T-L4-UT-044 | L4 | UT | Covered |
| FR-§8.5-005 | T-L4-UT-045 | L4 | UT | Covered |
| FR-§8.5-006 | T-L4-UT-046 | L4 | UT | Covered |
| FR-§8.5-007 | T-L4-UT-047 | L4 | UT | Covered |
| FR-§8.5-008 | T-L4-UT-048 | L4 | UT | Covered |
| FR-§8.5-009 | T-L4-UT-049 | L4 | UT | Covered |
| FR-§8.5-010 | T-L4-UT-050 | L4 | UT | Covered |
| FR-§8.5-011 | T-L4-UT-051 | L4 | UT | Covered |
| FR-§8.5-012 | T-L4-UT-052 | L4 | UT | Covered |
| FR-§8.5-013 | T-L4-UT-053 | L4 | UT | Covered |
| FR-§8.5-014 | T-L4-SEC-005 | L4 | SEC | Covered |
| FR-§8.5-015 | T-L4-IT-002 | L4 | IT | Covered |
| FR-§8.6-001 | T-L6-UT-001 | L6 | UT | Covered |
| FR-§8.6-002 | T-L6-UT-002 | L6 | UT | Covered |
| FR-§8.6-003 | T-L6-UT-003 | L6 | UT | Covered |
| FR-§8.6-004 | T-L6-CC-001 | L6 | CC | Covered |
| FR-§8.6-005 | T-L6-UT-004 | L6 | UT | Covered |
| FR-§8.6-006 | T-L6-UT-005 | L6 | UT | Covered |
| FR-§8.6-007 | T-L6-UT-006 | L6 | UT | Covered |
| FR-§8.6-008 | T-L6-UT-007 | L6 | UT | Covered |
| FR-§8.6-009 | T-L6-CT-001 | L6 | CT | Covered |
| FR-§8.6-010 | T-L6-CT-002 | L6 | CT | Covered |
| FR-§8.6-011 | T-L6-UT-008 | L6 | UT | Covered |
| FR-§8.6-012 | T-L6-UX-001 | L6 | UX | Covered |
| FR-§8.6-013 | T-L6-UT-009 | L6 | UT | Covered |
| FR-§8.6-014 | T-L6-UX-002 | L6 | UX | Covered |
| FR-§8.6-015 | T-L6-CC-002, T-L6-IT-006 | L6 | CC | Covered |
| FR-§8.6-016 | T-L6-SEC-001 | L6 | SEC | Covered |
| FR-§8.6-017 | T-L6-SEC-002 | L6 | SEC | Covered |
| FR-§8.6-018 | T-L6-UT-010 | L6 | UT | Covered |
| FR-§8.6-019 | T-L6-UT-011 | L6 | UT | Covered |
| FR-§8.6-020 | T-L6-UT-012 | L6 | UT | Covered |
| FR-§8.6-021 | T-L6-UT-013 | L6 | UT | Covered |
| FR-§8.6-022 | T-L6-UX-003 | L6 | UX | Covered |
| FR-§8.6-023 | T-L6-CC-003 | L6 | CC | Covered |
| FR-§8.6-024 | T-L6-UT-014 | L6 | UT | Covered |
| FR-§8.6-025 | T-L6-UT-015 | L6 | UT | Covered |
| FR-§8.6-026 | T-L6-UT-016 | L6 | UT | Covered |
| FR-§8.6-027 | T-L6-CC-004 | L6 | CC | Covered |
| FR-§8.6-028 | T-L6-UX-004 | L6 | UX | Covered |
| FR-§8.6-029 | T-L6-UX-005 | L6 | UX | Covered |
| FR-§8.6-030 | T-L6-UT-017 | L6 | UT | Covered |
| FR-§8.6-031 | T-L6-UX-006 | L6 | UX | Covered |
| FR-§8.6-032 | T-L6-PERF-001, T-L6-IT-006 | L6 | PERF | Covered |
| FR-§8.6-033 | T-L6-SEC-003 | L6 | SEC | Covered |
| FR-§8.6-034 | T-L6-UT-018 | L6 | UT | Covered |
| FR-§8.6-035 | T-L6-UT-019 | L6 | UT | Covered |
| FR-§8.6-036 | T-L6-UT-020 | L6 | UT | Covered |
| FR-§9.1-001 | T-L2-UT-126 | L2 | UT | Covered |
| FR-§9.1-002 | T-L2-UT-127 | L2 | UT | Covered |
| FR-§9.1-003 | T-L2-UT-128 | L2 | UT | Covered |
| FR-§9.1-004 | T-L2-UT-129 | L2 | UT | Covered |
| FR-§9.1-005 | T-L2-UT-130 | L2 | UT | Covered |
| FR-§9.1-006 | T-L2-UT-131 | L2 | UT | Covered |
| FR-§9.1-007 | T-L2-UT-132 | L2 | UT | Covered |
| FR-§9.1-008 | T-L2-UT-133 | L2 | UT | Covered |
| FR-§9.1-009 | T-L2-CT-002 | L2 | CT | Covered |
| FR-§9.1-010 | T-L2-UT-134 | L2 | UT | Covered |
| FR-§9.1-011 | T-L2-SEC-008 | L2 | SEC | Covered |
| FR-§9.1-012 | T-L2-UX-042 | L2 | UX | Covered |
| FR-§9.1-013 | T-L2-UT-135 | L2 | UT | Covered |
| FR-§9.1-014 | T-L2-UT-136 | L2 | UT | Covered |
| FR-§9.1-015 | T-L2-UT-137 | L2 | UT | Covered |
| FR-§9.1-016 | T-L2-UT-138 | L2 | UT | Covered |
| FR-§9.1-017 | T-L2-UT-139 | L2 | UT | Covered |
| FR-§9.1-018 | T-L2-UT-140 | L2 | UT | Covered |
| FR-§9.1-019 | T-L2-UT-141 | L2 | UT | Covered |
| FR-§9.1-020 | T-L2-UX-043 | L2 | UX | Covered |
| FR-§9.1-021 | T-L2-UT-142 | L2 | UT | Covered |
| FR-§9.1-022 | T-L2-UX-044 | L2 | UX | Covered |
| FR-§9.1-023 | T-L2-UT-143 | L2 | UT | Covered |
| FR-§9.1-024 | T-L2-UT-144 | L2 | UT | Covered |
| FR-§9.1-025 | T-L2-UX-045 | L2 | UX | Covered |
| FR-§9.1-026 | T-L2-UT-145 | L2 | UT | Covered |
| FR-§9.1-027 | T-L2-SEC-009 | L2 | SEC | Covered |
| FR-§9.1-028 | T-L2-UT-146 | L2 | UT | Covered |
| FR-§9.1-029 | T-L2-UT-147 | L2 | UT | Covered |
| FR-§9.1-030 | T-L2-UT-148 | L2 | UT | Covered |
| FR-§9.1-031 | T-L2-UT-149 | L2 | UT | Covered |
| FR-§9.1-032 | T-L2-UT-150 | L2 | UT | Covered |
| FR-§9.1-033 | T-L2-UT-151 | L2 | UT | Covered |
| FR-§9.1-034 | T-L2-UT-152 | L2 | UT | Covered |
| FR-§9.1-035 | T-L2-UT-153 | L2 | UT | Covered |
| FR-§9.1-036 | T-L2-UT-154 | L2 | UT | Covered |
| FR-§9.1-037 | T-L2-UT-155 | L2 | UT | Covered |
| FR-§9.1-038 | T-L2-UT-156 | L2 | UT | Covered |
| FR-§9.1-039 | T-L2-SEC-010 | L2 | SEC | Covered |
| FR-§9.1-040 | T-L2-UT-157 | L2 | UT | Covered |
| FR-§9.1-041 | T-L2-UT-158 | L2 | UT | Covered |
| FR-§9.1-042 | T-L2-UT-159 | L2 | UT | Covered |
| FR-§9.1-043 | T-L2-IT-010 | L2 | IT | Covered |
| FR-§9.1-044 | T-L2-IT-011 | L2 | IT | Covered |
| FR-§9.1-045 | T-L2-UT-160 | L2 | UT | Covered |
| FR-§9.1-046 | T-L2-UT-161 | L2 | UT | Covered |
| FR-§9.1-047 | T-L2-UT-162 | L2 | UT | Covered |
| FR-§9.1-048 | T-L2-UX-046 | L2 | UX | Covered |
| FR-§9.1-049 | T-L2-IT-012 | L2 | IT | Covered |
| FR-§9.1-050 | T-L2-UT-163 | L2 | UT | Covered |
| FR-§9.1-051 | T-L2-UT-164 | L2 | UT | Covered |
| FR-§9.1-052 | T-L2-PERF-006 | L2 | PERF | Covered |
| FR-§9.1-053 | T-L2-UT-165 | L2 | UT | Covered |
| FR-§9.1-054 | T-L2-UT-166 | L2 | UT | Covered |
| FR-§9.1-055 | T-L2-IT-013 | L2 | IT | Covered |
| FR-§9.1-056 | T-L2-UT-167 | L2 | UT | Covered |
| FR-§9.1-057 | T-L2-UT-168 | L2 | UT | Covered |
| FR-§9.1-058 | T-L2-UT-169 | L2 | UT | Covered |
| FR-§9.1-059 | T-L2-UT-170 | L2 | UT | Covered |
| FR-§9.1-060 | T-L2-UT-171 | L2 | UT | Covered |
| FR-§9.1-061 | T-L2-UT-172 | L2 | UT | Covered |
| FR-§9.1-062 | T-L2-UT-173 | L2 | UT | Covered |
| FR-§9.1-063 | T-L2-UT-174 | L2 | UT | Covered |
| FR-§9.1-064 | T-L2-UT-175 | L2 | UT | Covered |
| FR-§9.1-065 | T-L2-UX-047 | L2 | UX | Covered |
| FR-§9.1-066 | T-L2-UT-176 | L2 | UT | Covered |
| FR-§9.1-067 | T-L2-UT-177 | L2 | UT | Covered |
| FR-§9.1-068 | T-L2-UT-178 | L2 | UT | Covered |
| FR-§9.1-069 | T-L2-UT-179 | L2 | UT | Covered |
| FR-§9.1-070 | T-L2-UT-180 | L2 | UT | Covered |
| FR-§9.1-071 | T-L2-UT-181 | L2 | UT | Covered |
| FR-§9.1-072 | T-L2-UT-182 | L2 | UT | Covered |
| FR-§9.1-073 | T-L2-UT-183 | L2 | UT | Covered |
| FR-§9.1-074 | T-L2-UT-184 | L2 | UT | Covered |
| FR-§9.1-075 | T-L2-UT-185 | L2 | UT | Covered |
| FR-§9.1-076 | T-L2-UT-186 | L2 | UT | Covered |
| FR-§9.1-077 | T-L2-UT-187 | L2 | UT | Covered |
| FR-§9.1-078 | T-L2-UT-188 | L2 | UT | Covered |
| FR-§9.2-001 | T-L2-UT-189 | L2 | UT | Covered |
| FR-§9.2-002 | T-L2-UT-190 | L2 | UT | Covered |
| FR-§9.2-003 | T-L2-UT-191 | L2 | UT | Covered |
| FR-§9.2-004 | T-L2-UT-192 | L2 | UT | Covered |
| FR-§9.2-005 | T-L2-UT-193 | L2 | UT | Covered |
| FR-§9.2-006 | T-L2-UT-194 | L2 | UT | Covered |
| FR-§9.2-007 | T-L2-UT-195 | L2 | UT | Covered |
| FR-§9.2-008 | T-L2-UX-048 | L2 | UX | Covered |
| FR-§9.2-009 | T-L2-UT-196 | L2 | UT | Covered |
| FR-§9.2-010 | T-L2-UT-197 | L2 | UT | Covered |
| FR-§9.2-011 | T-L2-UT-198 | L2 | UT | Covered |
| FR-§9.2-012 | T-L2-UX-049 | L2 | UX | Covered |
| FR-§9.2-013 | T-L2-UT-199 | L2 | UT | Covered |
| FR-§9.2-014 | T-L2-UT-200 | L2 | UT | Covered |
| FR-§9.2-015 | T-L2-UT-201 | L2 | UT | Covered |
| FR-§9.2-016 | T-L2-UT-202 | L2 | UT | Covered |
| FR-§9.2-017 | T-L2-UT-203 | L2 | UT | Covered |
| FR-§9.2-018 | T-L2-UT-204 | L2 | UT | Covered |
| FR-§9.2-019 | T-L2-UT-205 | L2 | UT | Covered |
| FR-§9.2-020 | T-L2-UT-206 | L2 | UT | Covered |
| FR-§9.2-021 | T-L2-UT-207 | L2 | UT | Covered |
| FR-§9.2-022 | T-L2-UT-208 | L2 | UT | Covered |
| FR-§9.2-023 | T-L2-UX-050 | L2 | UX | Covered |
| FR-§9.2-024 | T-L2-UT-209 | L2 | UT | Covered |
| FR-§9.2-025 | T-L2-UT-210 | L2 | UT | Covered |
| FR-§9.3-001 | T-L2-UT-211 | L2 | UT | Covered |
| FR-§9.3-002 | T-L2-UT-212 | L2 | UT | Covered |
| FR-§9.3-003 | T-L2-UT-213 | L2 | UT | Covered |
| FR-§9.3-004 | T-L2-UT-214 | L2 | UT | Covered |
| FR-§9.3-005 | T-L2-UT-215 | L2 | UT | Covered |
| FR-§9.3-006 | T-L2-UT-216 | L2 | UT | Covered |
| FR-§9.3-007 | T-L2-UT-217 | L2 | UT | Covered |
| FR-§9.3-008 | T-L2-UT-218 | L2 | UT | Covered |
| FR-§9.3-009 | T-L2-UX-051 | L2 | UX | Covered |
| FR-§9.3-010 | T-L2-UT-219 | L2 | UT | Covered |
| FR-§9.3-011 | T-L2-UT-220 | L2 | UT | Covered |
| FR-§9.3-012 | T-L2-UT-221 | L2 | UT | Covered |
| FR-§9.3-013 | T-L2-UT-222 | L2 | UT | Covered |
| FR-§9.3-014 | T-L2-UT-223 | L2 | UT | Covered |
| FR-§9.3-015 | T-L2-UT-224 | L2 | UT | Covered |
| FR-§9.3-016 | T-L2-UT-225 | L2 | UT | Covered |
| FR-§9.3-017 | T-L2-UT-226 | L2 | UT | Covered |
| FR-§9.3-018 | T-L2-UT-227 | L2 | UT | Covered |
| FR-§9.3-019 | T-L2-UX-052 | L2 | UX | Covered |
| FR-§9.3-020 | T-L2-UT-228 | L2 | UT | Covered |
| FR-§9.3-021 | T-L2-UT-229 | L2 | UT | Covered |
| FR-§9.3-022 | T-L2-UT-230 | L2 | UT | Covered |
| FR-§9.4-001 | T-L2-UT-231 | L2 | UT | Covered |
| FR-§9.4-002 | T-L2-UT-232 | L2 | UT | Covered |
| FR-§9.4-003 | T-L2-UT-233 | L2 | UT | Covered |
| FR-§9.4-004 | T-L2-CT-003 | L2 | CT | Covered |
| FR-§9.4-005 | T-L2-IT-014 | L2 | IT | Covered |
| FR-§9.4-006 | T-L2-UX-053 | L2 | UX | Covered |
| FR-§9.4-007 | T-L2-UT-234 | L2 | UT | Covered |
| FR-§9.5-001 | T-L2-UT-235 | L2 | UT | Covered |
| FR-§9.5-002 | T-L2-UT-236 | L2 | UT | Covered |
| FR-§9.5-003 | T-L2-UT-237 | L2 | UT | Covered |
| FR-§9.5-004 | T-L2-UT-238 | L2 | UT | Covered |
| FR-§9.5-005 | T-L2-CT-004 | L2 | CT | Covered |
| FR-§9.5-006 | T-L2-UT-239 | L2 | UT | Covered |
| FR-§9.5-007 | T-L2-IT-015 | L2 | IT | Covered |
| FR-§9.5-008 | T-L2-UT-240 | L2 | UT | Covered |
| FR-§9.5-009 | T-L2-UT-241 | L2 | UT | Covered |
| FR-§9.5-010 | T-L2-UX-054 | L2 | UX | Covered |
| FR-§9.5-011 | T-L2-UT-242 | L2 | UT | Covered |
| FR-§9.5-012 | T-L2-UT-243 | L2 | UT | Covered |
| FR-§9.5-013 | T-L2-SEC-011 | L2 | SEC | Covered |
| FR-§9.5-014 | T-L2-UT-244 | L2 | UT | Covered |
| FR-§9.5-015 | T-L2-UT-245 | L2 | UT | Covered |
| FR-§9.5-016 | T-L2-UT-246 | L2 | UT | Covered |
| FR-§9.5-017 | T-L2-UT-247 | L2 | UT | Covered |
| FR-§9.5-018 | T-L2-UT-248 | L2 | UT | Covered |
| FR-§9.5-019 | T-L2-UT-249 | L2 | UT | Covered |
| FR-§9.5-020 | T-L2-SEC-012 | L2 | SEC | Covered |
| FR-§9.5-021 | T-L2-UT-250 | L2 | UT | Covered |
| FR-§9.5-022 | T-L2-UT-251 | L2 | UT | Covered |
| FR-§9.5-023 | T-L2-UT-252 | L2 | UT | Covered |
| FR-§9.5-024 | T-L2-UT-253 | L2 | UT | Covered |
| FR-§9.5-025 | T-L2-UT-254 | L2 | UT | Covered |
| FR-§9.5-026 | T-L2-UT-255 | L2 | UT | Covered |
| FR-§9.5-027 | T-L2-UT-256 | L2 | UT | Covered |
| FR-§9.5-028 | T-L2-UT-257 | L2 | UT | Covered |
| FR-§9.5-029 | T-L2-UT-258 | L2 | UT | Covered |
| FR-§9.5-030 | T-L2-UT-259 | L2 | UT | Covered |
| FR-§9.5-031 | T-L2-UT-260 | L2 | UT | Covered |
| FR-§9.5-032 | T-L2-UT-261 | L2 | UT | Covered |
| FR-§9.5-033 | T-L2-UT-262 | L2 | UT | Covered |
| FR-§9.5-034 | T-L2-UT-263 | L2 | UT | Covered |
| FR-§9.5-035 | T-L2-UT-264 | L2 | UT | Covered |
| FR-§9.5-036 | T-L2-UX-055 | L2 | UX | Covered |
| FR-§9.6-001 | T-L2-UT-265 | L2 | UT | Covered |
| FR-§9.6-002 | T-L2-UX-056 | L2 | UX | Covered |
| FR-§9.6-003 | T-L2-UT-266 | L2 | UT | Covered |
| FR-§9.6-004 | T-L2-UT-267 | L2 | UT | Covered |
| FR-§9.6-005 | T-L2-UT-268 | L2 | UT | Covered |
| FR-§9.6-006 | T-L2-UT-269 | L2 | UT | Covered |
| FR-§9.6-007 | T-L2-UT-270 | L2 | UT | Covered |
| FR-§9.6-008 | T-L2-UT-271 | L2 | UT | Covered |
| FR-§9.6-009 | T-L2-UX-057 | L2 | UX | Covered |
| FR-§9.6-010 | T-L2-UX-058 | L2 | UX | Covered |
| FR-§9.6-011 | T-L2-UX-059 | L2 | UX | Covered |
| FR-§9.6-012 | T-L2-UX-060 | L2 | UX | Covered |
| FR-§9.6-013 | T-L2-UX-061 | L2 | UX | Covered |
| FR-§9.6-014 | T-L2-UT-272 | L2 | UT | Covered |
| FR-§9.6-015 | T-L2-UT-273 | L2 | UT | Covered |
| FR-§9.7-001 | T-L4-SEC-006 | L4 | SEC | Covered |
| FR-§9.7-002 | T-L4-UT-054 | L4 | UT | Covered |
| FR-§9.7-003 | T-L4-UX-004 | L4 | UX | Covered |
| FR-§9.7-004 | T-L4-UT-055 | L4 | UT | Covered |
| FR-§9.7-005 | T-L4-UT-056 | L4 | UT | Covered |
| FR-§9.7-006 | T-L4-UT-057 | L4 | UT | Covered |
| FR-§9.7-007 | T-L4-UT-058 | L4 | UT | Covered |
| FR-§9.7-008 | T-L4-UT-059 | L4 | UT | Covered |
| FR-§9.7-009 | T-L4-UT-060 | L4 | UT | Covered |
| FR-§9.7-010 | T-L4-UT-061 | L4 | UT | Covered |
| FR-§9.7-011 | T-L4-UT-062 | L4 | UT | Covered |
| FR-§9.7-012 | T-L4-UX-005 | L4 | UX | Covered |
| FR-§9.7-013 | T-L4-IT-003 | L4 | IT | Covered |
| FR-§9.7-014 | T-L4-UT-063 | L4 | UT | Covered |
| FR-§9.7-015 | T-L4-IT-004 | L4 | IT | Covered |
| FR-§9.7-016 | T-L4-UT-064 | L4 | UT | Covered |
| FR-§9.7-017 | T-L4-UT-065 | L4 | UT | Covered |
| FR-§9.7-018 | T-L4-UT-066 | L4 | UT | Covered |
| FR-§9.7-019 | T-L4-UT-067 | L4 | UT | Covered |
| FR-§9.7-020 | T-L4-UT-068 | L4 | UT | Covered |
| FR-§9.7-021 | T-L4-UT-069 | L4 | UT | Covered |
| FR-§9.7-022 | T-L4-PERF-003 | L4 | PERF | Covered |
| FR-§9.7-023 | T-L4-UT-070 | L4 | UT | Covered |
| FR-§9.7-024 | T-L4-UT-071 | L4 | UT | Covered |
| FR-§9.7-025 | T-L4-UT-072 | L4 | UT | Covered |
| FR-§9.7-026 | T-L4-UT-073 | L4 | UT | Covered |
| FR-§9.7-027 | T-L4-UT-074 | L4 | UT | Covered |
| FR-§9.7-028 | T-L4-UT-075 | L4 | UT | Covered |
| FR-§9.8-001 | T-L2-UT-274, T-CC-IT-012 | L2 | UT | Covered |
| FR-§9.8-002 | T-L2-UT-275, T-CC-IT-012 | L2 | UT | Covered |
| FR-§9.8-003 | T-L2-UT-276, T-CC-IT-012 | L2 | UT | Covered |
| FR-§9.8-004 | T-L2-UT-277, T-CC-IT-012 | L2 | UT | Covered |
| FR-§9.8-005 | T-L2-UT-278 | L2 | UT | Covered |
| FR-§9.8-006 | T-L2-UT-279 | L2 | UT | Covered |
| FR-§9.8-007 | T-L2-UT-280, T-L2-IT-905, T-L2-UX-901 | L2 | UT/IT/UX | Covered |
| FR-§9.8-008 | T-L2-UT-281 | L2 | UT | Covered |
| FR-§9.8-009 | T-L2-UT-282 | L2 | UT | Covered |
| FR-§9.8-010 | T-L2-UT-283 | L2 | UT | Covered |
| FR-§9.8-011 | T-L2-UT-284 | L2 | UT | Covered |
| FR-§9.8-012 | T-L2-UT-285 | L2 | UT | Covered |
| FR-§9.8-013 | T-L2-UT-286 | L2 | UT | Covered |
| FR-§9.8-014 | T-L2-UT-287 | L2 | UT | Covered |
| FR-§9.8-015 | T-L2-CC-008 | L2 | CC | Covered |
| FR-§9.8-016 | T-L2-UT-288 | L2 | UT | Covered |
| FR-§9.8-017 | T-L2-UT-289 | L2 | UT | Covered |
| FR-§9.8-018 | T-L2-UT-290 | L2 | UT | Covered |
| FR-§9.8-019 | T-L2-UT-291 | L2 | UT | Covered |
| FR-§9.8-020 | T-L2-UX-062 | L2 | UX | Covered |
| FR-§9.8-021 | T-L2-UX-063 | L2 | UX | Covered |
| FR-§9.8-022 | T-L2-UT-292 | L2 | UT | Covered |
| FR-§9.8-023 | T-L2-IT-016, T-CC-IT-013 | L2 | IT | Covered |
| FR-§9.8-024 | T-L2-SEC-013, T-CC-IT-013 | L2 | SEC | Covered |
| FR-§9.8-025 | T-L2-CC-009 | L2 | CC | Covered |
| FR-§9.8-026 | T-L2-UT-293, T-CC-CC-038 | L2 | UT | Covered |
| FR-§9.8-027 | T-L2-UT-294 | L2 | UT | Covered |
| FR-§9.8-028 | T-L2-SEC-014 | L2 | SEC | Covered |
| FR-§9.8-029 | T-L2-UX-064 | L2 | UX | Covered |
| FR-§9.8-030 | T-L2-UT-295 | L2 | UT | Covered |
| FR-§9.8-031 | T-L2-UT-296 | L2 | UT | Covered |
| FR-§9.8-032 | T-L2-UT-297, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089, T-L2-UX-090 | L2 | UT | Covered |
| FR-§9.8-033 | T-L2-UX-065, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089 | L2 | UX | Covered |
| FR-§9.8-034 | T-L2-UX-066, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089 | L2 | UX | Covered |
| FR-§9.8-035 | T-L2-UX-067, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089 | L2 | UX | Covered |
| FR-§9.8-036 | T-L2-UX-068, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089 | L2 | UX | Covered |
| FR-§9.8-037 | T-L2-UT-298 | L2 | UT | Covered |
| FR-§9.8-038 | T-L2-UT-299 | L2 | UT | Covered |
| FR-§9.8-039 | T-L2-UX-069 | L2 | UX | Covered |
| FR-§9.8-040 | T-L2-UT-300 | L2 | UT | Covered |
| FR-§9.8-041 | T-L2-UX-070 | L2 | UX | Covered |
| FR-§9.8-042 | T-L2-UX-071 | L2 | UX | Covered |
| FR-§9.8-043 | T-L2-UT-301 | L2 | UT | Covered |
| FR-§9.8-044 | T-L2-UT-302 | L2 | UT | Covered |
| FR-§9.8-045 | T-L2-UT-303 | L2 | UT | Covered |
| FR-§9.8-046 | T-L2-IT-017 | L2 | IT | Covered |
| FR-§9.8-047 | T-L2-IT-018 | L2 | IT | Covered |
| FR-§9.8-048 | T-L2-UT-304 | L2 | UT | Covered |
| FR-§9.8-049 | T-L2-PERF-007 | L2 | PERF | Covered |
| FR-§9.8-050 | T-L2-CC-010 | L2 | CC | Covered |
| FR-§9.8-051 | T-L2-UT-305 | L2 | UT | Covered |
| FR-§9.8-052 | T-L2-UX-072 | L2 | UX | Covered |
| FR-§9.8-053 | T-L2-UX-073 | L2 | UX | Covered |
| FR-§9.8-054 | T-L2-CC-011 | L2 | CC | Covered |
| FR-§9.8-055 | T-L2-UT-306 | L2 | UT | Covered |
| FR-§9.8-056 | T-L2-UT-307 | L2 | UT | Covered |
| FR-§9.8-057 | T-L2-UT-308 | L2 | UT | Covered |
| FR-§9.8-058 | T-L2-UT-309 | L2 | UT | Covered |
| FR-§9.8-059 | T-L2-CC-012 | L2 | CC | Covered |
| FR-§9.8-060 | T-L2-SEC-015 | L2 | SEC | Covered |
| FR-§9.8-061 | T-L2-UT-310 | L2 | UT | Covered |
| FR-§9.8-062 | T-L2-CT-005 | L2 | CT | Covered |
| FR-§9.8-063 | T-L2-UT-311 | L2 | UT | Covered |
| FR-§9.8-064 | T-L2-CC-013 | L2 | CC | Covered |
| FR-§9.8-065 | T-L2-UX-074 | L2 | UX | Covered |
| FR-§9.8-066 | T-L2-SEC-016, T-L2-CC-032, T-L2-CC-047 | L2 | SEC | Covered |
| FR-§9.8-067 | T-L2-SEC-017, T-L2-CC-033, T-L2-CC-047 | L2 | SEC | Covered |
| FR-§9.8-068 | T-L2-CC-014, T-L2-CC-034, T-L2-CC-047 | L2 | CC | Covered |
| FR-§9.8-069 | T-L2-CT-006, T-L2-CC-035, T-L2-CC-047 | L2 | CT | Covered |
| FR-§9.8-070 | T-L2-UT-312, T-L2-CC-036, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-071 | T-L2-UT-313, T-L2-CC-037, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-072 | T-L2-UT-314, T-L2-CC-038, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-073 | T-L2-UT-315, T-L2-CC-039, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-074 | T-L2-UT-316, T-L2-CC-040, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-075 | T-L2-UT-317, T-L2-CC-041, T-L2-CC-047 | L2 | UT | Covered |
| FR-§9.8-076 | T-L2-CC-015, T-L2-CC-042, T-L2-CC-047 | L2 | CC | Covered |
| FR-§9.8-077 | T-L2-IT-019, T-L2-CC-043, T-L2-CC-047 | L2 | IT | Covered |
| FR-§9.8-078 | T-L2-SEC-018, T-L2-CC-044, T-L2-CC-047 | L2 | SEC | Covered |
| FR-§9.8-079 | T-L2-SEC-019, T-L2-CC-045, T-L2-CC-047 | L2 | SEC | Covered |
| FR-§9.8-080 | T-L2-CC-016, T-L2-CC-046, T-L2-CC-047 | L2 | CC | Covered |
| FR-§9.9-001 | T-L6-UT-021 | L6 | UT | Covered |
| FR-§9.9-002 | T-L6-UT-022 | L6 | UT | Covered |
| FR-§9.9-003 | T-L6-UT-023 | L6 | UT | Covered |
| FR-§9.9-004 | T-L6-UT-024 | L6 | UT | Covered |
| FR-§9.9-005 | T-L6-UT-025 | L6 | UT | Covered |
| FR-§9.9-006 | T-L6-UT-026 | L6 | UT | Covered |
| FR-§9.9-007 | T-L6-UT-027 | L6 | UT | Covered |
| FR-§9.9-008 | T-L6-UX-007 | L6 | UX | Covered |
| FR-§9.9-009 | T-L6-UX-008 | L6 | UX | Covered |
| FR-§9.9-010 | T-L6-UT-028 | L6 | UT | Covered |
| FR-§9.9-011 | T-L6-CC-005 | L6 | CC | Covered |
| FR-§9.9-012 | T-L6-UX-009 | L6 | UX | Covered |
| FR-§9.9-013 | T-L6-CC-006 | L6 | CC | Covered |
| FR-§9.9-014 | T-L6-UX-010 | L6 | UX | Covered |
| FR-§9.9-015 | T-L6-UT-029 | L6 | UT | Covered |
| FR-§9.9-016 | T-L6-UX-011 | L6 | UX | Covered |
| FR-§9.9-017 | T-L6-SEC-004 | L6 | SEC | Covered |
| FR-§9.9-018 | T-L6-SEC-005 | L6 | SEC | Covered |
| FR-§9.9-019 | T-L6-UX-012 | L6 | UX | Covered |
| FR-§9.9-020 | T-L6-CT-003 | L6 | CT | Covered |
| FR-§9.9-021 | T-L6-UT-030 | L6 | UT | Covered |
| FR-§9.9-022 | T-L6-SEC-006 | L6 | SEC | Covered |
| FR-§9.9-023 | T-L6-PERF-002 | L6 | PERF | Covered |
| FR-§9.9-024 | T-L6-UX-013 | L6 | UX | Covered |
| FR-§9.9-025 | T-L6-UX-014 | L6 | UX | Covered |
| FR-§9.9-026 | T-L6-UX-015 | L6 | UX | Covered |
| FR-§9.9-027 | T-L6-UT-031 | L6 | UT | Covered |
| FR-§9.9-028 | T-L6-UT-032 | L6 | UT | Covered |
| FR-§9.9-029 | T-L6-UT-033 | L6 | UT | Covered |
| FR-§9.9-030 | T-L6-UX-016 | L6 | UX | Covered |
| FR-§9.9-031 | T-L6-UT-034 | L6 | UT | Covered |
| FR-§10.0-001 | T-L3A-PERF-002 | L3A | PERF | Covered |
| FR-§10.0-002 | T-L3A-UX-002 | L3A | UX | Covered |
| FR-§10.0-003 | T-L3A-UT-009 | L3A | UT | Covered |
| FR-§10.0-004 | T-L3A-E2E-001 | L3A | E2E | Covered |
| FR-§10.0-005 | T-L3A-SEC-001 | L3A | SEC | Covered |
| FR-§10.0-006 | T-L3A-PERF-003 | L3A | PERF | Covered |
| FR-§10.0-007 | T-L3A-UT-010 | L3A | UT | Covered |
| FR-§10.0-008 | T-L3A-IT-003, T-L3A-IT-042, T-L3A-IT-043, T-L3A-IT-044, T-L3A-IT-045, T-L3A-IT-046, T-L3A-IT-047, T-L3A-IT-048, T-L3B-IT-029, T-L3B-IT-030, T-L3B-IT-031, T-L3B-IT-032, T-L3B-IT-033, T-L3B-IT-034, T-L3B-IT-035, T-L3B-IT-036, T-L3B-IT-037, T-L3A-IT-049, T-L3A-IT-050, T-L3A-IT-051, T-L3A-IT-052, T-L3A-IT-053, T-L3A-IT-054, T-L3A-IT-055, T-L3A-IT-056, T-L3A-IT-057, T-L3A-IT-058, T-L3A-IT-059, T-L3A-IT-060, T-L3A-IT-061, T-L3A-IT-062, T-L3A-IT-063, T-L3A-IT-064, T-L3A-IT-065, T-L3A-IT-066, T-L3A-IT-067, T-L3A-IT-068, T-L3A-IT-069 | L3A | IT | Covered |
| FR-§10.1-001 | T-L3A-IT-004 | L3A | IT | Covered |
| FR-§10.1-002 | T-L3A-SEC-002 | L3A | SEC | Covered |
| FR-§10.1-003 | T-L3A-UX-003 | L3A | UX | Covered |
| FR-§10.1-004 | T-L3A-SEC-003 | L3A | SEC | Covered |
| FR-§10.1-005 | T-L3A-UX-004 | L3A | UX | Covered |
| FR-§10.1-006 | T-L3A-IT-005 | L3A | IT | Covered |
| FR-§10.1-007 | T-L3A-CC-001 | L3A | CC | Covered |
| FR-§10.1-008 | T-L3A-IT-006 | L3A | IT | Covered |
| FR-§10.1-009 | T-L3A-IT-007 | L3A | IT | Covered |
| FR-§10.1-010 | T-L3A-IT-008 | L3A | IT | Covered |
| FR-§10.1-011 | T-L3A-UX-005 | L3A | UX | Covered |
| FR-§10.1-012 | T-L3A-UT-011 | L3A | UT | Covered |
| FR-§10.1-013 | T-L3A-UT-012 | L3A | UT | Covered |
| FR-§10.1-014 | T-L3A-CC-002 | L3A | CC | Covered |
| FR-§10.1-015 | T-L3A-UT-013 | L3A | UT | Covered |
| FR-§10.1-016 | T-L3A-IT-009 | L3A | IT | Covered |
| FR-§10.1-017 | T-L3A-UX-006 | L3A | UX | Covered |
| FR-§10.1-018 | T-L3A-UX-007 | L3A | UX | Covered |
| FR-§10.1-019 | T-L3A-UT-014 | L3A | UT | Covered |
| FR-§10.1-020 | T-L3A-UX-008 | L3A | UX | Covered |
| FR-§10.1-021 | T-L3A-UX-009 | L3A | UX | Covered |
| FR-§10.1-022 | T-L3A-UX-010 | L3A | UX | Covered |
| FR-§10.1-023 | T-L3A-SEC-004 | L3A | SEC | Covered |
| FR-§10.1-024 | T-L3A-UX-011 | L3A | UX | Covered |
| FR-§10.1-025 | T-L3A-UX-012 | L3A | UX | Covered |
| FR-§10.1-026 | T-L3A-SEC-005 | L3A | SEC | Covered |
| FR-§10.1-027 | T-L3A-PERF-004 | L3A | PERF | Covered |
| FR-§10.1-028 | T-L3A-IT-010 | L3A | IT | Covered |
| FR-§10.1-029 | T-L3A-UT-015 | L3A | UT | Covered |
| FR-§10.1-030 | T-L3A-CC-003 | L3A | CC | Covered |
| FR-§10.1-031 | T-L3A-SEC-006 | L3A | SEC | Covered |
| FR-§10.1-032 | T-L3A-SEC-007 | L3A | SEC | Covered |
| FR-§10.1-033 | T-L3A-SEC-008 | L3A | SEC | Covered |
| FR-§10.1-034 | T-L3A-SEC-009 | L3A | SEC | Covered |
| FR-§10.1-035 | T-L3A-CC-004 | L3A | CC | Covered |
| FR-§10.2-001 | T-L3A-SEC-010 | L3A | SEC | Covered |
| FR-§10.2-002 | T-L3A-PERF-005 | L3A | PERF | Covered |
| FR-§10.2-003 | T-L3A-PERF-006 | L3A | PERF | Covered |
| FR-§10.2-004 | T-L3A-PERF-007 | L3A | PERF | Covered |
| FR-§10.2-005 | T-L3A-IT-011 | L3A | IT | Covered |
| FR-§10.2-006 | T-L3A-UT-016 | L3A | UT | Covered |
| FR-§10.3-001 | T-L3B-CC-005 | L3B | CC | Covered |
| FR-§10.3-002 | T-L3B-IT-004 | L3B | IT | Covered |
| FR-§10.3-003 | T-L3B-CC-006 | L3B | CC | Covered |
| FR-§10.3-004 | T-L3B-PERF-003 | L3B | PERF | Covered |
| FR-§10.3-005 | T-L3B-PERF-004 | L3B | PERF | Covered |
| FR-§10.3-006 | T-L3B-IT-005 | L3B | IT | Covered |
| FR-§10.3-007 | T-L3B-PERF-005 | L3B | PERF | Covered |
| FR-§10.3-008 | T-L3B-IT-006 | L3B | IT | Covered |
| FR-§10.3-009 | T-L3B-CT-004 | L3B | CT | Covered |
| FR-§10.3-010 | T-L3B-IT-007 | L3B | IT | Covered |
| FR-§10.3-011 | T-L3B-UX-003 | L3B | UX | Covered |
| FR-§10.3-012 | T-L3B-UX-004 | L3B | UX | Covered |
| FR-§10.3-013 | T-L3B-CT-005, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044, T-L3B-E2E-004 | L3B | CT | Covered |
| FR-§10.3-014 | T-L3B-PERF-006, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | PERF | Covered |
| FR-§10.3-015 | T-L3B-IT-008, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | IT | Covered |
| FR-§10.3-016 | T-L3B-UX-005, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | UX | Covered |
| FR-§10.3-017 | T-L3B-UT-002, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | UT | Covered |
| FR-§10.3-018 | T-L3B-UT-003, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | UT | Covered |
| FR-§10.3-019 | T-L3B-UX-006, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | UX | Covered |
| FR-§10.3-020 | T-L3B-UX-007 | L3B | UX | Covered |
| FR-§10.3-021 | T-L3B-UX-008 | L3B | UX | Covered |
| FR-§10.3-022 | T-L3B-UT-004 | L3B | UT | Covered |
| FR-§10.3-023 | T-L3B-UT-005 | L3B | UT | Covered |
| FR-§10.3-024 | T-L3B-UX-009 | L3B | UX | Covered |
| FR-§10.4-001 | T-L3A-UX-013 | L3A | UX | Covered |
| FR-§10.4-002 | T-L3A-UT-017 | L3A | UT | Covered |
| FR-§10.4-003 | T-L3A-UX-014 | L3A | UX | Covered |
| FR-§10.4-004 | T-L3A-PERF-008 | L3A | PERF | Covered |
| FR-§10.4-005 | T-L3A-PERF-009 | L3A | PERF | Covered |
| FR-§10.4-006 | T-L3A-PERF-010 | L3A | PERF | Covered |
| FR-§10.4-007 | T-L3A-IT-012 | L3A | IT | Covered |
| FR-§10.4-008 | T-L3A-PERF-011 | L3A | PERF | Covered |
| FR-§10.4-009 | T-L3A-UT-018 | L3A | UT | Covered |
| FR-§10.4-010 | T-L3A-UT-019 | L3A | UT | Covered |
| FR-§10.4-011 | T-L3A-IT-013 | L3A | IT | Covered |
| FR-§10.4-012 | T-L3A-UX-015 | L3A | UX | Covered |
| FR-§10.4-013 | T-L3A-UT-020 | L3A | UT | Covered |
| FR-§10.4-014 | T-L3A-UT-021 | L3A | UT | Covered |
| FR-§10.4-015 | T-L3A-UT-022 | L3A | UT | Covered |
| FR-§10.4-016 | T-L3A-UT-023 | L3A | UT | Covered |
| FR-§10.4-017 | T-L3A-UT-024 | L3A | UT | Covered |
| FR-§10.4-018 | T-L3A-UT-025 | L3A | UT | Covered |
| FR-§10.4-019 | T-L3A-UX-016 | L3A | UX | Covered |
| FR-§10.4-020 | T-L3A-UT-026 | L3A | UT | Covered |
| FR-§10.4-021 | T-L3A-UT-027 | L3A | UT | Covered |
| FR-§10.4-022 | T-L3A-UT-028 | L3A | UT | Covered |
| FR-§10.4-023 | T-L3A-UT-029 | L3A | UT | Covered |
| FR-§10.4-024 | T-L3A-UT-030 | L3A | UT | Covered |
| FR-§10.4-025 | T-L3A-UT-031 | L3A | UT | Covered |
| FR-§10.4-026 | T-L3A-UT-032 | L3A | UT | Covered |
| FR-§10.4-027 | T-L3A-UT-033 | L3A | UT | Covered |
| FR-§10.4-028 | T-L3A-UT-034 | L3A | UT | Covered |
| FR-§10.4-029 | T-L3A-UT-035 | L3A | UT | Covered |
| FR-§10.4-030 | T-L3A-PERF-012 | L3A | PERF | Covered |
| FR-§10.4-031 | T-L3A-UT-036 | L3A | UT | Covered |
| FR-§10.4-032 | T-L3A-UT-037 | L3A | UT | Covered |
| FR-§10.4-033 | T-L3A-IT-014 | L3A | IT | Covered |
| FR-§10.4-034 | T-L3A-CT-001 | L3A | CT | Covered |
| FR-§10.4-035 | T-L3A-UX-017 | L3A | UX | Covered |
| FR-§10.4-036 | T-L3A-UT-038 | L3A | UT | Covered |
| FR-§10.5-001 | T-L3A-UT-039 | L3A | UT | Covered |
| FR-§10.5-002 | T-L3A-UT-040 | L3A | UT | Covered |
| FR-§10.5-003 | T-L3A-UT-041 | L3A | UT | Covered |
| FR-§10.5-004 | T-L3A-UT-042 | L3A | UT | Covered |
| FR-§10.5-005 | T-L3A-UT-043 | L3A | UT | Covered |
| FR-§10.5-006 | T-L3A-UT-044 | L3A | UT | Covered |
| FR-§10.5-007 | T-L3A-UT-045 | L3A | UT | Covered |
| FR-§10.5-008 | T-L3A-UT-046 | L3A | UT | Covered |
| FR-§10.5-009 | T-L3A-UT-047 | L3A | UT | Covered |
| FR-§10.5-010 | T-L3A-UX-018 | L3A | UX | Covered |
| FR-§10.5-011 | T-L3A-UX-019 | L3A | UX | Covered |
| FR-§10.5-012 | T-L3A-UT-048 | L3A | UT | Covered |
| FR-§10.5-013 | T-L3A-UT-049 | L3A | UT | Covered |
| FR-§10.5-014 | T-L3A-UT-050 | L3A | UT | Covered |
| FR-§10.5-015 | T-L3A-UT-051 | L3A | UT | Covered |
| FR-§10.5-016 | T-L3A-UT-052 | L3A | UT | Covered |
| FR-§10.5-017 | T-L3A-UT-053 | L3A | UT | Covered |
| FR-§10.5-018 | T-L3A-UT-054 | L3A | UT | Covered |
| FR-§10.5-019 | T-L3A-UT-055 | L3A | UT | Covered |
| FR-§10.5-020 | T-L3A-UT-056 | L3A | UT | Covered |
| FR-§10.6-001 | T-L9-IT-001 | L9 | IT | Covered |
| FR-§10.6-002 | T-L9-UT-001 | L9 | UT | Covered |
| FR-§10.6-003 | T-L9-UT-002 | L9 | UT | Covered |
| FR-§10.6-004 | T-L9-UX-001 | L9 | UX | Covered |
| FR-§10.6-005 | T-L9-UT-003 | L9 | UT | Covered |
| FR-§10.6-006 | T-L9-UT-004 | L9 | UT | Covered |
| FR-§10.6-007 | T-L9-UT-005 | L9 | UT | Covered |
| FR-§10.6-008 | T-L9-UT-006 | L9 | UT | Covered |
| FR-§10.6-009 | T-L9-UT-007 | L9 | UT | Covered |
| FR-§10.6-010 | T-L9-UT-008 | L9 | UT | Covered |
| FR-§10.6-011 | T-L9-UT-009 | L9 | UT | Covered |
| FR-§10.6-012 | T-L9-UT-010 | L9 | UT | Covered |
| FR-§10.6-013 | T-L9-UT-011 | L9 | UT | Covered |
| FR-§10.6-014 | T-L9-UT-012 | L9 | UT | Covered |
| FR-§10.6-015 | T-L9-UT-013 | L9 | UT | Covered |
| FR-§10.6-016 | T-L9-UT-014 | L9 | UT | Covered |
| FR-§10.6-017 | T-L9-UT-015 | L9 | UT | Covered |
| FR-§10.6-018 | T-L9-UT-016 | L9 | UT | Covered |
| FR-§10.6-019 | T-L9-UT-017 | L9 | UT | Covered |
| FR-§10.6-020 | T-L9-UT-018 | L9 | UT | Covered |
| FR-§10.6-021 | T-L9-UT-019 | L9 | UT | Covered |
| FR-§10.6-022 | T-L9-UT-020 | L9 | UT | Covered |
| FR-§10.6-023 | T-L9-UT-021 | L9 | UT | Covered |
| FR-§10.6-024 | T-L9-UT-022 | L9 | UT | Covered |
| FR-§10.6-025 | T-L9-UT-023 | L9 | UT | Covered |
| FR-§10.6-026 | T-L9-UT-024 | L9 | UT | Covered |
| FR-§10.6-027 | T-L9-UT-025 | L9 | UT | Covered |
| FR-§10.6-028 | T-L9-UT-026 | L9 | UT | Covered |
| FR-§10.6-029 | T-L9-UT-027 | L9 | UT | Covered |
| FR-§10.6-030 | T-L9-IT-002 | L9 | IT | Covered |
| FR-§10.6-031 | T-L9-UT-028 | L9 | UT | Covered |
| FR-§10.6-032 | T-L9-UT-029 | L9 | UT | Covered |
| FR-§10.6-033 | T-L9-UT-030 | L9 | UT | Covered |
| FR-§10.6-034 | T-L9-UT-031 | L9 | UT | Covered |
| FR-§10.6-035 | T-L9-UT-032 | L9 | UT | Covered |
| FR-§10.6-036 | T-L9-UT-033 | L9 | UT | Covered |
| FR-§10.6-037 | T-L9-UT-034 | L9 | UT | Covered |
| FR-§10.6-038 | T-L9-UT-035 | L9 | UT | Covered |
| FR-§10.6-039 | T-L9-UT-036 | L9 | UT | Covered |
| FR-§10.6-040 | T-L9-UT-037 | L9 | UT | Covered |
| FR-§10.6-041 | T-L9-UT-038 | L9 | UT | Covered |
| FR-§10.6-042 | T-L9-UT-039 | L9 | UT | Covered |
| FR-§10.6-043 | T-L9-UX-002 | L9 | UX | Covered |
| FR-§10.6-044 | T-L9-UT-040 | L9 | UT | Covered |
| FR-§10.6-045 | T-L9-UX-003 | L9 | UX | Covered |
| FR-§10.6-046 | T-L9-UX-004 | L9 | UX | Covered |
| FR-§10.6-047 | T-L9-UX-005 | L9 | UX | Covered |
| FR-§10.6-048 | T-L9-UX-006 | L9 | UX | Covered |
| FR-§11.1-001 | T-L1-UT-012 | L1 | UT | Covered |
| FR-§11.1-002 | T-L1-UX-008 | L1 | UX | Covered |
| FR-§11.1-003 | T-L1-IT-001 | L1 | IT | Covered |
| FR-§11.1-004 | T-L1-IT-002 | L1 | IT | Covered |
| FR-§11.1-005 | T-L1-CC-005 | L1 | CC | Covered |
| FR-§11.1-006 | T-L1-UX-009 | L1 | UX | Covered |
| FR-§11.1-007 | T-L1-UT-013 | L1 | UT | Covered |
| FR-§11.1-008 | T-L1-UT-014 | L1 | UT | Covered |
| FR-§11.1-009 | T-L1-IT-003 | L1 | IT | Covered |
| FR-§11.1-010 | T-L1-UT-015 | L1 | UT | Covered |
| FR-§11.1-011 | T-L1-UX-010 | L1 | UX | Covered |
| FR-§11.1-012 | T-L1-UT-016 | L1 | UT | Covered |
| FR-§11.1-013 | T-L1-UT-017 | L1 | UT | Covered |
| FR-§11.2-001 | T-L1-UT-018 | L1 | UT | Covered |
| FR-§11.2-002 | T-L1-UX-011 | L1 | UX | Covered |
| FR-§11.2-003 | T-L1-SEC-005 | L1 | SEC | Covered |
| FR-§11.2-004 | T-L1-UT-019 | L1 | UT | Covered |
| FR-§11.2-005 | T-L1-SEC-006 | L1 | SEC | Covered |
| FR-§11.2-006 | T-L1-UT-020 | L1 | UT | Covered |
| FR-§11.2-007 | T-L1-UT-021 | L1 | UT | Covered |
| FR-§11.2-008 | T-L1-UT-022 | L1 | UT | Covered |
| FR-§11.2-009 | T-L1-UT-023 | L1 | UT | Covered |
| FR-§11.2-010 | T-L1-UT-024 | L1 | UT | Covered |
| FR-§11.2-011 | T-L1-UT-025 | L1 | UT | Covered |
| FR-§11.2-012 | T-L1-UT-026 | L1 | UT | Covered |
| FR-§11.2-013 | T-L1-UX-012 | L1 | UX | Covered |
| FR-§11.2-014 | T-L1-UT-027 | L1 | UT | Covered |
| FR-§11.2-015 | T-L1-UT-028 | L1 | UT | Covered |
| FR-§11.2-016 | T-L1-UT-029 | L1 | UT | Covered |
| FR-§11.2-017 | T-L1-UT-030 | L1 | UT | Covered |
| FR-§11.2-018 | T-L1-UT-031 | L1 | UT | Covered |
| FR-§11.2-019 | T-L1-UT-032 | L1 | UT | Covered |
| FR-§11.2-020 | T-L1-UT-033 | L1 | UT | Covered |
| FR-§11.2-021 | T-L1-UT-034 | L1 | UT | Covered |
| FR-§11.2-022 | T-L1-UT-035 | L1 | UT | Covered |
| FR-§11.2-023 | T-L1-PERF-002 | L1 | PERF | Covered |
| FR-§11.2-024 | T-L1-UT-036 | L1 | UT | Covered |
| FR-§11.2-025 | T-L1-UT-037 | L1 | UT | Covered |
| FR-§11.2-026 | T-L1-UX-013 | L1 | UX | Covered |
| FR-§11.2-027 | T-L1-UT-038 | L1 | UT | Covered |
| FR-§11.2-028 | T-L1-UT-039 | L1 | UT | Covered |
| FR-§11.2-029 | T-L1-UT-040 | L1 | UT | Covered |
| FR-§11.2-030 | T-L1-UT-041 | L1 | UT | Covered |
| FR-§11.2-031 | T-L1-UT-042 | L1 | UT | Covered |
| FR-§11.2-032 | T-L1-UT-043 | L1 | UT | Covered |
| FR-§11.2-033 | T-L1-UT-044 | L1 | UT | Covered |
| FR-§11.2-034 | T-L1-UT-045 | L1 | UT | Covered |
| FR-§11.3-001 | T-L1-UT-046 | L1 | UT | Covered |
| FR-§11.3-002 | T-L1-UT-047 | L1 | UT | Covered |
| FR-§11.3-003 | T-L1-UT-048 | L1 | UT | Covered |
| FR-§11.3-004 | T-L1-IT-004 | L1 | IT | Covered |
| FR-§11.3-005 | T-L1-UT-049 | L1 | UT | Covered |
| FR-§11.3-006 | T-L1-UT-050 | L1 | UT | Covered |
| FR-§11.3-007 | T-L1-UT-051 | L1 | UT | Covered |
| FR-§11.3-008 | T-L1-UT-052 | L1 | UT | Covered |
| FR-§11.3-009 | T-L1-UT-053 | L1 | UT | Covered |
| FR-§11.3-010 | T-L1-UT-054 | L1 | UT | Covered |
| FR-§11.3-011 | T-L1-UT-055 | L1 | UT | Covered |
| FR-§11.3-012 | T-L1-UT-056 | L1 | UT | Covered |
| FR-§11.3-013 | T-L1-UT-057 | L1 | UT | Covered |
| FR-§11.3-014 | T-L1-SEC-007 | L1 | SEC | Covered |
| FR-§11.3-015 | T-L1-UX-014 | L1 | UX | Covered |
| FR-§11.3-016 | T-L1-UT-058 | L1 | UT | Covered |
| FR-§11.3-017 | T-L1-UT-059 | L1 | UT | Covered |
| FR-§11.3-018 | T-L1-SEC-008 | L1 | SEC | Covered |
| FR-§11.3-019 | T-L1-UT-060 | L1 | UT | Covered |
| FR-§11.3-020 | T-L1-UT-061 | L1 | UT | Covered |
| FR-§11.3-021 | T-L1-UT-062 | L1 | UT | Covered |
| FR-§11.3-022 | T-L1-IT-005 | L1 | IT | Covered |
| FR-§11.3-023 | T-L1-UT-063 | L1 | UT | Covered |
| FR-§11.3-024 | T-L1-UX-015 | L1 | UX | Covered |
| FR-§11.3-025 | T-L1-UT-064 | L1 | UT | Covered |
| FR-§11.3-026 | T-L1-UT-065 | L1 | UT | Covered |
| FR-§11.3-027 | T-L1-UT-066 | L1 | UT | Covered |
| FR-§11.3-028 | T-L1-UT-067 | L1 | UT | Covered |
| FR-§12.1-001 | T-L0-UX-037 | L0 | UX | Covered |
| FR-§12.1-002 | T-L0-UT-098 | L0 | UT | Covered |
| FR-§12.1-003 | T-L0-SEC-024 | L0 | SEC | Covered |
| FR-§12.1-004 | T-L0-UX-038 | L0 | UX | Covered |
| FR-§12.1-005 | T-L0-SEC-025 | L0 | SEC | Covered |
| FR-§12.1-006 | T-L0-UT-099 | L0 | UT | Covered |
| FR-§12.1-007 | T-L0-UX-039 | L0 | UX | Covered |
| FR-§12.1-008 | T-L0-UT-100 | L0 | UT | Covered |
| FR-§12.1-009 | T-L0-UT-101 | L0 | UT | Covered |
| FR-§12.1-010 | T-L0-PERF-003 | L0 | PERF | Covered |
| FR-§12.2-001 | T-L2.5-UX-001 | L2.5 | UX | Covered |
| FR-§12.2-002 | T-L2.5-CC-001 | L2.5 | CC | Covered |
| FR-§12.2-003 | T-L2.5-IT-001 | L2.5 | IT | Covered |
| FR-§12.2-004 | T-L2.5-UX-002 | L2.5 | UX | Covered |
| FR-§12.2-005 | T-L2.5-UT-001 | L2.5 | UT | Covered |
| FR-§12.2-006 | T-L2.5-UT-002 | L2.5 | UT | Covered |
| FR-§12.2-007 | T-L2.5-UT-003 | L2.5 | UT | Covered |
| FR-§12.2-008 | T-L2.5-IT-002 | L2.5 | IT | Covered |
| FR-§12.2-009 | T-L2.5-UX-003 | L2.5 | UX | Covered |
| FR-§12.2-010 | T-L2.5-UX-004 | L2.5 | UX | Covered |
| FR-§12.2-011 | T-L2.5-UT-004 | L2.5 | UT | Covered |
| FR-§12.2-012 | T-L2.5-UX-005 | L2.5 | UX | Covered |
| FR-§12.2-013 | T-L2.5-CC-002 | L2.5 | CC | Covered |
| FR-§12.2-014 | T-L2.5-UX-006 | L2.5 | UX | Covered |
| FR-§12.2-015 | T-L2.5-CC-003 | L2.5 | CC | Covered |
| FR-§12.2-016 | T-L2.5-IT-003 | L2.5 | IT | Covered |
| FR-§12.2-017 | T-L2.5-UT-005 | L2.5 | UT | Covered |
| FR-§12.2-018 | T-L2.5-IT-004 | L2.5 | IT | Covered |
| FR-§12.2-019 | T-L2.5-CC-004 | L2.5 | CC | Covered |
| FR-§12.2-020 | T-L2.5-IT-005 | L2.5 | IT | Covered |
| FR-§12.2-021 | T-L2.5-UT-006 | L2.5 | UT | Covered |
| FR-§12.2-022 | T-L2.5-UT-007 | L2.5 | UT | Covered |
| FR-§12.2-023 | T-L2.5-UT-008 | L2.5 | UT | Covered |
| FR-§12.2-024 | T-L2.5-UX-007 | L2.5 | UX | Covered |
| FR-§12.2-025 | T-L2.5-UT-009 | L2.5 | UT | Covered |
| FR-§12.2-026 | T-L2.5-UT-010 | L2.5 | UT | Covered |
| FR-§12.2-027 | T-L2.5-UT-011 | L2.5 | UT | Covered |
| FR-§12.2-028 | T-L2.5-PERF-001 | L2.5 | PERF | Covered |
| FR-§12.2-029 | T-L2.5-UX-008 | L2.5 | UX | Covered |
| FR-§12.2-030 | T-L2.5-UT-012 | L2.5 | UT | Covered |
| FR-§12.2-031 | T-L2.5-UX-009 | L2.5 | UX | Covered |
| FR-§12.2-032 | T-L2.5-UX-010 | L2.5 | UX | Covered |
| FR-§12.2-033 | T-L2.5-UX-011 | L2.5 | UX | Covered |
| FR-§12.2-034 | T-L2.5-UT-013 | L2.5 | UT | Covered |
| FR-§12.2-035 | T-L2.5-PERF-002 | L2.5 | PERF | Covered |
| FR-§12.2-036 | T-L2.5-UX-012 | L2.5 | UX | Covered |
| FR-§12.2-037 | T-L2.5-UX-013 | L2.5 | UX | Covered |
| FR-§12.3-001 | T-L4-UT-076 | L4 | UT | Covered |
| FR-§12.3-002 | T-L4-UX-006 | L4 | UX | Covered |
| FR-§12.3-003 | T-L4-UX-007 | L4 | UX | Covered |
| FR-§12.3-004 | T-L4-UT-077 | L4 | UT | Covered |
| FR-§12.3-005 | T-L4-UT-078 | L4 | UT | Covered |
| FR-§12.3-006 | T-L4-UT-079 | L4 | UT | Covered |
| FR-§12.3-007 | T-L4-UT-080 | L4 | UT | Covered |
| FR-§12.3-008 | T-L4-UT-081 | L4 | UT | Covered |
| FR-§12.3-009 | T-L4-UX-008 | L4 | UX | Covered |
| FR-§12.3-010 | T-L4-UT-082 | L4 | UT | Covered |
| FR-§12.3-011 | T-L4-UX-009 | L4 | UX | Covered |
| FR-§12.3-012 | T-L4-UX-010 | L4 | UX | Covered |
| FR-§12.3-013 | T-L4-UX-011 | L4 | UX | Covered |
| FR-§12.3-014 | T-L4-UT-083 | L4 | UT | Covered |
| FR-§12.3-015 | T-L4-UT-084 | L4 | UT | Covered |
| FR-§12.3-016 | T-L4-UT-085 | L4 | UT | Covered |
| FR-§12.3-017 | T-L4-UT-086 | L4 | UT | Covered |
| FR-§12.3-018 | T-L4-UT-087 | L4 | UT | Covered |
| FR-§12.3-019 | T-L4-UT-088 | L4 | UT | Covered |
| FR-§12.3-020 | T-L4-UT-089 | L4 | UT | Covered |
| FR-§12.3-021 | T-L4-UT-090 | L4 | UT | Covered |
| FR-§12.3-022 | T-L4-UX-012 | L4 | UX | Covered |
| FR-§12.3-023 | T-L4-UT-091 | L4 | UT | Covered |
| FR-§12.3-024 | T-L4-IT-005 | L4 | IT | Covered |
| FR-§12.3-025 | T-L4-IT-006 | L4 | IT | Covered |
| FR-§12.3-026 | T-L4-IT-007 | L4 | IT | Covered |
| FR-§12.3-027 | T-L4-UT-092 | L4 | UT | Covered |
| FR-§12.3-028 | T-L4-UT-093 | L4 | UT | Covered |
| FR-§12.3-029 | T-L4-UX-013 | L4 | UX | Covered |
| FR-§12.3-030 | T-L4-UX-014 | L4 | UX | Covered |
| FR-§12.3-031 | T-L4-UX-015 | L4 | UX | Covered |
| FR-§12.3-032 | T-L4-UT-094 | L4 | UT | Covered |
| FR-§12.3-033 | T-L4-UX-016 | L4 | UX | Covered |
| FR-§12.4-001 | T-L0-UT-102, T-L2-UX-090 | L0 | UT | Covered |
| FR-§12.4-002 | T-L0-UT-103 | L0 | UT | Covered |
| FR-§12.4-003 | T-L0-UX-040 | L0 | UX | Covered |
| FR-§12.4-004 | T-L0-UT-104 | L0 | UT | Covered |
| FR-§12.4-005 | T-L0-UT-105 | L0 | UT | Covered |
| FR-§12.4-006 | T-L0-UT-106 | L0 | UT | Covered |
| FR-§12.4-007 | T-L0-UT-107 | L0 | UT | Covered |
| FR-§12.4-008 | T-L0-UT-108 | L0 | UT | Covered |
| FR-§12.4-009 | T-L0-UT-109 | L0 | UT | Covered |
| FR-§12.4-010 | T-L0-UT-110 | L0 | UT | Covered |
| FR-§12.4-011 | T-L0-IT-029 | L0 | IT | Covered |
| FR-§12.4-012 | T-L0-UT-111 | L0 | UT | Covered |
| FR-§12.4-013 | T-L0-UX-041 | L0 | UX | Covered |
| FR-§12.4-014 | T-L0-UT-112 | L0 | UT | Covered |
| FR-§12.4-015 | T-L0-UT-113 | L0 | UT | Covered |
| FR-§12.4-016 | T-L0-UX-042 | L0 | UX | Covered |
| FR-§12.4-017 | T-L0-UT-114 | L0 | UT | Covered |
| FR-§12.4-018 | T-L0-SEC-026 | L0 | SEC | Covered |
| FR-§12.4-019 | T-L0-UX-043 | L0 | UX | Covered |
| FR-§12.4-020 | T-L0-UX-044 | L0 | UX | Covered |
| FR-§12.4-021 | T-L0-UX-045 | L0 | UX | Covered |
| FR-§12.4-022 | T-L0-UT-115 | L0 | UT | Covered |
| FR-§12.4-023 | T-L0-IT-030 | L0 | IT | Covered |
| FR-§12.4-024 | T-L0-UT-116 | L0 | UT | Covered |
| FR-§12.4-025 | T-L0-UX-046 | L0 | UX | Covered |
| FR-§12.4-026 | T-L0-UT-117 | L0 | UT | Covered |
| FR-§12.4-027 | T-L0-UT-118 | L0 | UT | Covered |
| FR-§12.4-028 | T-L0-CC-020 | L0 | CC | Covered |
| FR-§12.5-001 | T-L3A-IT-015 | L3A | IT | Covered |
| FR-§12.5-002 | T-L3A-UT-057 | L3A | UT | Covered |
| FR-§12.5-003 | T-L3A-UX-020 | L3A | UX | Covered |
| FR-§12.5-004 | T-L3A-UX-021 | L3A | UX | Covered |
| FR-§12.5-005 | T-L3A-UX-022 | L3A | UX | Covered |
| FR-§12.5-006 | T-L3A-UT-058 | L3A | UT | Covered |
| FR-§12.5-007 | T-L3A-UX-023 | L3A | UX | Covered |
| FR-§12.5-008 | T-L3A-IT-016 | L3A | IT | Covered |
| FR-§12.5-009 | T-L3A-IT-017 | L3A | IT | Covered |
| FR-§12.5-010 | T-L3A-IT-018 | L3A | IT | Covered |
| FR-§12.5-011 | T-L3A-UT-059 | L3A | UT | Covered |
| FR-§12.5-012 | T-L3A-IT-019 | L3A | IT | Covered |
| FR-§12.5-013 | T-L3A-IT-020 | L3A | IT | Covered |
| FR-§12.5-014 | T-L3A-IT-021 | L3A | IT | Covered |
| FR-§12.5-015 | T-L3A-UT-060 | L3A | UT | Covered |
| FR-§12.5-016 | T-L3A-IT-022 | L3A | IT | Covered |
| FR-§12.5-017 | T-L3A-UT-061 | L3A | UT | Covered |
| FR-§12.5-018 | T-L3A-UX-024 | L3A | UX | Covered |
| FR-§12.5-019 | T-L3A-UT-062 | L3A | UT | Covered |
| FR-§12.5-020 | T-L3A-UT-063 | L3A | UT | Covered |
| FR-§12.5-021 | T-L3A-UT-064 | L3A | UT | Covered |
| FR-§12.5-022 | T-L3A-UT-065 | L3A | UT | Covered |
| FR-§12.5-023 | T-L3A-CT-002 | L3A | CT | Covered |
| FR-§12.5-024 | T-L3A-UT-066 | L3A | UT | Covered |
| FR-§12.5-025 | T-L3A-UT-067 | L3A | UT | Covered |
| FR-§12.5-026 | T-L3A-UT-068 | L3A | UT | Covered |
| FR-§12.5-027 | T-L3A-UT-069 | L3A | UT | Covered |
| FR-§12.5-028 | T-L3A-UT-070 | L3A | UT | Covered |
| FR-§12.5-029 | T-L3A-UT-071 | L3A | UT | Covered |
| FR-§12.5-030 | T-L3A-UT-072 | L3A | UT | Covered |
| FR-§12.5-031 | T-L3A-UT-073 | L3A | UT | Covered |
| FR-§12.5-032 | T-L3A-SEC-011 | L3A | SEC | Covered |
| FR-§12.5-033 | T-L3A-UT-074 | L3A | UT | Covered |
| FR-§12.5-034 | T-L3A-SEC-012 | L3A | SEC | Covered |
| FR-§12.5-035 | T-L3A-SEC-013 | L3A | SEC | Covered |
| FR-§12.5-036 | T-L3A-UX-025 | L3A | UX | Covered |
| FR-§12.5-037 | T-L3A-UX-026 | L3A | UX | Covered |
| FR-§12.5-038 | T-L3A-SEC-014 | L3A | SEC | Covered |
| FR-§12.5-039 | T-L3A-UT-075 | L3A | UT | Covered |
| FR-§12.5-040 | T-L3A-UT-076 | L3A | UT | Covered |
| FR-§12.5-041 | T-L3A-UX-027 | L3A | UX | Covered |
| FR-§12.5-042 | T-L3A-UX-028 | L3A | UX | Covered |
| FR-§12.5-043 | T-L3A-UT-077 | L3A | UT | Covered |
| FR-§12.5-044 | T-L3A-IT-023 | L3A | IT | Covered |
| FR-§12.5-045 | T-L3A-SEC-015 | L3A | SEC | Covered |
| FR-§12.6-001 | T-L4-UT-095 | L4 | UT | Covered |
| FR-§12.6-002 | T-L4-UT-096 | L4 | UT | Covered |
| FR-§12.6-003 | T-L4-UT-097 | L4 | UT | Covered |
| FR-§12.6-004 | T-L4-UT-098 | L4 | UT | Covered |
| FR-§12.6-005 | T-L4-UT-099 | L4 | UT | Covered |
| FR-§12.6-006 | T-L4-UT-100 | L4 | UT | Covered |
| FR-§12.6-007 | T-L4-UT-101 | L4 | UT | Covered |
| FR-§12.6-008 | T-L4-UT-102 | L4 | UT | Covered |
| FR-§12.6-009 | T-L4-UT-103 | L4 | UT | Covered |
| FR-§12.6-010 | T-L4-UT-104 | L4 | UT | Covered |
| FR-§12.6-011 | T-L4-UT-105 | L4 | UT | Covered |
| FR-§12.6-012 | T-L4-UT-106 | L4 | UT | Covered |
| FR-§12.6-013 | T-L4-UT-107 | L4 | UT | Covered |
| FR-§12.6-014 | T-L4-UT-108 | L4 | UT | Covered |
| FR-§12.6-015 | T-L4-UX-017 | L4 | UX | Covered |
| FR-§12.6-016 | T-L4-UT-109 | L4 | UT | Covered |
| FR-§12.6-017 | T-L4-UT-110 | L4 | UT | Covered |
| FR-§12.6-018 | T-L4-UT-111 | L4 | UT | Covered |
| FR-§12.6-019 | T-L4-UT-112 | L4 | UT | Covered |
| FR-§12.6-020 | T-L4-UT-113 | L4 | UT | Covered |
| FR-§12.6-021 | T-L4-UT-114 | L4 | UT | Covered |
| FR-§12.7-001 | T-L6-UX-017 | L6 | UX | Covered |
| FR-§12.7-002 | T-L6-UX-018 | L6 | UX | Covered |
| FR-§12.7-003 | T-L6-UT-035 | L6 | UT | Covered |
| FR-§12.7-004 | T-L6-UX-019 | L6 | UX | Covered |
| FR-§12.7-005 | T-L6-UT-036 | L6 | UT | Covered |
| FR-§12.7-006 | T-L6-UT-037 | L6 | UT | Covered |
| FR-§12.7-007 | T-L6-UT-038 | L6 | UT | Covered |
| FR-§12.7-008 | T-L6-UT-039 | L6 | UT | Covered |
| FR-§12.7-009 | T-L6-UT-040 | L6 | UT | Covered |
| FR-§12.7-010 | T-L6-UT-041 | L6 | UT | Covered |
| FR-§12.7-011 | T-L6-UT-042 | L6 | UT | Covered |
| FR-§12.7-012 | T-L6-UX-020 | L6 | UX | Covered |
| FR-§12.7-013 | T-L6-UT-043 | L6 | UT | Covered |
| FR-§12.7-014 | T-L6-UX-021 | L6 | UX | Covered |
| FR-§12.7-015 | T-L6-UX-022 | L6 | UX | Covered |
| FR-§12.7-016 | T-L6-UT-044 | L6 | UT | Covered |
| FR-§12.7-017 | T-L6-UT-045 | L6 | UT | Covered |
| FR-§12.7-018 | T-L6-UT-046 | L6 | UT | Covered |
| FR-§12.7-019 | T-L6-UT-047 | L6 | UT | Covered |
| FR-§12.7-020 | T-L6-UX-023 | L6 | UX | Covered |
| FR-§12.7-021 | T-L6-UT-048 | L6 | UT | Covered |
| FR-§12.7-022 | T-L6-CC-007 | L6 | CC | Covered |
| FR-§12.7-023 | T-L6-UT-049 | L6 | UT | Covered |
| FR-§12.7-024 | T-L6-IT-001 | L6 | IT | Covered |
| FR-§12.7-025 | T-L6-SEC-007 | L6 | SEC | Covered |
| FR-§12.7-026 | T-L6-UT-050 | L6 | UT | Covered |
| FR-§12.7-027 | T-L6-UT-051 | L6 | UT | Covered |
| FR-§12.7-028 | T-L6-UT-052 | L6 | UT | Covered |
| FR-§12.7-029 | T-L6-UT-053 | L6 | UT | Covered |
| FR-§12.7-030 | T-L6-UT-054 | L6 | UT | Covered |
| FR-§12.8-001 | T-CC-SEC-013 | CC | SEC | Covered |
| FR-§12.8-002 | T-CC-CC-013 | CC | CC | Covered |
| FR-§12.8-003 | T-CC-CC-014 | CC | CC | Covered |
| FR-§12.8-004 | T-CC-SEC-014 | CC | SEC | Covered |
| FR-§12.8-005 | T-CC-SEC-015 | CC | SEC | Covered |
| FR-§12.8-006 | T-CC-SEC-016 | CC | SEC | Covered |
| FR-§12.8-007 | T-CC-CC-015 | CC | CC | Covered |
| FR-§12.8-008 | T-CC-SEC-017 | CC | SEC | Covered |
| FR-§12.8-009 | T-CC-UT-016 | CC | UT | Covered |
| FR-§12.8-010 | T-CC-SEC-018 | CC | SEC | Covered |
| FR-§12.8-011 | T-CC-CC-016 | CC | CC | Covered |
| FR-§12.8-012 | T-CC-SEC-019 | CC | SEC | Covered |
| FR-§13.0-001 | T-L3B-UX-010 | L3B | UX | Covered |
| FR-§13.0-002 | T-L3B-IT-009 | L3B | IT | Covered |
| FR-§13.0-003 | T-L3B-CT-006 | L3B | CT | Covered |
| FR-§13.0-004 | T-L3B-PERF-007 | L3B | PERF | Covered |
| FR-§13.1-001 | T-L3B-UX-011 | L3B | UX | Covered |
| FR-§13.1-002 | T-L3B-IT-010 | L3B | IT | Covered |
| FR-§13.1-003 | T-L3B-PERF-008 | L3B | PERF | Covered |
| FR-§13.1-004 | T-L3B-SEC-002 | L3B | SEC | Covered |
| FR-§13.1-005 | T-L3B-SEC-003 | L3B | SEC | Covered |
| FR-§13.2-001 | T-L3B-UT-006 | L3B | UT | Covered |
| FR-§13.2-002 | T-L3B-IT-011 | L3B | IT | Covered |
| FR-§13.2-003 | T-L3B-IT-012 | L3B | IT | Covered |
| FR-§13.2-004 | T-L3B-UX-012 | L3B | UX | Covered |
| FR-§13.2-005 | T-L3B-UT-007 | L3B | UT | Covered |
| FR-§13.2-006 | T-L3B-PERF-009 | L3B | PERF | Covered |
| FR-§13.2-007 | T-L3B-PERF-010 | L3B | PERF | Covered |
| FR-§13.2-008 | T-L3B-PERF-011 | L3B | PERF | Covered |
| FR-§13.2-009 | T-L3B-UT-008 | L3B | UT | Covered |
| FR-§13.2-010 | T-L3B-IT-013 | L3B | IT | Covered |
| FR-§13.2-011 | T-L3B-UT-009 | L3B | UT | Covered |
| FR-§13.2-012 | T-L3B-UT-010 | L3B | UT | Covered |
| FR-§13.2-013 | T-L3B-UT-011 | L3B | UT | Covered |
| FR-§13.2-014 | T-L3B-UX-013 | L3B | UX | Covered |
| FR-§13.2-015 | T-L3B-UT-012 | L3B | UT | Covered |
| FR-§13.2-016 | T-L3B-SEC-004 | L3B | SEC | Covered |
| FR-§13.2-017 | T-L3B-CC-007 | L3B | CC | Covered |
| FR-§13.2-018 | T-L3B-IT-014 | L3B | IT | Covered |
| FR-§13.2-019 | T-L3B-SEC-005 | L3B | SEC | Covered |
| FR-§13.2-020 | T-L3B-IT-015 | L3B | IT | Covered |
| FR-§13.2-021 | T-L3B-UX-014 | L3B | UX | Covered |
| FR-§13.2-022 | T-L3B-UX-015 | L3B | UX | Covered |
| FR-§13.2-023 | T-L3B-UX-016 | L3B | UX | Covered |
| FR-§13.2-024 | T-L3B-CC-008 | L3B | CC | Covered |
| FR-§13.2-025 | T-L3B-SEC-006 | L3B | SEC | Covered |
| FR-§13.2-026 | T-L3B-IT-016, T-L3B-IT-038 | L3B | IT | Covered |
| FR-§13.2-027 | T-L3B-UX-017, T-L3B-IT-038 | L3B | UX | Covered |
| FR-§13.2-028 | T-L3B-UT-013, T-L3B-IT-038 | L3B | UT | Covered |
| FR-§13.2-029 | T-L3B-UT-014, T-L3B-IT-038 | L3B | UT | Covered |
| FR-§13.2-030 | T-L3B-UX-018, T-L3B-IT-038 | L3B | UX | Covered |
| FR-§13.3-001 | T-L8-UT-009 | L8 | UT | Covered |
| FR-§13.3-002 | T-L8-UT-010 | L8 | UT | Covered |
| FR-§13.3-003 | T-L8-SEC-003 | L8 | SEC | Covered |
| FR-§13.3-004 | T-L8-UT-011 | L8 | UT | Covered |
| FR-§13.3-005 | T-L8-UT-012 | L8 | UT | Covered |
| FR-§13.3-006 | T-L8-UT-013 | L8 | UT | Covered |
| FR-§13.3-007 | T-L8-CC-005 | L8 | CC | Covered |
| FR-§13.3-008 | T-L8-PERF-001 | L8 | PERF | Covered |
| FR-§13.3-009 | T-L8-CC-006 | L8 | CC | Covered |
| FR-§13.3-010 | T-L8-CC-007 | L8 | CC | Covered |
| FR-§13.3-011 | T-L8-CC-008 | L8 | CC | Covered |
| FR-§13.3-012 | T-L8-CC-009 | L8 | CC | Covered |
| FR-§13.3-013 | T-L8-CC-010 | L8 | CC | Covered |
| FR-§13.3-014 | T-L8-UT-014 | L8 | UT | Covered |
| FR-§13.3-015 | T-L8-CC-011 | L8 | CC | Covered |
| FR-§13.3-016 | T-L8-PERF-002 | L8 | PERF | Covered |
| FR-§13.3-017 | T-L8-PERF-003 | L8 | PERF | Covered |
| FR-§13.3-018 | T-L8-UT-015 | L8 | UT | Covered |
| FR-§13.3-019 | T-L8-SEC-004 | L8 | SEC | Covered |
| FR-§13.4-001 | T-L8-PERF-004 | L8 | PERF | Covered |
| FR-§13.4-002 | T-L8-CC-012 | L8 | CC | Covered |
| FR-§13.4-003 | T-L8-CC-013 | L8 | CC | Covered |
| FR-§13.4-004 | T-L8-IT-003 | L8 | IT | Covered |
| FR-§13.4-005 | T-L8-IT-004 | L8 | IT | Covered |
| FR-§13.4-006 | T-L8-SEC-005 | L8 | SEC | Covered |
| FR-§13.4-007 | T-L8-UX-001 | L8 | UX | Covered |
| FR-§13.4-008 | T-L8-IT-005 | L8 | IT | Covered |
| FR-§14.1-001 | T-L0-UT-119 | L0 | UT | Covered |
| FR-§14.1-002 | T-L0-UT-120 | L0 | UT | Covered |
| FR-§14.1-003 | T-L0-CC-021 | L0 | CC | Covered |
| FR-§14.1-004 | T-L0-CT-013 | L0 | CT | Covered |
| FR-§14.1-005 | T-L0-UX-047 | L0 | UX | Covered |
| FR-§14.1-006 | T-L0-UT-121 | L0 | UT | Covered |
| FR-§14.1-007 | T-L0-UT-122 | L0 | UT | Covered |
| FR-§14.1-008 | T-L0-IT-031 | L0 | IT | Covered |
| FR-§14.1-009 | T-L0-IT-032 | L0 | IT | Covered |
| FR-§14.1-010 | T-L0-IT-033 | L0 | IT | Covered |
| FR-§14.1-011 | T-L0-IT-034 | L0 | IT | Covered |
| FR-§14.1-012 | T-L0-SEC-027 | L0 | SEC | Covered |
| FR-§14.1-013 | T-L0-UX-048 | L0 | UX | Covered |
| FR-§14.1-014 | T-L0-PERF-004 | L0 | PERF | Covered |
| FR-§14.1-015 | T-L0-UT-123 | L0 | UT | Covered |
| FR-§14.1-016 | T-L0-SEC-028 | L0 | SEC | Covered |
| FR-§14.1-017 | T-L0-SEC-029 | L0 | SEC | Covered |
| FR-§14.1-018 | T-L0-CC-022 | L0 | CC | Covered |
| FR-§14.1-019 | T-L0-SEC-030 | L0 | SEC | Covered |
| FR-§14.1-020 | T-L0-SEC-031 | L0 | SEC | Covered |
| FR-§14.1-021 | T-L0-SEC-032 | L0 | SEC | Covered |
| FR-§14.1-022 | T-L0-CC-023 | L0 | CC | Covered |
| FR-§14.1-023 | T-L0-IT-035 | L0 | IT | Covered |
| FR-§14.1-024 | T-L0-UX-049 | L0 | UX | Covered |
| FR-§14.1-025 | T-L0-IT-036 | L0 | IT | Covered |
| FR-§14.1-026 | T-L0-PERF-005 | L0 | PERF | Covered |
| FR-§14.2-001 | T-L1-UT-068 | L1 | UT | Covered |
| FR-§14.2-002 | T-L1-UT-069 | L1 | UT | Covered |
| FR-§14.2-003 | T-L1-UT-070 | L1 | UT | Covered |
| FR-§14.2-004 | T-L1-UT-071 | L1 | UT | Covered |
| FR-§14.2-005 | T-L1-UT-072 | L1 | UT | Covered |
| FR-§14.2-006 | T-L1-PERF-003 | L1 | PERF | Covered |
| FR-§14.2-007 | T-L1-CC-006 | L1 | CC | Covered |
| FR-§14.2-008 | T-L1-SEC-009 | L1 | SEC | Covered |
| FR-§14.3-001 | T-L2-UT-318 | L2 | UT | Covered |
| FR-§14.3-002 | T-L2-UT-319 | L2 | UT | Covered |
| FR-§14.3-003 | T-L2-UX-075 | L2 | UX | Covered |
| FR-§14.3-004 | T-L2-UT-320 | L2 | UT | Covered |
| FR-§14.3-005 | T-L2-UT-321 | L2 | UT | Covered |
| FR-§14.3-006 | T-L2-UT-322 | L2 | UT | Covered |
| FR-§14.3-007 | T-L2-UT-323 | L2 | UT | Covered |
| FR-§14.3-008 | T-L2-UT-324 | L2 | UT | Covered |
| FR-§14.3-009 | T-L2-UX-076 | L2 | UX | Covered |
| FR-§14.3-010 | T-L2-UT-325 | L2 | UT | Covered |
| FR-§14.3-011 | T-L2-UT-326 | L2 | UT | Covered |
| FR-§14.3-012 | T-L2-UT-327 | L2 | UT | Covered |
| FR-§14.3-013 | T-L2-UT-328 | L2 | UT | Covered |
| FR-§14.3-014 | T-L2-UT-329 | L2 | UT | Covered |
| FR-§14.3-015 | T-L2-CT-007 | L2 | CT | Covered |
| FR-§14.3-016 | T-L2-UT-330 | L2 | UT | Covered |
| FR-§14.3-017 | T-L2-CC-017 | L2 | CC | Covered |
| FR-§14.3-018 | T-L2-UT-331 | L2 | UT | Covered |
| FR-§14.3-019 | T-L2-UT-332 | L2 | UT | Covered |
| FR-§14.3-020 | T-L2-UT-333 | L2 | UT | Covered |
| FR-§14.3-021 | T-L2-IT-020 | L2 | IT | Covered |
| FR-§14.3-022 | T-L2-IT-021 | L2 | IT | Covered |
| FR-§14.3-023 | T-L2-UT-334 | L2 | UT | Covered |
| FR-§14.3-024 | T-L2-CT-008 | L2 | CT | Covered |
| FR-§14.3-025 | T-L2-CC-018, T-CC-CC-038 | L2 | CC | Covered |
| FR-§14.3-026 | T-L2-SEC-020 | L2 | SEC | Covered |
| FR-§14.4-001 | T-L3A-IT-024 | L3A | IT | Covered |
| FR-§14.4-002 | T-L3A-IT-025 | L3A | IT | Covered |
| FR-§14.4-003 | T-L3A-UX-029 | L3A | UX | Covered |
| FR-§14.4-004 | T-L3A-UT-078 | L3A | UT | Covered |
| FR-§14.4-005 | T-L3A-UT-079 | L3A | UT | Covered |
| FR-§14.4-006 | T-L3A-UT-080 | L3A | UT | Covered |
| FR-§14.4-007 | T-L3A-PERF-013 | L3A | PERF | Covered |
| FR-§14.4-008 | T-L3A-UX-030 | L3A | UX | Covered |
| FR-§14.4-009 | T-L3A-UX-031 | L3A | UX | Covered |
| FR-§14.4-010 | T-L3A-IT-026 | L3A | IT | Covered |
| FR-§14.4-011 | T-L3A-PERF-014 | L3A | PERF | Covered |
| FR-§14.4-012 | T-L3A-UT-081 | L3A | UT | Covered |
| FR-§14.4-013 | T-L3A-UT-082 | L3A | UT | Covered |
| FR-§14.4-014 | T-L3A-SEC-016 | L3A | SEC | Covered |
| FR-§14.4-015 | T-L3A-SEC-017 | L3A | SEC | Covered |
| FR-§14.4.1-001 | T-L3A-CT-003 | L3A | CT | Covered |
| FR-§14.4.1-002 | T-L3A-CC-005 | L3A | CC | Covered |
| FR-§14.4.1-003 | T-L3A-CT-004 | L3A | CT | Covered |
| FR-§14.4.1-004 | T-L3A-CT-005 | L3A | CT | Covered |
| FR-§14.4.1-005 | T-L3A-IT-027 | L3A | IT | Covered |
| FR-§14.4.1-006 | T-L3A-PERF-015 | L3A | PERF | Covered |
| FR-§14.4.1-007 | T-L3A-IT-028 | L3A | IT | Covered |
| FR-§14.4.1-008 | T-L3A-IT-029 | L3A | IT | Covered |
| FR-§14.4.1-009 | T-L3A-IT-030 | L3A | IT | Covered |
| FR-§14.4.1-010 | T-L3A-CT-006 | L3A | CT | Covered |
| FR-§14.4.1-011 | T-L3A-CC-006 | L3A | CC | Covered |
| FR-§14.4.1-012 | T-L3A-SEC-018 | L3A | SEC | Covered |
| FR-§14.4.1-013 | T-L3A-CT-007, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3A | CT | Covered |
| FR-§14.4.1-014 | T-L3A-SEC-019 | L3A | SEC | Covered |
| FR-§14.4.1-015 | T-L3A-IT-031 | L3A | IT | Covered |
| FR-§14.4.1-016 | T-L3A-CC-007 | L3A | CC | Covered |
| FR-§14.4.1-017 | T-L3A-SEC-020 | L3A | SEC | Covered |
| FR-§14.4.1-018 | T-L3A-UX-032 | L3A | UX | Covered |
| FR-§14.4.1-019 | T-L3A-CT-008 | L3A | CT | Covered |
| FR-§14.4.1-020 | T-L3A-CT-009 | L3A | CT | Covered |
| FR-§14.4.1-021 | T-L3A-CT-010 | L3A | CT | Covered |
| FR-§14.4.1-022 | T-L3A-CT-011 | L3A | CT | Covered |
| FR-§14.4.1-023 | T-L3A-SEC-021 | L3A | SEC | Covered |
| FR-§14.4.1-024 | T-L3A-CT-012 | L3A | CT | Covered |
| FR-§14.4.1-025 | T-L3A-SEC-022 | L3A | SEC | Covered |
| FR-§14.4.2-001 | T-L3A-IT-032 | L3A | IT | Covered |
| FR-§14.4.2-002 | T-L3A-CT-013 | L3A | CT | Covered |
| FR-§14.4.2-003 | T-L3A-SEC-023 | L3A | SEC | Covered |
| FR-§14.4.2-004 | T-L3A-UT-083 | L3A | UT | Covered |
| FR-§14.4.2-005 | T-L3A-UT-084 | L3A | UT | Covered |
| FR-§14.4.2-006 | T-L3A-CT-014 | L3A | CT | Covered |
| FR-§14.4.2-007 | T-L3A-CC-008 | L3A | CC | Covered |
| FR-§14.4.2-008 | T-L3A-UX-033 | L3A | UX | Covered |
| FR-§14.4.2-009 | T-L3A-UX-034 | L3A | UX | Covered |
| FR-§14.4.2-010 | T-L3A-CC-009 | L3A | CC | Covered |
| FR-§14.4.2-011 | T-L3A-UX-035 | L3A | UX | Covered |
| FR-§14.4.2-012 | T-L3A-UT-085 | L3A | UT | Covered |
| FR-§14.4.2-013 | T-L3A-UT-086 | L3A | UT | Covered |
| FR-§14.4.2-014 | T-L3A-UT-087 | L3A | UT | Covered |
| FR-§14.4.2-015 | T-L3A-UT-088 | L3A | UT | Covered |
| FR-§14.4.2-016 | T-L3A-IT-033 | L3A | IT | Covered |
| FR-§14.4.2-017 | T-L3A-UT-089 | L3A | UT | Covered |
| FR-§14.4.2-018 | T-L3A-UT-090 | L3A | UT | Covered |
| FR-§14.4.2-019 | T-L3A-UX-036 | L3A | UX | Covered |
| FR-§14.4.2-020 | T-L3A-UX-037 | L3A | UX | Covered |
| FR-§14.4.2-021 | T-L3A-UT-091 | L3A | UT | Covered |
| FR-§14.4.2-022 | T-L3A-UX-038 | L3A | UX | Covered |
| FR-§14.4.2-023 | T-L3A-UT-092 | L3A | UT | Covered |
| FR-§14.5-001 | T-L4-SEC-007 | L4 | SEC | Covered |
| FR-§14.5-002 | T-L4-UT-115 | L4 | UT | Covered |
| FR-§14.5-003 | T-L4-IT-008 | L4 | IT | Covered |
| FR-§14.5-004 | T-L4-SEC-008 | L4 | SEC | Covered |
| FR-§14.5-005 | T-L4-UT-116 | L4 | UT | Covered |
| FR-§14.5-006 | T-L4-UT-117 | L4 | UT | Covered |
| FR-§14.5-007 | T-L4-UT-118 | L4 | UT | Covered |
| FR-§14.5-008 | T-L4-UX-018 | L4 | UX | Covered |
| FR-§14.5-009 | T-L4-UT-119 | L4 | UT | Covered |
| FR-§14.5-010 | T-L4-UT-120 | L4 | UT | Covered |
| FR-§14.5-011 | T-L4-UX-019 | L4 | UX | Covered |
| FR-§14.5-012 | T-L4-UT-121 | L4 | UT | Covered |
| FR-§14.5-013 | T-L4-SEC-009 | L4 | SEC | Covered |
| FR-§14.5-014 | T-L4-SEC-010 | L4 | SEC | Covered |
| FR-§14.5-015 | T-L4-UT-122 | L4 | UT | Covered |
| FR-§14.5-016 | T-L4-CC-002 | L4 | CC | Covered |
| FR-§14.6-001 | T-L6-UT-055 | L6 | UT | Covered |
| FR-§14.6-002 | T-L6-UT-056 | L6 | UT | Covered |
| FR-§14.6-003 | T-L6-UT-057 | L6 | UT | Covered |
| FR-§14.6-004 | T-L6-SEC-008 | L6 | SEC | Covered |
| FR-§14.6-005 | T-L6-UT-058 | L6 | UT | Covered |
| FR-§14.6-006 | T-L6-CT-004 | L6 | CT | Covered |
| FR-§14.6-007 | T-L6-UT-059 | L6 | UT | Covered |
| FR-§14.6-008 | T-L6-CC-008 | L6 | CC | Covered |
| FR-§14.6-009 | T-L6-UT-060 | L6 | UT | Covered |
| FR-§14.6-010 | T-L6-UT-061 | L6 | UT | Covered |
| FR-§14.6-011 | T-L6-IT-002 | L6 | IT | Covered |
| FR-§14.6-012 | T-L6-UT-062 | L6 | UT | Covered |
| FR-§14.6-013 | T-L6-CC-009, T-CC-CC-038, T-L6-IT-006 | L6 | CC | Covered |
| FR-§14.6-014 | T-L6-SEC-009 | L6 | SEC | Covered |
| FR-§14.6-015 | T-L6-CC-010 | L6 | CC | Covered |
| FR-§14.6-016 | T-L6-CC-011 | L6 | CC | Covered |
| FR-§14.6-017 | T-L6-UT-063 | L6 | UT | Covered |
| FR-§14.6-018 | T-L6-SEC-010 | L6 | SEC | Covered |
| FR-§14.6-019 | T-L6-UT-064 | L6 | UT | Covered |
| FR-§14.6-020 | T-L6-IT-003 | L6 | IT | Covered |
| FR-§14.6-021 | T-L6-SEC-011 | L6 | SEC | Covered |
| FR-§14.6-022 | T-L6-SEC-012 | L6 | SEC | Covered |
| FR-§14.6-023 | T-L6-CT-005 | L6 | CT | Covered |
| FR-§14.6-024 | T-L6-CC-012 | L6 | CC | Covered |
| FR-§14.6-025 | T-L6-IT-004 | L6 | IT | Covered |
| FR-§14.6-026 | T-L6-UX-024 | L6 | UX | Covered |
| FR-§14.7-001 | T-L0-IT-037 | L0 | IT | Covered |
| FR-§14.7-002 | T-L0-CC-024 | L0 | CC | Covered |
| FR-§14.7-003 | T-L0-IT-038 | L0 | IT | Covered |
| FR-§14.7-004 | T-L0-IT-039 | L0 | IT | Covered |
| FR-§14.7-005 | T-L0-IT-040 | L0 | IT | Covered |
| FR-§14.7-006 | T-L0-IT-041 | L0 | IT | Covered |
| FR-§14.7-007 | T-L0-CT-014 | L0 | CT | Covered |
| FR-§14.7-008 | T-L0-CT-015 | L0 | CT | Covered |
| FR-§14.7-009 | T-L0-IT-042 | L0 | IT | Covered |
| FR-§14.7-010 | T-L0-CC-025 | L0 | CC | Covered |
| FR-§14.7-011 | T-L0-IT-043 | L0 | IT | Covered |
| FR-§14.7-012 | T-L0-SEC-033 | L0 | SEC | Covered |
| FR-§14.7-013 | T-L0-UT-124 | L0 | UT | Covered |
| FR-§14.7-014 | T-L0-IT-044 | L0 | IT | Covered |
| FR-§14.7-015 | T-L0-UT-125 | L0 | UT | Covered |
| FR-§14.7-016 | T-L0-SEC-034 | L0 | SEC | Covered |
| FR-§14.7-017 | T-L0-PERF-006 | L0 | PERF | Covered |
| FR-§14.7-018 | T-L0-CT-016 | L0 | CT | Covered |
| FR-§14.7-019 | T-L0-SEC-035 | L0 | SEC | Covered |
| FR-§14.7-020 | T-L0-CT-017 | L0 | CT | Covered |
| FR-§14.7-021 | T-L0-CC-026 | L0 | CC | Covered |
| FR-§14.7-022 | T-L0-SEC-036 | L0 | SEC | Covered |
| FR-ADR-001-001 | T-CC-UT-017 | CC | UT | Covered |
| FR-ADR-001-002 | T-CC-UX-005 | CC | UX | Covered |
| FR-ADR-001-003 | T-CC-UX-006 | CC | UX | Covered |
| FR-ADR-001-004 | T-CC-SEC-020 | CC | SEC | Covered |
| FR-ADR-002-001 | T-L1-CC-007 | L1 | CC | Covered |
| FR-ADR-003-001 | T-L0-SEC-037 | L0 | SEC | Covered |
| FR-ADR-004-001 | T-L3B-UT-015 | L3B | UT | Covered |
| FR-ADR-004-002 | T-L3B-UX-019 | L3B | UX | Covered |
| FR-ADR-004-003 | T-L3B-IT-017 | L3B | IT | Covered |
| FR-ADR-004-004 | T-L3B-CT-007 | L3B | CT | Covered |
| FR-ADR-004-005 | T-L3B-UX-020 | L3B | UX | Covered |
| FR-ADR-005-001 | T-L3A-CT-015 | L3A | CT | Covered |
| FR-ADR-005-002 | T-L3A-IT-034 | L3A | IT | Covered |
| FR-ADR-005-003 | T-L3A-IT-035 | L3A | IT | Covered |
| FR-ADR-005-004 | T-L3A-UT-093 | L3A | UT | Covered |
| FR-ADR-005-005 | T-L3A-SEC-024 | L3A | SEC | Covered |
| FR-ADR-005-006 | T-L3A-CT-016 | L3A | CT | Covered |
| FR-ADR-005-007 | T-L3B-UX-021 | L3B | UX | Covered |
| FR-ADR-005-008 | T-L3B-IT-018 | L3B | IT | Covered |
| FR-ADR-005-009 | T-L3B-UX-022 | L3B | UX | Covered |
| FR-ADR-005-010 | T-L3B-PERF-012 | L3B | PERF | Covered |
| FR-ADR-005-011 | T-L3B-PERF-013 | L3B | PERF | Covered |
| FR-ADR-006-001 | T-L6-IT-005 | L6 | IT | Covered |
| FR-ADR-006-002 | T-L6-UT-065 | L6 | UT | Covered |
| FR-ADR-006-003 | T-L6-SEC-013 | L6 | SEC | Covered |
| FR-ADR-006-004 | T-L6-UX-025 | L6 | UX | Covered |
| FR-ADR-006-005 | T-L6-CT-006 | L6 | CT | Covered |
| FR-ADR-006-006 | T-L6-UX-026 | L6 | UX | Covered |
| FR-ADR-007-001 | T-L0-UT-126 | L0 | UT | Covered |
| FR-ADR-007-002 | T-L0-UT-127 | L0 | UT | Covered |
| FR-ADR-007-003 | T-L0-UT-128 | L0 | UT | Covered |
| FR-ADR-007-004 | T-L0-IT-045 | L0 | IT | Covered |
| FR-ADR-007-005 | T-L0-UT-129 | L0 | UT | Covered |
| FR-ADR-007-006 | T-L0-IT-046 | L0 | IT | Covered |
| FR-ADR-007-007 | T-L0-UT-130 | L0 | UT | Covered |
| FR-ADR-007-008 | T-L0-SEC-038 | L0 | SEC | Covered |
| FR-ADR-007-009 | T-L0-UT-131 | L0 | UT | Covered |
| FR-ADR-007-010 | T-L0-UX-050 | L0 | UX | Covered |
| FR-ADR-008-001 | T-L4-UT-123, T-L4-UT-140 | L4 | UT | Covered |
| FR-ADR-008-002 | T-L4-UT-124 | L4 | UT | Covered |
| FR-ADR-008-003 | T-L4-UX-020 | L4 | UX | Covered |
| FR-ADR-008-004 | T-L4-UX-021 | L4 | UX | Covered |
| FR-ADR-008-005 | T-L4-UT-125 | L4 | UT | Covered |
| FR-ADR-008-006 | T-L4-SEC-011 | L4 | SEC | Covered |
| FR-ADR-008-007 | T-L4-CC-003 | L4 | CC | Covered |
| FR-ADR-009-001 | T-L2-UT-335 | L2 | UT | Covered |
| FR-ADR-009-002 | T-L2-UX-077 | L2 | UX | Covered |
| FR-ADR-009-003 | T-L2-UT-336 | L2 | UT | Covered |
| FR-ADR-009-004 | T-L2-UT-337 | L2 | UT | Covered |
| FR-ADR-009-005 | T-L2-UX-078 | L2 | UX | Covered |
| FR-ADR-009-006 | T-L2-CC-019 | L2 | CC | Covered |
| FR-ADR-010-001 | T-CC-SEC-021 | CC | SEC | Covered |
| FR-ADR-010-002 | T-CC-SEC-022 | CC | SEC | Covered |
| FR-ADR-010-003 | T-CC-SEC-023 | CC | SEC | Covered |
| FR-ADR-010-004 | T-CC-SEC-024 | CC | SEC | Covered |
| FR-ADR-011-001 | T-L2-UX-079 | L2 | UX | Covered |
| FR-ADR-011-002 | T-L2-UX-080 | L2 | UX | Covered |
| FR-ADR-011-003 | T-L2-IT-022 | L2 | IT | Covered |
| FR-ADR-011-004 | T-L2-UT-338 | L2 | UT | Covered |
| FR-ADR-012-001 | T-L0-CC-027 | L0 | CC | Covered |
| FR-ADR-012-002 | T-L0-UT-132 | L0 | UT | Covered |
| FR-ADR-012-003 | T-L0-SEC-039 | L0 | SEC | Covered |
| FR-ADR-012-004 | T-L0-UT-133 | L0 | UT | Covered |
| FR-ADR-012-005 | T-L0-UT-134 | L0 | UT | Covered |
| FR-ADR-012-006 | T-L0-UX-051 | L0 | UX | Covered |
| FR-ADR-012-007 | T-L0-CT-018 | L0 | CT | Covered |
| FR-ADR-012-008 | T-L0-UT-135 | L0 | UT | Covered |
| FR-ADR-012-009 | T-L0-IT-047 | L0 | IT | Covered |
| FR-ADR-013-001 | T-L0-UX-052 | L0 | UX | Covered |
| FR-ADR-013-002 | T-L0-UX-053 | L0 | UX | Covered |
| FR-ADR-013-003 | T-L0-IT-048 | L0 | IT | Covered |
| FR-ADR-013-004 | T-L0-CT-019 | L0 | CT | Covered |
| FR-ADR-013-005 | T-L0-IT-049 | L0 | IT | Covered |
| FR-ADR-013-006 | T-L0-IT-050 | L0 | IT | Covered |
| FR-ADR-013-007 | T-L0-IT-051 | L0 | IT | Covered |
| FR-ADR-013-008 | T-L0-IT-052 | L0 | IT | Covered |
| FR-ADR-013-009 | T-L0-IT-053 | L0 | IT | Covered |
| FR-ADR-013-010 | T-L0-IT-054 | L0 | IT | Covered |
| FR-ADR-013-011 | T-L0-CT-020 | L0 | CT | Covered |
| FR-§16.0-001 | T-L0-IT-055 | L0 | IT | Covered |
| FR-§16.0-002 | T-L0-UX-054 | L0 | UX | Covered |
| FR-§16.0-003 | T-L0-UT-136 | L0 | UT | Covered |
| FR-§16.0-004 | T-L0-UX-055 | L0 | UX | Covered |
| FR-§16.0-005 | T-L0-UT-137 | L0 | UT | Covered |
| FR-§16.0-006 | T-L0-UT-138 | L0 | UT | Covered |
| FR-§16.0-007 | T-L0-UX-056 | L0 | UX | Covered |
| FR-§16.0-008 | T-L0-UT-139 | L0 | UT | Covered |
| FR-§16.0-009 | T-L0-IT-056 | L0 | IT | Covered |
| FR-§16.0-010 | T-L0-IT-057 | L0 | IT | Covered |
| FR-§16.0-011 | T-L0-IT-058 | L0 | IT | Covered |
| FR-§16.0-012 | T-L0-UT-140 | L0 | UT | Covered |
| FR-§16.0-013 | T-L0-UT-141 | L0 | UT | Covered |
| FR-§16.0-014 | T-L0-UX-057 | L0 | UX | Covered |
| FR-§16.0-015 | T-L0-UT-142 | L0 | UT | Covered |
| FR-§16.0-016 | T-L0-UT-143 | L0 | UT | Covered |
| FR-§16.0-017 | T-L0-PERF-007 | L0 | PERF | Covered |
| FR-§16.0-018 | T-L0-CC-028 | L0 | CC | Covered |
| FR-§16.0-019 | T-L0-UX-058 | L0 | UX | Covered |
| FR-§16.0-020 | T-L0-UT-144 | L0 | UT | Covered |
| FR-§16.0-021 | T-L0-CT-021 | L0 | CT | Covered |
| FR-§16.0-022 | T-L0-SEC-040 | L0 | SEC | Covered |
| FR-§16.0-023 | T-L0-UX-059 | L0 | UX | Covered |
| FR-§16.0-024 | T-L0-PERF-008 | L0 | PERF | Covered |
| FR-§16.0-025 | T-L0-UX-060 | L0 | UX | Covered |
| FR-§16.0-026 | T-L0-SEC-041 | L0 | SEC | Covered |
| FR-§16.0-027 | T-L0-SEC-042 | L0 | SEC | Covered |
| FR-§16.0-028 | T-L0-UX-061 | L0 | UX | Covered |
| FR-§16.0-029 | T-L0-IT-059 | L0 | IT | Covered |
| FR-§16.0-030 | T-L0-IT-060 | L0 | IT | Covered |
| FR-§16.0-031 | T-L0-IT-061 | L0 | IT | Covered |
| FR-§16.0-032 | T-L0-UT-145 | L0 | UT | Covered |
| FR-§16.0-033 | T-L0-IT-062 | L0 | IT | Covered |
| FR-§16.0-034 | T-L0-UT-146 | L0 | UT | Covered |
| FR-§16.0-035 | T-L0-CT-022 | L0 | CT | Covered |
| FR-§16.0-036 | T-L0-UT-147 | L0 | UT | Covered |
| FR-§16-L0-001 | T-L0-SEC-043, T-L0-E2E-001, T-L0-CC-030, T-L0-CC-031, T-L0-CC-032, T-L0-CC-033, T-L0-CC-034, T-L0-CC-035, T-L0-CC-036, T-L0-CC-037, T-L0-CC-038, T-L0-CC-039 | L0 | SEC | Covered |
| FR-§16-L0-002 | T-L0-UT-148 | L0 | UT | Covered |
| FR-§16-L0-003 | T-L0-UT-149 | L0 | UT | Covered |
| FR-§16-L0-004 | T-L0-IT-063 | L0 | IT | Covered |
| FR-§16-L0-005 | T-L0-CT-023 | L0 | CT | Covered |
| FR-§16-L0-006 | T-L0-IT-064 | L0 | IT | Covered |
| FR-§16-L0-007 | T-L0-UT-150 | L0 | UT | Covered |
| FR-§16-L0-008 | T-L0-SEC-044 | L0 | SEC | Covered |
| FR-§16-L0-009 | T-L0-CT-024 | L0 | CT | Covered |
| FR-§16-L0-010 | T-L0-CT-025 | L0 | CT | Covered |
| FR-§16-L0-011 | T-L0-SEC-045 | L0 | SEC | Covered |
| FR-§16-L0-012 | T-L0-IT-065 | L0 | IT | Covered |
| FR-§16-L0-013 | T-L0-CT-026 | L0 | CT | Covered |
| FR-§16-L0-014 | T-L0-SEC-046 | L0 | SEC | Covered |
| FR-§16-L0-015 | T-L0-CT-027 | L0 | CT | Covered |
| FR-§16-L0-016 | T-L0-CT-028 | L0 | CT | Covered |
| FR-§16-L0-017 | T-L0-SEC-047 | L0 | SEC | Covered |
| FR-§16-L0-018 | T-L0-UT-151 | L0 | UT | Covered |
| FR-§16-L0-019 | T-L0-SEC-048 | L0 | SEC | Covered |
| FR-§16-L0-020 | T-L0-CC-029 | L0 | CC | Covered |
| FR-§16-L1-001 | T-L1-UX-016, T-L1-E2E-001, T-L1-CC-010, T-L1-CC-011, T-L1-CC-012, T-L1-CC-013, T-L1-CC-014, T-L1-CC-015, T-L1-CC-016, T-L1-CC-017, T-L1-CC-018, T-L1-CC-019 | L1 | UX | Covered |
| FR-§16-L1-002 | T-L1-CC-008 | L1 | CC | Covered |
| FR-§16-L1-003 | T-L1-SEC-010 | L1 | SEC | Covered |
| FR-§16-L1-004 | T-L1-CC-009 | L1 | CC | Covered |
| FR-§16-L1-005 | T-L1-SEC-011 | L1 | SEC | Covered |
| FR-§16-L1-006 | T-L1-UX-017 | L1 | UX | Covered |
| FR-§16-L1-007 | T-L1-IT-006 | L1 | IT | Covered |
| FR-§16-L1-008 | T-L1-IT-007 | L1 | IT | Covered |
| FR-§16-L1-009 | T-L1-UT-073 | L1 | UT | Covered |
| FR-§16-L1-010 | T-L1-UT-074 | L1 | UT | Covered |
| FR-§16-L1-011 | T-L1-UT-075 | L1 | UT | Covered |
| FR-§16-L1-012 | T-L1-UT-076 | L1 | UT | Covered |
| FR-§16-L1-013 | T-L1-UX-018 | L1 | UX | Covered |
| FR-§16-L1-014 | T-L1-UT-077 | L1 | UT | Covered |
| FR-§16-L1-015 | T-L1-UX-019 | L1 | UX | Covered |
| FR-§16-L1-016 | T-L1-UT-078 | L1 | UT | Covered |
| FR-§16-L2-001 | T-L2-CC-020, T-L2-E2E-001, T-L2-CC-022, T-L2-CC-023, T-L2-CC-024, T-L2-CC-025, T-L2-CC-026, T-L2-CC-027, T-L2-CC-028, T-L2-CC-029, T-L2-CC-030, T-L2-CC-031 | L2 | CC | Covered |
| FR-§16-L2-002 | T-L2-UX-081, T-L2-UX-086, T-L2-UX-087, T-L2-UX-088, T-L2-UX-089 | L2 | UX | Covered |
| FR-§16-L2-003 | T-L2-UX-082 | L2 | UX | Covered |
| FR-§16-L2-004 | T-L2-CT-009 | L2 | CT | Covered |
| FR-§16-L2-005 | T-L2-CT-010 | L2 | CT | Covered |
| FR-§16-L2-006 | T-L2-CT-011 | L2 | CT | Covered |
| FR-§16-L2-007 | T-L2-UT-339 | L2 | UT | Covered |
| FR-§16-L2-008 | T-L2-UT-340 | L2 | UT | Covered |
| FR-§16-L2-009 | T-L2-UX-083 | L2 | UX | Covered |
| FR-§16-L2-010 | T-L2-IT-023 | L2 | IT | Covered |
| FR-§16-L2-011 | T-L2-UT-341 | L2 | UT | Covered |
| FR-§16-L2-012 | T-L2-CT-012 | L2 | CT | Covered |
| FR-§16-L2-013 | T-L2-UT-342 | L2 | UT | Covered |
| FR-§16-L2-014 | T-L2-UT-343 | L2 | UT | Covered |
| FR-§16-L2-015 | T-L2-UT-344 | L2 | UT | Covered |
| FR-§16-L2-016 | T-L2-UT-345 | L2 | UT | Covered |
| FR-§16-L2-017 | T-L2-UT-346 | L2 | UT | Covered |
| FR-§16-L2-018 | T-L2-UT-347 | L2 | UT | Covered |
| FR-§16-L2-019 | T-L2-UT-348 | L2 | UT | Covered |
| FR-§16-L2-020 | T-L2-UT-349 | L2 | UT | Covered |
| FR-§16-L2-021 | T-L2-CC-021 | L2 | CC | Covered |
| FR-§16-L2-022 | T-L2-UT-350 | L2 | UT | Covered |
| FR-§16-L2-023 | T-L2-CT-013 | L2 | CT | Covered |
| FR-§16-L2-024 | T-L2-UX-084 | L2 | UX | Covered |
| FR-§16-L2-025 | T-L2-IT-024 | L2 | IT | Covered |
| FR-§16-L2-026 | T-L2-UX-085 | L2 | UX | Covered |
| FR-§16-L2.5-001 | T-L2.5-UT-014, T-L2.5-E2E-001 | L2.5 | UT | Covered |
| FR-§16-L2.5-002 | T-L2.5-UX-014 | L2.5 | UX | Covered |
| FR-§16-L2.5-003 | T-L2.5-UX-015 | L2.5 | UX | Covered |
| FR-§16-L2.5-004 | T-L2.5-UT-015 | L2.5 | UT | Covered |
| FR-§16-L2.5-005 | T-L2.5-UT-016 | L2.5 | UT | Covered |
| FR-§16-L2.5-006 | T-L2.5-UT-017 | L2.5 | UT | Covered |
| FR-§16-L2.5-007 | T-L2.5-UX-016 | L2.5 | UX | Covered |
| FR-§16-L2.5-008 | T-L2.5-UX-017 | L2.5 | UX | Covered |
| FR-§16-L2.5-009 | T-L2.5-UT-018 | L2.5 | UT | Covered |
| FR-§16-L2.5-010 | T-L2.5-SEC-001 | L2.5 | SEC | Covered |
| FR-§16-L2.5-011 | T-L2.5-UX-018 | L2.5 | UX | Covered |
| FR-§16-L2.5-012 | T-L2.5-UX-019 | L2.5 | UX | Covered |
| FR-§16-L2.5-013 | T-L2.5-UX-020 | L2.5 | UX | Covered |
| FR-§16-L2.5-014 | T-L2.5-UT-019 | L2.5 | UT | Covered |
| FR-§16-L2.5-015 | T-L2.5-UX-021 | L2.5 | UX | Covered |
| FR-§16-L2.5-016 | T-L2.5-UX-022 | L2.5 | UX | Covered |
| FR-§16-L2.5-017 | T-L2.5-UX-023 | L2.5 | UX | Covered |
| FR-§16-L2.5-018 | T-L2.5-UT-020 | L2.5 | UT | Covered |
| FR-§16-L2.5-019 | T-L2.5-UX-024 | L2.5 | UX | Covered |
| FR-§16-L2.5-020 | T-L2.5-UX-025 | L2.5 | UX | Covered |
| FR-§16-L2.5-021 | T-L2.5-SEC-002 | L2.5 | SEC | Covered |
| FR-§16-L2.5-022 | T-L2.5-UX-026 | L2.5 | UX | Covered |
| FR-§16-L2.5-023 | T-L2.5-UX-027 | L2.5 | UX | Covered |
| FR-§16-L3A-001 | T-L3A-SEC-025, T-L3A-E2E-002, T-L3A-CC-011, T-L3A-CC-012, T-L3A-CC-013, T-L3A-CC-014, T-L3A-CC-015, T-L3A-CC-016, T-L3A-CC-017, T-L3A-CC-018, T-L3A-CC-019, T-L3A-CC-020 | L3A | SEC | Covered |
| FR-§16-L3A-002 | T-L3A-IT-036 | L3A | IT | Covered |
| FR-§16-L3A-003 | T-L3A-UX-039 | L3A | UX | Covered |
| FR-§16-L3A-004 | T-L3A-UT-094 | L3A | UT | Covered |
| FR-§16-L3A-005 | T-L3A-UT-095 | L3A | UT | Covered |
| FR-§16-L3A-006 | T-L3A-SEC-026 | L3A | SEC | Covered |
| FR-§16-L3A-007 | T-L3A-UT-096 | L3A | UT | Covered |
| FR-§16-L3A-008 | T-L3A-UT-097 | L3A | UT | Covered |
| FR-§16-L3A-009 | T-L3A-UX-040 | L3A | UX | Covered |
| FR-§16-L3A-010 | T-L3A-UT-098 | L3A | UT | Covered |
| FR-§16-L3A-011 | T-L3A-IT-037 | L3A | IT | Covered |
| FR-§16-L3A-012 | T-L3A-UT-099 | L3A | UT | Covered |
| FR-§16-L3A-013 | T-L3A-IT-038 | L3A | IT | Covered |
| FR-§16-L3A-014 | T-L3A-UT-100 | L3A | UT | Covered |
| FR-§16-L3A-015 | T-L3A-UX-041 | L3A | UX | Covered |
| FR-§16-L3A-016 | T-L3A-CC-010 | L3A | CC | Covered |
| FR-§16-L3A-017 | T-L3A-CT-017 | L3A | CT | Covered |
| FR-§16-L3A-018 | T-L3A-IT-039 | L3A | IT | Covered |
| FR-§16-L3A-019 | T-L3A-UX-042 | L3A | UX | Covered |
| FR-§16-L3A-020 | T-L3A-IT-040 | L3A | IT | Covered |
| FR-§16-L3A-021 | T-L3A-IT-041 | L3A | IT | Covered |
| FR-§16-L3A-022 | T-L3A-SEC-027 | L3A | SEC | Covered |
| FR-§16-L3A-023 | T-L3A-UT-101 | L3A | UT | Covered |
| FR-§16-L3A-024 | T-L3A-UT-102 | L3A | UT | Covered |
| FR-§16-L3A-025 | T-L3A-UT-103 | L3A | UT | Covered |
| FR-§16-L3A-026 | T-L3A-UT-104 | L3A | UT | Covered |
| FR-§16-L3A-027 | T-L3A-UX-043 | L3A | UX | Covered |
| FR-§16-L3A-028 | T-L3A-CT-018 | L3A | CT | Covered |
| FR-§16-L3A-029 | T-L3A-SEC-028 | L3A | SEC | Covered |
| FR-§16-L3A-030 | T-L3A-SEC-029 | L3A | SEC | Covered |
| FR-§16-L3B-001 | T-L3B-UX-023, T-L3B-E2E-003, T-L3B-CC-009, T-L3B-CC-010, T-L3B-CC-011, T-L3B-CC-012, T-L3B-CC-013, T-L3B-CC-014, T-L3B-CC-015, T-L3B-CC-016, T-L3B-CC-017, T-L3B-CC-018 | L3B | UX | Covered |
| FR-§16-L3B-002 | T-L3B-UT-016 | L3B | UT | Covered |
| FR-§16-L3B-003 | T-L3B-UT-017 | L3B | UT | Covered |
| FR-§16-L3B-004 | T-L3B-CT-008 | L3B | CT | Covered |
| FR-§16-L3B-005 | T-L3B-UT-018 | L3B | UT | Covered |
| FR-§16-L3B-006 | T-L3B-IT-019 | L3B | IT | Covered |
| FR-§16-L3B-007 | T-L3B-UT-019 | L3B | UT | Covered |
| FR-§16-L3B-008 | T-L3B-UT-020 | L3B | UT | Covered |
| FR-§16-L3B-009 | T-L3B-UX-024 | L3B | UX | Covered |
| FR-§16-L3B-010 | T-L3B-PERF-014 | L3B | PERF | Covered |
| FR-§16-L3B-011 | T-L3B-UT-021 | L3B | UT | Covered |
| FR-§16-L3B-012 | T-L3B-UT-022 | L3B | UT | Covered |
| FR-§16-L3B-013 | T-L3B-CT-009 | L3B | CT | Covered |
| FR-§16-L3B-014 | T-L3B-UT-023, T-L3B-IT-038 | L3B | UT | Covered |
| FR-§16-L3B-015 | T-L3B-IT-020 | L3B | IT | Covered |
| FR-§16-L3B-016 | T-L3B-UX-025 | L3B | UX | Covered |
| FR-§16-L3B-017 | T-L3B-IT-021 | L3B | IT | Covered |
| FR-§16-L3B-018 | T-L3B-PERF-015 | L3B | PERF | Covered |
| FR-§16-L3B-019 | T-L3B-PERF-016 | L3B | PERF | Covered |
| FR-§16-L3B-020 | T-L3B-UT-024 | L3B | UT | Covered |
| FR-§16-L3B-021 | T-L3B-UT-025 | L3B | UT | Covered |
| FR-§16-L3B-022 | T-L3B-UX-026 | L3B | UX | Covered |
| FR-§16-L3B-023 | T-L3B-IT-022 | L3B | IT | Covered |
| FR-§16-L3B-024 | T-L3B-UT-026 | L3B | UT | Covered |
| FR-§16-L3B-025 | T-L3B-E2E-001, T-L3B-E2E-004 | L3B | E2E | Covered |
| FR-§16-L3B-026 | T-L3B-IT-023 | L3B | IT | Covered |
| FR-§16-L3B-027 | T-L3B-IT-024 | L3B | IT | Covered |
| FR-§16-L3B-028 | T-L3B-UT-027 | L3B | UT | Covered |
| FR-§16-L3B-029 | T-L3B-IT-025 | L3B | IT | Covered |
| FR-§16-L3B-030 | T-L3B-IT-026 | L3B | IT | Covered |
| FR-§16-L3B-031 | T-L3B-IT-027 | L3B | IT | Covered |
| FR-§16-L3B-032 | T-L3B-UX-027 | L3B | UX | Covered |
| FR-§16-L3B-033 | T-L3B-CT-010, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | CT | Covered |
| FR-§16-L3B-034 | T-L3B-PERF-017, T-L3B-CT-011, T-L3B-CT-012, T-L3B-CT-013, T-L3B-CT-014, T-L3B-CT-015, T-L3B-CT-016, T-L3B-CT-017, T-L3B-CT-018, T-L3B-CT-019, T-L3B-CT-020, T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-023, T-L3B-CT-024, T-L3B-CT-025, T-L3B-CT-026, T-L3B-CT-027, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-033, T-L3B-CT-034, T-L3B-CT-035, T-L3B-CT-036, T-L3B-CT-037, T-L3B-CT-038, T-L3B-CT-039, T-L3B-CT-040, T-L3B-CT-041, T-L3B-CT-042, T-L3B-CT-043, T-L3B-CT-044 | L3B | PERF | Covered |
| FR-§16-L3B-035 | T-L3B-UX-028 | L3B | UX | Covered |
| FR-§16-L3B-036 | T-L3B-UT-028 | L3B | UT | Covered |
| FR-§16-L3B-037 | T-L3B-UT-029 | L3B | UT | Covered |
| FR-§16-L3B-038 | T-L3B-E2E-002 | L3B | E2E | Covered |
| FR-§16-L3B-039 | T-L3B-UT-030 | L3B | UT | Covered |
| FR-§16-L3B-040 | T-L3B-IT-028, T-L3B-E2E-004 | L3B | IT | Covered |
| FR-§16-L3.5-001 | T-L3.5-UX-001, T-L3.5-E2E-001 | L3.5 | UX | Covered |
| FR-§16-L3.5-002 | T-L3.5-UT-001 | L3.5 | UT | Covered |
| FR-§16-L3.5-003 | T-L3.5-UT-002 | L3.5 | UT | Covered |
| FR-§16-L3.5-004 | T-L3.5-IT-001 | L3.5 | IT | Covered |
| FR-§16-L3.5-005 | T-L3.5-SEC-001 | L3.5 | SEC | Covered |
| FR-§16-L3.5-006 | T-L3.5-UX-002 | L3.5 | UX | Covered |
| FR-§16-L3.5-007 | T-L3.5-UX-003 | L3.5 | UX | Covered |
| FR-§16-L3.5-008 | T-L3.5-UT-003 | L3.5 | UT | Covered |
| FR-§16-L3.5-009 | T-L3.5-UT-004 | L3.5 | UT | Covered |
| FR-§16-L3.5-010 | T-L3.5-PERF-001 | L3.5 | PERF | Covered |
| FR-§16-L3.5-011 | T-L3.5-UX-004 | L3.5 | UX | Covered |
| FR-§16-L3.5-012 | T-L3.5-UX-005 | L3.5 | UX | Covered |
| FR-§16-L3.5-013 | T-L3.5-UX-006 | L3.5 | UX | Covered |
| FR-§16-L3.5-014 | T-L3.5-UX-007 | L3.5 | UX | Covered |
| FR-§16-L3.5-015 | T-L3.5-UX-008 | L3.5 | UX | Covered |
| FR-§16-L3.5-016 | T-L3.5-UX-009 | L3.5 | UX | Covered |
| FR-§16-L3.5-017 | T-L3.5-CC-001 | L3.5 | CC | Covered |
| FR-§16-L3.5-018 | T-L3.5-UX-010 | L3.5 | UX | Covered |
| FR-§16-L3.5-019 | T-L3.5-SEC-002 | L3.5 | SEC | Covered |
| FR-§16-L4-001 | T-L4-UT-126, T-L4-E2E-001, T-L4-CC-005, T-L4-CC-006, T-L4-CC-007, T-L4-CC-008, T-L4-CC-009, T-L4-CC-010, T-L4-CC-011, T-L4-CC-012, T-L4-CC-013, T-L4-CC-014 | L4 | UT | Covered |
| FR-§16-L4-002 | T-L4-UT-127 | L4 | UT | Covered |
| FR-§16-L4-003 | T-L4-IT-009 | L4 | IT | Covered |
| FR-§16-L4-004 | T-L4-UT-128 | L4 | UT | Covered |
| FR-§16-L4-005 | T-L4-UT-129 | L4 | UT | Covered |
| FR-§16-L4-006 | T-L4-UT-130 | L4 | UT | Covered |
| FR-§16-L4-007 | T-L4-UT-131 | L4 | UT | Covered |
| FR-§16-L4-008 | T-L4-IT-010, T-L4-IT-014 | L4 | IT | Covered |
| FR-§16-L4-009 | T-L4-UT-132 | L4 | UT | Covered |
| FR-§16-L4-010 | T-L4-SEC-012 | L4 | SEC | Covered |
| FR-§16-L4-011 | T-L4-UT-133 | L4 | UT | Covered |
| FR-§16-L4-012 | T-L4-UT-134 | L4 | UT | Covered |
| FR-§16-L4-013 | T-L4-UT-135 | L4 | UT | Covered |
| FR-§16-L4-014 | T-L4-UT-136 | L4 | UT | Covered |
| FR-§16-L4-015 | T-L4-UX-022 | L4 | UX | Covered |
| FR-§16-L4-016 | T-L4-UT-137 | L4 | UT | Covered |
| FR-§16-L4-017 | T-L4-UT-138 | L4 | UT | Covered |
| FR-§16-L4-018 | T-L4-UT-139 | L4 | UT | Covered |
| FR-§16-L4-019 | T-L4-CC-004 | L4 | CC | Covered |
| FR-§16-L4-020 | T-L4-SEC-013 | L4 | SEC | Covered |
| FR-§16-L5-001 | T-L5-UX-080, T-L5-E2E-002, T-L5-CC-006, T-L5-CC-007, T-L5-CC-008, T-L5-CC-009, T-L5-CC-010, T-L5-CC-011, T-L5-CC-012, T-L5-CC-013, T-L5-CC-014, T-L5-CC-015 | L5 | UX | Covered |
| FR-§16-L5-002 | T-L5-UT-082 | L5 | UT | Covered |
| FR-§16-L5-003 | T-L5-UT-083 | L5 | UT | Covered |
| FR-§16-L5-004 | T-L5-UX-081 | L5 | UX | Covered |
| FR-§16-L5-005 | T-L5-UX-082 | L5 | UX | Covered |
| FR-§16-L5-006 | T-L5-UT-084 | L5 | UT | Covered |
| FR-§16-L5-007 | T-L5-UT-085 | L5 | UT | Covered |
| FR-§16-L5-008 | T-L5-SEC-010 | L5 | SEC | Covered |
| FR-§16-L5-009 | T-L5-UX-083 | L5 | UX | Covered |
| FR-§16-L5-010 | T-L5-UX-084 | L5 | UX | Covered |
| FR-§16-L5-011 | T-L5-CC-005 | L5 | CC | Covered |
| FR-§16-L5-012 | T-L5-SEC-011 | L5 | SEC | Covered |
| FR-§16-L5-013 | T-L5-SEC-012 | L5 | SEC | Covered |
| FR-§16-L5-014 | T-L5-SEC-013 | L5 | SEC | Covered |
| FR-§16-L6-001 | T-L6-UX-027, T-L6-E2E-001, T-L6-CC-014, T-L6-CC-015, T-L6-CC-016, T-L6-CC-017, T-L6-CC-018, T-L6-CC-019, T-L6-CC-020, T-L6-CC-021, T-L6-CC-022, T-L6-CC-023 | L6 | UX | Covered |
| FR-§16-L6-002 | T-L6-UT-066 | L6 | UT | Covered |
| FR-§16-L6-003 | T-L6-UT-067 | L6 | UT | Covered |
| FR-§16-L6-004 | T-L6-UX-028 | L6 | UX | Covered |
| FR-§16-L6-005 | T-L6-UX-029 | L6 | UX | Covered |
| FR-§16-L6-006 | T-L6-UT-068 | L6 | UT | Covered |
| FR-§16-L6-007 | T-L6-CT-007 | L6 | CT | Covered |
| FR-§16-L6-008 | T-L6-CT-008 | L6 | CT | Covered |
| FR-§16-L6-009 | T-L6-UT-069 | L6 | UT | Covered |
| FR-§16-L6-010 | T-L6-PERF-003 | L6 | PERF | Covered |
| FR-§16-L6-011 | T-L6-UT-070 | L6 | UT | Covered |
| FR-§16-L6-012 | T-L6-UT-071 | L6 | UT | Covered |
| FR-§16-L6-013 | T-L6-UT-072 | L6 | UT | Covered |
| FR-§16-L6-014 | T-L6-CC-013 | L6 | CC | Covered |
| FR-§16-L6-015 | T-L6-SEC-014 | L6 | SEC | Covered |
| FR-§16-L6-016 | T-L6-SEC-015 | L6 | SEC | Covered |
| FR-§16-L7-001 | T-L7-SEC-001, T-L7-E2E-001 | L7 | SEC | Covered |
| FR-§16-L7-002 | T-L7-UX-001 | L7 | UX | Covered |
| FR-§16-L7-003 | T-L7-UT-001 | L7 | UT | Covered |
| FR-§16-L7-004 | T-L7-UT-002 | L7 | UT | Covered |
| FR-§16-L7-005 | T-L7-UT-003 | L7 | UT | Covered |
| FR-§16-L7-006 | T-L7-UX-002 | L7 | UX | Covered |
| FR-§16-L8-001 | T-L8-UX-002, T-L8-E2E-001, T-L8-CC-018, T-L8-CC-019, T-L8-CC-020, T-L8-CC-021, T-L8-CC-022, T-L8-CC-023, T-L8-CC-024, T-L8-CC-025, T-L8-CC-026, T-L8-CC-027 | L8 | UX | Covered |
| FR-§16-L8-002 | T-L8-PERF-005 | L8 | PERF | Covered |
| FR-§16-L8-003 | T-L8-PERF-006 | L8 | PERF | Covered |
| FR-§16-L8-004 | T-L8-UT-016 | L8 | UT | Covered |
| FR-§16-L8-005 | T-L8-CC-014 | L8 | CC | Covered |
| FR-§16-L8-006 | T-L8-UT-017 | L8 | UT | Covered |
| FR-§16-L8-007 | T-L8-IT-006 | L8 | IT | Covered |
| FR-§16-L8-008 | T-L8-UT-018 | L8 | UT | Covered |
| FR-§16-L8-009 | T-L8-IT-007 | L8 | IT | Covered |
| FR-§16-L8-010 | T-L8-CC-015 | L8 | CC | Covered |
| FR-§16-L8-011 | T-L8-SEC-006 | L8 | SEC | Covered |
| FR-§16-L8-012 | T-L8-CC-016 | L8 | CC | Covered |
| FR-§16-L8-013 | T-L8-UT-019 | L8 | UT | Covered |
| FR-§16-L8-014 | T-L8-UT-020 | L8 | UT | Covered |
| FR-§16-L8-015 | T-L8-UT-021 | L8 | UT | Covered |
| FR-§16-L8-016 | T-L8-SEC-007 | L8 | SEC | Covered |
| FR-§16-L8-017 | T-L8-IT-008 | L8 | IT | Covered |
| FR-§16-L8-018 | T-L8-UT-022 | L8 | UT | Covered |
| FR-§16-L8-019 | T-L8-UX-003 | L8 | UX | Covered |
| FR-§16-L8-020 | T-L8-UX-004 | L8 | UX | Covered |
| FR-§16-L8-021 | T-L8-UT-023 | L8 | UT | Covered |
| FR-§16-L8-022 | T-L8-PERF-007 | L8 | PERF | Covered |
| FR-§16-L8-023 | T-L8-IT-009 | L8 | IT | Covered |
| FR-§16-L8-024 | T-L8-UT-024 | L8 | UT | Covered |
| FR-§16-L8-025 | T-L8-CC-017 | L8 | CC | Covered |
| FR-§16-L9-001 | T-L9-SEC-001, T-L9-E2E-002 | L9 | SEC | Covered |
| FR-§16-L9-002 | T-L9-UX-007 | L9 | UX | Covered |
| FR-§16-L9-003 | T-L9-UX-008 | L9 | UX | Covered |
| FR-§16-L9-004 | T-L9-IT-003 | L9 | IT | Covered |
| FR-§16-L9-005 | T-L9-UT-041 | L9 | UT | Covered |
| FR-§16-L9-006 | T-L9-IT-004 | L9 | IT | Covered |
| FR-§16-L9-007 | T-L9-PERF-001 | L9 | PERF | Covered |
| FR-§16-L9-008 | T-L9-E2E-001 | L9 | E2E | Covered |
| FR-§16-L9-009 | T-L9-UT-042 | L9 | UT | Covered |
| FR-§16-L9-010 | T-L9-UX-009 | L9 | UX | Covered |
| FR-§16-L9-011 | T-L9-UX-010 | L9 | UX | Covered |
| FR-§16-L9-012 | T-L9-UT-043 | L9 | UT | Covered |
| FR-§16-L9-013 | T-L9-IT-005 | L9 | IT | Covered |
| FR-§16-L9-014 | T-L9-UT-044 | L9 | UT | Covered |
| FR-§16-L9-015 | T-L9-UT-045 | L9 | UT | Covered |
| FR-§16-L9-016 | T-L9-UT-046 | L9 | UT | Covered |
| FR-§16-L9-017 | T-L9-IT-006 | L9 | IT | Covered |
| FR-§16-L10-001 | T-L10-UX-001, T-L10-E2E-001, T-L10-CC-002, T-L10-CC-003, T-L10-CC-004, T-L10-CC-005, T-L10-CC-006, T-L10-CC-007, T-L10-CC-008, T-L10-CC-009, T-L10-CC-010, T-L10-CC-011 | L10 | UX | Covered |
| FR-§16-L10-002 | T-L10-UT-001 | L10 | UT | Covered |
| FR-§16-L10-003 | T-L10-UT-002 | L10 | UT | Covered |
| FR-§16-L10-004 | T-L10-UT-003 | L10 | UT | Covered |
| FR-§16-L10-005 | T-L10-SEC-001 | L10 | SEC | Covered |
| FR-§16-L10-006 | T-L10-UT-004 | L10 | UT | Covered |
| FR-§16-L10-007 | T-L10-UT-005 | L10 | UT | Covered |
| FR-§16-L10-008 | T-L10-IT-001 | L10 | IT | Covered |
| FR-§16-L10-009 | T-L10-IT-002 | L10 | IT | Covered |
| FR-§16-L10-010 | T-L10-UT-006 | L10 | UT | Covered |
| FR-§16-L10-011 | T-L10-UT-007 | L10 | UT | Covered |
| FR-§16-L10-012 | T-L10-UX-002 | L10 | UX | Covered |
| FR-§16-L10-013 | T-L10-UT-008 | L10 | UT | Covered |
| FR-§16-L10-014 | T-L10-UT-009 | L10 | UT | Covered |
| FR-§16-L10-015 | T-L10-UT-010 | L10 | UT | Covered |
| FR-§16-L10-016 | T-L10-UT-011 | L10 | UT | Covered |
| FR-§16-L10-017 | T-L10-CC-001 | L10 | CC | Covered |
| FR-§16-L10-018 | T-L10-SEC-002 | L10 | SEC | Covered |
| FR-§16-L10-019 | T-L10-SEC-003 | L10 | SEC | Covered |
| FR-§16-L10-020 | T-L10-UT-012 | L10 | UT | Covered |
| FR-§16-L11-001 | T-L11-PERF-001, T-L11-E2E-001, T-L11-CC-001, T-L11-CC-002, T-L11-CC-003, T-L11-CC-004, T-L11-CC-005, T-L11-CC-006, T-L11-CC-007, T-L11-CC-008, T-L11-CC-009, T-L11-CC-010 | L11 | PERF | Covered |
| FR-§16-L11-002 | T-L11-PERF-002 | L11 | PERF | Covered |
| FR-§16-L11-003 | T-L11-SEC-001 | L11 | SEC | Covered |
| FR-§16-L11-004 | T-L11-SEC-002 | L11 | SEC | Covered |
| FR-§16-L11-005 | T-L11-UT-001 | L11 | UT | Covered |
| FR-§16-L11-006 | T-L11-IT-001 | L11 | IT | Covered |
| FR-§16-L11-007 | T-L11-UT-002 | L11 | UT | Covered |
| FR-§16-L11-008 | T-L11-IT-002 | L11 | IT | Covered |
| FR-§16-L11-009 | T-L11-SEC-003 | L11 | SEC | Covered |
| FR-§16-L11-010 | T-L11-IT-003 | L11 | IT | Covered |
| FR-§17.1-001 | T-CC-CC-017 | CC | CC | Covered |
| FR-§18.0-001 | T-CC-IT-004 | CC | IT | Covered |
| FR-§18.0-002 | T-CC-UX-007 | CC | UX | Covered |
| FR-§18.0-003 | T-CC-CT-001 | CC | CT | Covered |
| FR-§18.0-004 | T-CC-UX-008 | CC | UX | Covered |
| FR-§18.0-005 | T-CC-UX-009 | CC | UX | Covered |
| FR-§18.0-006 | T-CC-UX-010 | CC | UX | Covered |
| FR-§18.0-007 | T-CC-UX-011 | CC | UX | Covered |
| FR-§18.0-008 | T-CC-UX-012 | CC | UX | Covered |
| FR-§18.0-009 | T-CC-UX-013 | CC | UX | Covered |
| FR-§18.0-010 | T-CC-CC-018 | CC | CC | Covered |
| FR-§18.0-011 | T-CC-CC-019 | CC | CC | Covered |
| FR-§18.0-012 | T-CC-UT-018 | CC | UT | Covered |
| FR-§18.0-013 | T-CC-SEC-025 | CC | SEC | Covered |
| FR-§18.0-014 | T-CC-SEC-026 | CC | SEC | Covered |
| FR-§19.0-001 | T-CC-UT-019 | CC | UT | Covered |
| FR-§19.0-002 | T-CC-UT-020 | CC | UT | Covered |
| FR-§19.0-003 | T-CC-UT-021 | CC | UT | Covered |
| FR-§19.0-004 | T-CC-UT-022 | CC | UT | Covered |
| FR-§19.0-005 | T-CC-UT-023 | CC | UT | Covered |
| FR-§19.0-006 | T-CC-UT-024 | CC | UT | Covered |
| FR-§19.0-007 | T-CC-UT-025 | CC | UT | Covered |
| FR-§19.0-008 | T-CC-UT-026 | CC | UT | Covered |
| FR-§19.0-009 | T-CC-SEC-027 | CC | SEC | Covered |
| FR-§19.0-010 | T-CC-IT-005 | CC | IT | Covered |
| FR-§19.0-011 | T-CC-UX-014 | CC | UX | Covered |
| FR-§19.0-012 | T-CC-UT-027 | CC | UT | Covered |
| FR-§19.0-013 | T-CC-UT-028 | CC | UT | Covered |
| FR-§19.0-014 | T-CC-UT-029 | CC | UT | Covered |
| FR-§19.0-015 | T-CC-UX-015 | CC | UX | Covered |
| FR-§19.0-016 | T-CC-UX-016 | CC | UX | Covered |
| FR-§19.0-017 | T-CC-UX-017 | CC | UX | Covered |
| FR-§19.0-018 | T-CC-UT-030 | CC | UT | Covered |
| FR-§19.0-019 | T-CC-UT-031 | CC | UT | Covered |
| FR-§19.0-020 | T-CC-UT-032 | CC | UT | Covered |
| FR-§19.0-021 | T-CC-UT-033 | CC | UT | Covered |
| FR-§19.0-022 | T-CC-UT-034 | CC | UT | Covered |
| FR-§19.0-023 | T-CC-UX-018 | CC | UX | Covered |
| FR-§19.0-024 | T-CC-UT-035 | CC | UT | Covered |
| FR-§19.0-025 | T-CC-UT-036 | CC | UT | Covered |
| FR-§19.0-026 | T-CC-UT-037 | CC | UT | Covered |
| FR-§19.0-027 | T-CC-UT-038 | CC | UT | Covered |
| FR-§19.0-028 | T-CC-CC-020 | CC | CC | Covered |
| FR-§19.0-029 | T-CC-SEC-028 | CC | SEC | Covered |
| FR-§19.0-030 | T-CC-IT-006 | CC | IT | Covered |
| FR-§19.0-031 | T-CC-UT-039 | CC | UT | Covered |
| FR-§19.0-032 | T-CC-UX-019 | CC | UX | Covered |
| FR-§19.0-033 | T-CC-UT-040 | CC | UT | Covered |
| FR-§19.0-034 | T-CC-UT-041 | CC | UT | Covered |
| FR-§19.0-035 | T-CC-UT-042 | CC | UT | Covered |
| FR-§19.0-036 | T-CC-UX-020 | CC | UX | Covered |
| FR-§19.0-037 | T-CC-UX-021 | CC | UX | Covered |
| FR-§19.0-038 | T-CC-CC-021 | CC | CC | Covered |
| FR-§19.0-039 | T-CC-SEC-029 | CC | SEC | Covered |
| FR-§19.0-040 | T-CC-CC-022 | CC | CC | Covered |
| FR-§19.0-041 | T-CC-UX-022 | CC | UX | Covered |
| FR-§19.0-042 | T-CC-IT-007 | CC | IT | Covered |
| FR-§19.0-043 | T-CC-UX-023 | CC | UX | Covered |
| FR-§19.0-044 | T-CC-CC-023 | CC | CC | Covered |
| FR-§19.0-045 | T-CC-SEC-030 | CC | SEC | Covered |
| FR-§19.0-046 | T-CC-UX-024 | CC | UX | Covered |
| FR-§19.0-047 | T-CC-UT-043 | CC | UT | Covered |
| FR-§19.0-048 | T-CC-UT-044 | CC | UT | Covered |
| FR-§19.0-049 | T-CC-UT-045 | CC | UT | Covered |
| FR-§19.0-050 | T-CC-UT-046 | CC | UT | Covered |
| FR-§19.0-051 | T-CC-UT-047 | CC | UT | Covered |
| FR-§19.0-052 | T-CC-PERF-004 | CC | PERF | Covered |
| FR-§19.0-053 | T-CC-UX-025 | CC | UX | Covered |
| FR-§19.0-054 | T-CC-UX-026 | CC | UX | Covered |
| FR-§19.0-055 | T-CC-IT-008 | CC | IT | Covered |
| FR-§19.0-056 | T-CC-PERF-005 | CC | PERF | Covered |
| FR-§19.0-057 | T-CC-UX-027 | CC | UX | Covered |
| FR-§19.0-058 | T-CC-UT-048 | CC | UT | Covered |
| FR-§19.0-059 | T-CC-CC-024 | CC | CC | Covered |
| FR-§19.0-060 | T-CC-CC-025 | CC | CC | Covered |
| FR-§19.0-061 | T-CC-CC-026 | CC | CC | Covered |
| FR-§19.0-062 | T-CC-SEC-031 | CC | SEC | Covered |
| FR-§19.0-063 | T-CC-UT-049 | CC | UT | Covered |
| FR-§19.0-064 | T-CC-UT-050 | CC | UT | Covered |
| FR-§19.0-065 | T-CC-UT-051 | CC | UT | Covered |
| FR-§20.1-001 | T-CC-UX-028 | CC | UX | Covered |
| FR-§20.1-002 | T-CC-IT-009 | CC | IT | Covered |
| FR-§20.1-003 | T-CC-UT-052 | CC | UT | Covered |
| FR-§20.1-004 | T-CC-UT-053 | CC | UT | Covered |
| FR-§20.1-005 | T-CC-UT-054 | CC | UT | Covered |
| FR-§20.1-006 | T-CC-UT-055 | CC | UT | Covered |
| FR-§20.1-007 | T-CC-UT-056 | CC | UT | Covered |
| FR-§20.1-008 | T-CC-UT-057 | CC | UT | Covered |
| FR-§20.1-009 | T-CC-PERF-006 | CC | PERF | Covered |
| FR-§20.2-001 | T-CC-UT-058 | CC | UT | Covered |
| FR-§20.2-002 | T-CC-UX-029 | CC | UX | Covered |
| FR-§20.2-003 | T-CC-UT-059 | CC | UT | Covered |
| FR-§20.2-004 | T-CC-UT-060 | CC | UT | Covered |
| FR-§20.2-005 | T-CC-UX-030 | CC | UX | Covered |
| FR-§20.2-006 | T-CC-UT-061 | CC | UT | Covered |
| FR-§20.2-007 | T-CC-UT-062 | CC | UT | Covered |
| FR-§20.2-008 | T-CC-UX-031 | CC | UX | Covered |
| FR-§20.2-009 | T-CC-UX-032 | CC | UX | Covered |
| FR-§20.2-010 | T-CC-UT-063 | CC | UT | Covered |
| FR-§20.2-011 | T-CC-UX-033 | CC | UX | Covered |
| FR-§20.2-012 | T-CC-UT-064 | CC | UT | Covered |
| FR-§20.2-013 | T-CC-UX-034 | CC | UX | Covered |
| FR-§20.2-014 | T-CC-UX-035 | CC | UX | Covered |
| FR-§20.2-015 | T-CC-SEC-032 | CC | SEC | Covered |
| FR-§20.2-016 | T-CC-UX-036 | CC | UX | Covered |
| FR-§20.2-017 | T-CC-UX-037 | CC | UX | Covered |
| FR-§20.3-001 | T-CC-UX-038 | CC | UX | Covered |
| FR-§20.3-002 | T-CC-UX-039 | CC | UX | Covered |
| FR-§20.3-003 | T-CC-CC-027 | CC | CC | Covered |
| FR-§20.3-004 | T-CC-UT-065 | CC | UT | Covered |
| FR-§20.3-005 | T-CC-UT-066 | CC | UT | Covered |
| FR-§20.3-006 | T-CC-UT-067 | CC | UT | Covered |
| FR-§20.3-007 | T-CC-UT-068 | CC | UT | Covered |
| FR-§20.3-008 | T-CC-UX-040 | CC | UX | Covered |
| FR-§20.3-009 | T-CC-UT-069 | CC | UT | Covered |
| FR-§20.3-010 | T-CC-UX-041 | CC | UX | Covered |
| FR-§20.3-011 | T-CC-PERF-007 | CC | PERF | Covered |
| FR-§20.3-012 | T-CC-UT-070 | CC | UT | Covered |
| FR-§20.3-013 | T-CC-UX-042 | CC | UX | Covered |
| FR-§20.3-014 | T-CC-CT-002 | CC | CT | Covered |
| FR-§20.3-015 | T-CC-UT-071 | CC | UT | Covered |
| FR-§20.3-016 | T-CC-SEC-033 | CC | SEC | Covered |
| FR-§20.4-001 | T-CC-UT-072 | CC | UT | Covered |
| FR-§20.4-002 | T-CC-UT-073 | CC | UT | Covered |
| FR-§20.4-003 | T-CC-UT-074 | CC | UT | Covered |
| FR-§20.4-004 | T-CC-UT-075 | CC | UT | Covered |
| FR-§20.4-005 | T-CC-UT-076 | CC | UT | Covered |
| FR-§20.4-006 | T-CC-UT-077 | CC | UT | Covered |
| FR-§20.4-007 | T-CC-UT-078 | CC | UT | Covered |
| FR-§20.4-008 | T-CC-UT-079 | CC | UT | Covered |
| FR-§20.4-009 | T-CC-IT-010 | CC | IT | Covered |
| FR-§20.4-010 | T-CC-UT-080 | CC | UT | Covered |
| FR-§20.4-011 | T-CC-IT-011 | CC | IT | Covered |
| FR-§20.4-012 | T-CC-UT-081 | CC | UT | Covered |
| FR-§20.4-013 | T-CC-UX-043 | CC | UX | Covered |
| FR-CC-005 | T-CC-CC-028, T-L0-CC-034, T-L1-CC-014, T-L2-CC-026, T-L3A-CC-015, T-L3B-CC-013, T-L4-CC-009, T-L5-CC-010, T-L6-CC-018, T-L8-CC-022, T-L10-CC-006, T-L11-CC-005 | CC | CC | Covered |
| FR-CC-008 | T-CC-CC-029, T-L0-CC-037, T-L1-CC-017, T-L2-CC-029, T-L3A-CC-018, T-L3B-CC-016, T-L4-CC-012, T-L5-CC-013, T-L6-CC-021, T-L8-CC-025, T-L10-CC-009, T-L11-CC-008 | CC | CC | Covered |
| FR-CC-006 | T-CC-CC-030, T-L0-CC-035, T-L1-CC-015, T-L2-CC-027, T-L3A-CC-016, T-L3B-CC-014, T-L4-CC-010, T-L5-CC-011, T-L6-CC-019, T-L8-CC-023, T-L10-CC-007, T-L11-CC-006, T-CC-CC-038, T-L6-IT-006 | CC | CC | Covered |
| FR-CC-001 | T-CC-CC-031, T-L0-CC-030, T-L1-CC-010, T-L2-CC-022, T-L3A-CC-011, T-L3B-CC-009, T-L4-CC-005, T-L5-CC-006, T-L6-CC-014, T-L8-CC-018, T-L10-CC-002, T-L11-CC-001, T-CC-CC-038 | CC | CC | Covered |
| FR-CC-002 | T-CC-CC-032, T-L0-CC-031, T-L1-CC-011, T-L2-CC-023, T-L3A-CC-012, T-L3B-CC-010, T-L4-CC-006, T-L5-CC-007, T-L6-CC-015, T-L8-CC-019, T-L10-CC-003, T-L11-CC-002 | CC | CC | Covered |
| FR-CC-003 | T-CC-CC-033, T-L0-CC-032, T-L1-CC-012, T-L2-CC-024, T-L3A-CC-013, T-L3B-CC-011, T-L4-CC-007, T-L5-CC-008, T-L6-CC-016, T-L8-CC-020, T-L10-CC-004, T-L11-CC-003 | CC | CC | Covered |
| FR-CC-004 | T-CC-CC-034, T-L0-CC-033, T-L1-CC-013, T-L2-CC-025, T-L3A-CC-014, T-L3B-CC-012, T-L4-CC-008, T-L5-CC-009, T-L6-CC-017, T-L8-CC-021, T-L10-CC-005, T-L11-CC-004, T-CC-SEC-034, T-CC-IT-013 | CC | CC | Covered |
| FR-CC-007 | T-CC-CC-035, T-L0-CC-036, T-L1-CC-016, T-L2-CC-028, T-L3A-CC-017, T-L3B-CC-015, T-L4-CC-011, T-L5-CC-012, T-L6-CC-020, T-L8-CC-024, T-L10-CC-008, T-L11-CC-007, T-CC-IT-012, T-CC-IT-013 | CC | CC | Covered |
| FR-CC-009 | T-CC-CC-036, T-L0-CC-038, T-L1-CC-018, T-L2-CC-030, T-L3A-CC-019, T-L3B-CC-017, T-L4-CC-013, T-L5-CC-014, T-L6-CC-022, T-L8-CC-026, T-L10-CC-010, T-L11-CC-009, T-L2-CC-032, T-L2-CC-033, T-L2-CC-034, T-L2-CC-035, T-L2-CC-036, T-L2-CC-037, T-L2-CC-038, T-L2-CC-039, T-L2-CC-040, T-L2-CC-041, T-L2-CC-042, T-L2-CC-043, T-L2-CC-044, T-L2-CC-045, T-L2-CC-046, T-L2-CC-047 | CC | CC | Covered |
| FR-CC-010 | T-CC-CC-037, T-L0-CC-039, T-L1-CC-019, T-L2-CC-031, T-L3A-CC-020, T-L3B-CC-018, T-L4-CC-014, T-L5-CC-015, T-L6-CC-023, T-L8-CC-027, T-L10-CC-011, T-L11-CC-010 | CC | CC | Covered |

## Test ID Schema

`T-{layer}-{kind}-{NNN}`, where `kind in {UT,IT,E2E,CT,CC,UX,PERF,SEC}`. Layer tokens use the PLAN.md build-layer spelling, including `L2.5` and `L3.5`. Cross-cutting tests use `CC` as the layer token.

Test IDs are append-only. Once a test ID is referenced by strategy or beads, it must never be renumbered or reused; deprecated tests stay in the registry with `deprecated` in the title and a replacement ID, rather than shifting later IDs. Sub-optimization and audit additions reserve the `900-949` range per layer/kind so generated IDs remain stable.

## Test Infrastructure

| Harness | Location | Medium | Purpose |
|---|---|---|---|
| WebHarness | `apps/web/tests` | Vitest, React Testing Library, Playwright | Coach Card, onboarding, Current Habit, VOD upload, billing, and chat UI tests. |
| ApiHarness | `services/api/tests` | pytest, httpx, SQLAlchemy, real Postgres | API routes, service gates, tenant isolation, source lifecycle, report publication, chat retrieval. |
| WorkerHarness | `services/workers/tests` | pytest, pytest-asyncio, real Redis and real Postgres for IT; fakeredis only in UT | Riot import, coaching worker, quality gates, memory, VOD analysis jobs. |
| RenderContractHarness | `services/replay-renderer/tests` | pytest, Pact-style JSON contract assertions, mock render worker | Lease/heartbeat protocol, render request/result contracts, failure enum coverage. |
| StorageHarness | `infra/docker` + tests | MinIO with S3-compatible client/s3fs | Signed URL behavior, private bucket assertions, checksum and deletion propagation. |
| AiCassetteHarness | `services/workers/tests/cassettes` | pytest fixtures with VCR-style cassettes | Deterministic OpenAI Responses API replay for structured observations and evaluators. |
| DbMigrationHarness | `services/api/tests/migrations` | Alembic + SQL introspection | Layer migration presence/absence and DB constraints as part of the spec. |

Rules: no skipped tests, no existence-only assertions, no prompt-only compliance checks, no mock DB for evidence-spine constraints, no global vector search before tenant/user/source scope resolution.

## Anti-Tautology And Integration Rules

Tests must not prove an FR by using fixtures generated by the same production path being tested. A fixture may encode source data, expected normalized facts, or expected validator outcomes, but those expectations must be hand-authored from PLAN.md/TDD tables or frozen external payloads. For example, a mistake-memory threshold test may seed occurrence histories and expected promotion states; it must not call the production promotion engine to build its own expected values.

Integration tests are integration tests only when they use the real local dependency medium:

| Label | Required Medium | Not Allowed |
|---|---|---|
| `IT` with database behavior | Real Postgres from `infra/docker/docker-compose.yml` | sqlite, in-memory repositories, monkeypatched SQLAlchemy sessions |
| `IT` with queue/job behavior | Real Redis broker/queue transport plus Postgres durable state | fake queue as the only assertion medium |
| `IT` with storage behavior | Real MinIO/S3-compatible bucket and signed URL client | local filesystem-only object stubs |
| `IT` with replay/VOD contracts | Real API/service code plus mock render worker contract where no real render host is required | direct enum-only unit tests that skip leases/heartbeats/persistence |
| `UT` | Pure functions and in-memory data are allowed | Network, DB, object storage, or broker requirements |

The worker queue library is intentionally not chosen in this TDD. Queue-related tests must assert project-level queue semantics: enqueue, durable job row, lease, heartbeat, retry, idempotency, and failure classification. They must not require Celery-, Dramatiq-, or RQ-specific fixtures until Layer 0 scaffold selects the queue implementation.

## Executable Test Path Binding

Every implemented test must bind its TDD ID to a deterministic test path. Requirement-level rows may stay compact, but beads must use this table to place the concrete test and include the test ID in the test name, parametrization ID, or nearest test docstring.

| Test ID Pattern | Required Path Pattern | Example Test Node |
|---|---|---|
| `T-L0-CT-*` | `packages/coaching-schema/tests/`, `services/api/tests/contract/`, or `tests/shared/scripts/` | `packages/coaching-schema/tests/schema_exports.test.ts::T-L0-CT-902` |
| `T-L0-IT-*` | `services/api/tests/integration/` or `services/api/tests/migrations/` | `services/api/tests/migrations/test_layer_heads.py::test_l0_empty_upgrade__T_L0_IT_900` |
| `T-L0-E2E-*` | `apps/web/tests/e2e/` | `apps/web/tests/e2e/layer0_shell.spec.ts::T-L0-E2E-900` |
| `T-L1-IT-*` | `services/api/tests/integration/riot/` | `services/api/tests/integration/riot/test_rate_limits.py::test_429_retry_idempotency__T_L1_IT_900` |
| `T-L2-*` | `services/workers/tests/coaching/`, `services/api/tests/integration/reports/`, or `apps/web/tests/e2e/reports/` | `services/workers/tests/coaching/test_quality_gate_order.py::test_gate_order__T_L2_CC_047` |
| `T-L2.5-*` | `apps/web/tests/`, `services/api/tests/integration/entitlements/` | `apps/web/tests/e2e/current_habit_shell.spec.ts::T-L2.5-E2E-001` |
| `T-L3A-*` | `services/workers/tests/vod/` or `services/api/tests/integration/vod/` | `services/workers/tests/vod/test_state_machines.py::test_source_deleted_from_every_state__T_L3A_IT_904` |
| `T-L3B-*` | `services/replay-renderer/tests/contract/` or `services/api/tests/integration/replay/` | `services/api/tests/integration/replay/test_render_job_states.py::test_rrj_alternate_matrix__T_L3B_IT_900` |
| `T-L3.5-*` | `apps/web/tests/e2e/evidence_gap/` | `apps/web/tests/e2e/evidence_gap.spec.ts::T-L3.5-E2E-001` |
| `T-L4-*` | `services/workers/tests/memory/` or `services/api/tests/integration/memory/` | `services/workers/tests/memory/test_manual_preview_gate.py::T-L4-IT-900` |
| `T-L5-*` | `services/api/tests/integration/billing/` or `apps/web/tests/e2e/billing/` | `services/api/tests/integration/billing/test_coherence_gate.py::T-L5-IT-900` |
| `T-L6-*`, `T-L10-*` | `services/api/tests/integration/chat/` or `services/workers/tests/chat/` | `services/api/tests/integration/chat/test_active_retrieval_gate.py::T-L6-IT-006` |
| `T-L7-*`, `T-L8-*`, `T-L9-*`, `T-L11-*` | Layer-specific `services/**/tests/` or `apps/web/tests/e2e/` directories matching the feature surface | `tests/shared/manifests/layer_8_readiness.yaml` produced by `T-L8-PERF-900` |
| `T-CC-*` | `services/api/tests/compliance/`, `services/workers/tests/compliance/`, or `tests/shared/compliance/` | `services/api/tests/compliance/test_not_yet_post_game_matrix.py::T-CC-CC-900` |

## CI Tier Mapping

| Tier | Budget | Runs | Contents |
|---|---:|---|---|
| T1 | <3 min | every PR | unit tests, schema validation, pure scoring, prompt lint, support-label enum checks. |
| T2 | <10 min | every PR | API/service integration against Postgres/Redis/MinIO, contract tests, migration audits. |
| T3 | <20 min | nightly and protected PRs | deletion soak, full evidence-spine roundtrips, VOD/worker orchestration, chat retrieval with pgvector once enabled. |
| T4 | <45 min | nightly/pre-release | Playwright E2E, performance, real render-host canary, patch rollover, visual/a11y evidence capture. |

## Critical Test Spine

The single most important test in this TDD is `T-CC-CC-900`: the exhaustive not-yet-post-game compliance matrix. If this fails, the product can become live match coaching, which violates the product and compliance boundary. Treat it as the top protected gate for every layer that can produce coaching content.

| Rank | Test ID | Why It Is Critical | Required Visibility |
|---:|---|---|---|
| 1 | T-CC-CC-900 | Blocks report generation, Coach Card rendering, evidence drawers, VOD/replay analysis scheduling, chat retrieval/answer, Current Habit mutation, memory promotion, share/export, and model-context assembly for active/unfinalized sessions. | Must appear in every layer kickoff checklist from L0 onward once the touched surface can emit coaching content. |
| 2 | T-CC-SEC-034 | Source deletion must synchronously disable retrieval/share/model-context before async cleanup; otherwise deleted evidence can leak into reports, chat, memory, and VOD clips. | Must run in nightly/protected PRs and before any release with source deletion. |
| 3 | T-CC-IT-012 | Evidence-spine universality prevents uncited coaching assertions from becoming reports, memory, or chat context. | Must be part of every evidence/finding schema change. |

Critical visibility rule: `T-CC-CC-900` must be named in every layer kickoff prompt once that layer can produce or retrieve coaching content. A layer is not done if its touched endpoint, worker, scheduler, retrieval query, or model-context builder can bypass this matrix.

## Cross-Cutting Boundary Matrix

Each hard constraint has tests in at least three layers; most are asserted across the full product surface.

| Constraint | Layer Count | Layers | Example Tests |
|---|---:|---|---|
| FR-CC-001 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-031, T-L0-CC-030, T-L1-CC-010, T-L2-CC-022, T-L3A-CC-011, T-L3B-CC-009, T-L4-CC-005, T-L5-CC-006, T-L6-CC-014, T-L8-CC-018, T-L10-CC-002, T-L11-CC-001, T-CC-CC-038 |
| FR-CC-002 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-032, T-L0-CC-031, T-L1-CC-011, T-L2-CC-023, T-L3A-CC-012, T-L3B-CC-010, T-L4-CC-006, T-L5-CC-007, T-L6-CC-015, T-L8-CC-019, T-L10-CC-003, T-L11-CC-002 |
| FR-CC-003 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-033, T-L0-CC-032, T-L1-CC-012, T-L2-CC-024, T-L3A-CC-013, T-L3B-CC-011, T-L4-CC-007, T-L5-CC-008, T-L6-CC-016, T-L8-CC-020, T-L10-CC-004, T-L11-CC-003 |
| FR-CC-004 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-034, T-L0-CC-033, T-L1-CC-013, T-L2-CC-025, T-L3A-CC-014, T-L3B-CC-012, T-L4-CC-008, T-L5-CC-009, T-L6-CC-017, T-L8-CC-021, T-L10-CC-005, T-L11-CC-004, T-CC-SEC-034, T-CC-IT-013 |
| FR-CC-005 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-028, T-L0-CC-034, T-L1-CC-014, T-L2-CC-026, T-L3A-CC-015, T-L3B-CC-013, T-L4-CC-009, T-L5-CC-010, T-L6-CC-018, T-L8-CC-022, T-L10-CC-006, T-L11-CC-005 |
| FR-CC-006 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-030, T-L0-CC-035, T-L1-CC-015, T-L2-CC-027, T-L3A-CC-016, T-L3B-CC-014, T-L4-CC-010, T-L5-CC-011, T-L6-CC-019, T-L8-CC-023, T-L10-CC-007, T-L11-CC-006, T-CC-CC-038, T-L6-IT-006 |
| FR-CC-007 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-035, T-L0-CC-036, T-L1-CC-016, T-L2-CC-028, T-L3A-CC-017, T-L3B-CC-015, T-L4-CC-011, T-L5-CC-012, T-L6-CC-020, T-L8-CC-024, T-L10-CC-008, T-L11-CC-007, T-CC-IT-012, T-CC-IT-013 |
| FR-CC-008 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-029, T-L0-CC-037, T-L1-CC-017, T-L2-CC-029, T-L3A-CC-018, T-L3B-CC-016, T-L4-CC-012, T-L5-CC-013, T-L6-CC-021, T-L8-CC-025, T-L10-CC-009, T-L11-CC-008 |
| FR-CC-009 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-036, T-L0-CC-038, T-L1-CC-018, T-L2-CC-030, T-L3A-CC-019, T-L3B-CC-017, T-L4-CC-013, T-L5-CC-014, T-L6-CC-022, T-L8-CC-026, T-L10-CC-010, T-L11-CC-009, T-L2-CC-032, T-L2-CC-033, T-L2-CC-034, T-L2-CC-035, T-L2-CC-036, T-L2-CC-037 |
| FR-CC-010 | 12 | CC, L0, L1, L2, L3A, L3B, L4, L5, L6, L8, L10, L11 | T-CC-CC-037, T-L0-CC-039, T-L1-CC-019, T-L2-CC-031, T-L3A-CC-020, T-L3B-CC-018, T-L4-CC-014, T-L5-CC-015, T-L6-CC-023, T-L8-CC-027, T-L10-CC-011, T-L11-CC-010 |

Dedicated cross-cutting classes:

- Riot post-game-only and active-match lockout: API endpoints, worker scheduling, report publication, evidence drawers, chat retrieval, and later native capture states all reject active/unfinalized sessions at the service/data layer.
- Tenant isolation: every private source/report/evidence/memory/VOD/chat query is tested with cross-tenant fixtures and must fail before semantic ranking or model calls.
- Source deletion: synchronous retrieval disablement is tested before async hard deletion, report revision, vector cleanup, and memory recalculation.
- Evidence spine universality: property and integration tests require published findings to roundtrip through findings, claims, evidence, and claim evidence refs.
- Support-label discipline: canonical labels only; legacy labels are rejected in schemas, prompts, fixtures, model outputs, migrations, and persisted artifacts.

## Layer E2E Gates

| Layer | E2E Test ID(s) | Governing FR |
|---|---|---|
| L0 | T-L0-E2E-001 | FR-§16-L0-001 |
| L1 | T-L1-E2E-001 | FR-§16-L1-001 |
| L2 | T-L2-E2E-001 | FR-§16-L2-001 |
| L2.5 | T-L2.5-E2E-001 | FR-§16-L2.5-001 |
| L3A | T-L3A-E2E-001, T-L3A-E2E-002 | FR-§16-L3A-001 |
| L3B | T-L3B-E2E-001, T-L3B-E2E-002, T-L3B-E2E-003, T-L3B-E2E-004 | FR-§16-L3B-001 |
| L3.5 | T-L3.5-E2E-001 | FR-§16-L3.5-001 |
| L4 | T-L4-E2E-001 | FR-§16-L4-001 |
| L5 | T-L5-E2E-001, T-L5-E2E-002 | FR-§16-L5-001 |
| L6 | T-L6-E2E-001 | FR-§16-L6-001 |
| L7 | T-L7-E2E-001 | FR-§16-L7-001 |
| L8 | T-L8-E2E-001 | FR-§16-L8-001 |
| L9 | T-L9-E2E-001, T-L9-E2E-002 | FR-§16-L9-001 |
| L10 | T-L10-E2E-001 | FR-§16-L10-001 |
| L11 | T-L11-E2E-001 | FR-§16-L11-001 |

Each layer E2E asserts the visible promise of that layer while checking later-layer non-goals remain unavailable. Example: L3B proves one selected-window current-patch render canary; it must not expose full-game rendering, old-patch archive promises, or native capture.

## State-Machine Transition Tests

| Transition Anchor | Test ID | Layer | Required Assertion |
|---|---|---|---|
| ST-§10.0-RA-001 | T-L3A-IT-042 | L3A | Drive the replay_assets durable-state machine through created -> upload_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-002 | T-L3A-IT-043 | L3A | Drive the replay_assets durable-state machine through upload_pending -> uploaded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-003 | T-L3A-IT-044 | L3A | Drive the replay_assets durable-state machine through uploaded -> checksum_verified; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-004 | T-L3A-IT-045 | L3A | Drive the replay_assets durable-state machine through checksum_verified -> metadata_extracting; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-005 | T-L3A-IT-046 | L3A | Drive the replay_assets durable-state machine through metadata_extracting -> metadata_ready; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-006 | T-L3A-IT-047 | L3A | Drive the replay_assets durable-state machine through metadata_ready -> linked_to_match; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-007 | T-L3A-IT-048 | L3A | Drive the replay_assets durable-state machine through linked_to_match -> renderable_candidate; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-001 | T-L3B-IT-029 | L3B | Drive the replay_render_jobs durable-state machine through created -> render_planning; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-002 | T-L3B-IT-030 | L3B | Drive the replay_render_jobs durable-state machine through render_planning -> waiting_for_supported_environment; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-003 | T-L3B-IT-031 | L3B | Drive the replay_render_jobs durable-state machine through waiting_for_supported_environment -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-004 | T-L3B-IT-032 | L3B | Drive the replay_render_jobs durable-state machine through queued -> leased; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-005 | T-L3B-IT-033 | L3B | Drive the replay_render_jobs durable-state machine through leased -> worker_preflight; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-006 | T-L3B-IT-034 | L3B | Drive the replay_render_jobs durable-state machine through worker_preflight -> rendering; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-007 | T-L3B-IT-035 | L3B | Drive the replay_render_jobs durable-state machine through rendering -> artifact_uploading; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-008 | T-L3B-IT-036 | L3B | Drive the replay_render_jobs durable-state machine through artifact_uploading -> artifact_verifying; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RRJ-009 | T-L3B-IT-037 | L3B | Drive the replay_render_jobs durable-state machine through artifact_verifying -> completed; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-001 | T-L3A-IT-049 | L3A | Drive the vod_assets durable-state machine through created -> upload_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-002 | T-L3A-IT-050 | L3A | Drive the vod_assets durable-state machine through upload_pending -> uploaded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-003 | T-L3A-IT-051 | L3A | Drive the vod_assets durable-state machine through uploaded -> checksum_verified; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-004 | T-L3A-IT-052 | L3A | Drive the vod_assets durable-state machine through checksum_verified -> probing; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-005 | T-L3A-IT-053 | L3A | Drive the vod_assets durable-state machine through probing -> ready_for_analysis; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-006 | T-L3A-IT-054 | L3A | Drive the vod_assets durable-state machine through ready_for_analysis -> analysis_linked; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VA-007 | T-L3A-IT-055 | L3A | Drive the vod_assets durable-state machine through analysis_linked -> archived; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-001 | T-L3A-IT-056 | L3A | Drive the vod_analysis_jobs durable-state machine through created -> credit_hold_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-002 | T-L3A-IT-057 | L3A | Drive the vod_analysis_jobs durable-state machine through credit_hold_pending -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-003 | T-L3A-IT-058 | L3A | Drive the vod_analysis_jobs durable-state machine through queued -> selecting_segments; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-004 | T-L3A-IT-059 | L3A | Drive the vod_analysis_jobs durable-state machine through selecting_segments -> analyzing_segments; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-005 | T-L3A-IT-060 | L3A | Drive the vod_analysis_jobs durable-state machine through analyzing_segments -> merging_observations; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-006 | T-L3A-IT-061 | L3A | Drive the vod_analysis_jobs durable-state machine through merging_observations -> generating_findings; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-007 | T-L3A-IT-062 | L3A | Drive the vod_analysis_jobs durable-state machine through generating_findings -> quality_checking; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-008 | T-L3A-IT-063 | L3A | Drive the vod_analysis_jobs durable-state machine through quality_checking -> awaiting_user_acceptance_for_partial; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-009 | T-L3A-IT-064 | L3A | Drive the vod_analysis_jobs durable-state machine through awaiting_user_acceptance_for_partial -> publishing; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-VAJ-010 | T-L3A-IT-065 | L3A | Drive the vod_analysis_jobs durable-state machine through publishing -> completed; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-SEG-001 | T-L3A-IT-066 | L3A | Drive the vod_segments durable-state machine through candidate -> selected; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-SEG-002 | T-L3A-IT-067 | L3A | Drive the vod_segments durable-state machine through selected -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-SEG-003 | T-L3A-IT-068 | L3A | Drive the vod_segments durable-state machine through queued -> running; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-SEG-004 | T-L3A-IT-069 | L3A | Drive the vod_segments durable-state machine through running -> succeeded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| ST-§10.0-RA-TERMINAL | T-L3A-IT-073 | L3A | Drive the replay_assets durable-state machine into upload_expired, invalid_replay, match_link_failed, and deleted terminal states; assert no further non-recovery transition is accepted, descendants respect source lifecycle, and terminal audit rows are durable. |
| ST-§10.0-RRJ-TERMINAL | T-L3B-IT-039 | L3B | Drive the replay_render_jobs durable-state machine into needs_supported_environment, needs_user_fallback_video, completed_partial, failed_retryable, failed_final, cancel_requested, cancelled, and source_deleted terminal or alternate states; assert retry, fallback, credit, and source-deletion semantics match the state. |
| ST-§10.0-VA-TERMINAL | T-L3A-IT-074 | L3A | Drive the vod_assets durable-state machine into upload_expired, invalid_file, probe_failed, and deleted terminal states; assert signed URLs and analysis eligibility are revoked before any worker can process the asset. |
| ST-§10.0-VAJ-TERMINAL | T-L3A-IT-075 | L3A | Drive the vod_analysis_jobs durable-state machine into completed_partial, limited_data, needs_more_context, failed_retryable, failed_final, cancel_requested, cancelled, and source_deleted states; assert publication, acceptance, refund/release, and retry behavior are state-specific. |
| ST-§10.0-SEG-TERMINAL | T-L3A-IT-076 | L3A | Drive the vod_segments durable-state machine into skipped_budget, skipped_duplicate, failed_retryable, and failed_final terminal states; assert successful sibling segments are retained and no failed segment contributes unsupported evidence. |

Terminal-state tests must also assert idempotency, retriable/final semantics, review-unit restoration where applicable, and source-deletion behavior.

State-machine coverage is not complete unless the implementation also contains a parametrized transition manifest for all five machines. The manifest must enumerate every allowed transition string from PLAN.md §10.0, every terminal or alternate state, every illegal predecessor rejection, and every `source_deleted` cascade from every non-terminal state.

High-risk render-job transitions require explicit named cases, not only a happy-path walk:

| Transition Case | Required Test ID | Required Assertion |
|---|---|---|
| `worker_preflight -> rendering` | T-L3B-IT-034 | Preflight verifies compatible replay-control readiness, worker health, client/replay API availability, target participant, and render profile before any recording starts. |
| `rendering -> artifact_uploading` | T-L3B-IT-035 | The transition is blocked unless a produced artifact exists and the worker reports size, duration, codec, checksum, and alignment metadata. |
| `artifact_uploading -> artifact_verifying` | T-L3B-IT-036 | Object-storage upload must persist checksum and private object metadata before verification can begin. |
| `leased -> failed_retryable` and `leased -> failed_final` | T-L3B-IT-900 | Parametrize retryable worker loss versus final preflight/client/policy failures; assert retry count, lease release, user-visible failure bucket, and credit/review-unit outcome. |
| `* -> needs_supported_environment` | T-L3B-IT-900 | Capability routing must move any eligible pre-render state into the alternate state when no compatible environment exists. |
| `* -> needs_user_fallback_video` | T-L3B-IT-900 | Capacity, policy, or unsupported patch routing must offer fallback video without fabricating VOD evidence or consuming a credit. |
| `* -> cancel_requested -> cancelled` | T-L3B-IT-900 | User cancellation is idempotent from every cancellable state and releases or preserves review units according to the layer policy. |
| `* -> source_deleted` | T-L3A-IT-904 | Deleting the source from every state in replay_assets, replay_render_jobs, vod_assets, vod_analysis_jobs, and vod_segments synchronously disables retrieval, signed URLs, worker leases, evidence creation, report rendering, chat chunks, and memory writes. |

## Quality Gate Classes

| Gate | Test ID | FR Trace | Required Fixture |
|---|---|---|---|
| source_eligibility | T-L2-CC-032 | FR-§9.8-066, FR-CC-009 | Inject a fixture that violates only source_eligibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| evidence_normalization | T-L2-CC-033 | FR-§9.8-067, FR-CC-009 | Inject a fixture that violates only evidence_normalization; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| candidate_claim_generation | T-L2-CC-034 | FR-§9.8-068, FR-CC-009 | Inject a fixture that violates only candidate_claim_generation; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| model_structured_output | T-L2-CC-035 | FR-§9.8-069, FR-CC-009 | Inject a fixture that violates only model_structured_output; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| claim_evidence_compatibility | T-L2-CC-036 | FR-§9.8-070, FR-CC-009 | Inject a fixture that violates only claim_evidence_compatibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| timestamp_alignment | T-L2-CC-037 | FR-§9.8-071, FR-CC-009 | Inject a fixture that violates only timestamp_alignment; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| role_rank_fit | T-L2-CC-038 | FR-§9.8-072, FR-CC-009 | Inject a fixture that violates only role_rank_fit; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| actionability | T-L2-CC-039 | FR-§9.8-073, FR-CC-009 | Inject a fixture that violates only actionability; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| positive_evidence | T-L2-CC-040 | FR-§9.8-074, FR-CC-009 | Inject a fixture that violates only positive_evidence; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| prioritization | T-L2-CC-041 | FR-§9.8-075, FR-CC-009 | Inject a fixture that violates only prioritization; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| final_prose | T-L2-CC-042 | FR-§9.8-076, FR-CC-009 | Inject a fixture that violates only final_prose; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| publication | T-L2-CC-043 | FR-§9.8-077, FR-CC-009 | Inject a fixture that violates only publication; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| memory_eligibility | T-L2-CC-044 | FR-§9.8-078, FR-CC-009 | Inject a fixture that violates only memory_eligibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| chat_retrieval | T-L2-CC-045 | FR-§9.8-079, FR-CC-009 | Inject a fixture that violates only chat_retrieval; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| chat_answer | T-L2-CC-046 | FR-§9.8-080, FR-CC-009 | Inject a fixture that violates only chat_answer; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| order | T-L2-CC-047 | FR-§9.8-066, FR-§9.8-067, FR-§9.8-068, FR-§9.8-069, FR-§9.8-070, FR-§9.8-071, FR-§9.8-072, FR-§9.8-073, FR-§9.8-074, FR-§9.8-075, FR-§9.8-076, FR-§9.8-077, FR-§9.8-078, FR-§9.8-079, FR-§9.8-080, FR-CC-009 | Run a report generation trace and assert the validator order is source_eligibility -> evidence_normalization -> candidate_claim_generation -> model_structured_output -> claim/evidence_compatibility -> timestamp_alignment -> role/rank_fit -> actionability -> positive_evidence -> prioritization -> final_prose -> publication -> memory_eligibility -> chat_retrieval -> chat_answer. |

The order test is mandatory: `source_eligibility -> evidence_normalization -> candidate_claim_generation -> model_structured_output -> claim/evidence_compatibility -> timestamp_alignment -> role/rank_fit -> actionability -> positive_evidence -> prioritization -> final_prose -> publication -> memory_eligibility -> chat_retrieval -> chat_answer`.

`T-L2-CC-047` must be implemented as an integration test, not a prose lint. Add a test-only hook around the report-quality pipeline that records each stage name before the stage executes; seed a fixture where `claim/evidence_compatibility` fails; assert `final_prose`, `publication`, `memory_eligibility`, `chat_retrieval`, and `chat_answer` are not invoked after the deterministic failure. The canonical path is `services/workers/tests/coaching/test_quality_gate_order.py::test_quality_gate_order__T_L2_CC_047`.

## FR-§9.8-007 Quick Test Pack

A fresh agent must be able to answer "what tests prove the Coach Card has one primary next-game habit?" from this section without opening PLAN.md.

FR-§9.8-007 means the published Coach Card has exactly one primary next-game habit: not zero, not several equally primary habits, not a hidden secondary habit promoted by layout or prose. The habit must be tied to the reviewed moment and must be visible in the report experience before lower-priority material.

| Test | Test ID | FR Trace | Required Assertion |
|---|---|---|---|
| Coach Card schema has exactly one primary habit | T-L2-UT-280 | FR-§9.8-007 | Build the Coach Card payload from a deterministic timeline fixture; assert exactly one `primary_next_game_habit` exists, has cue/action/success metric fields, and no sibling habit is marked primary. |
| Publication rejects zero or many primary habits | T-L2-IT-905 | FR-§9.8-007, FR-§9.8-077, FR-CC-009 | Against real Postgres, attempt report publication with zero primary habits and with two primary habits; assert transaction rollback, quality-check failure row, and no published report revision. |
| First viewport makes the habit dominant | T-L2-UX-901 | FR-§9.8-007, FR-§9.8-032, FR-§16-L2-002 | Playwright renders the report page at mobile and desktop widths; assert the primary habit appears in the first viewport with verdict and positive behavior, before charts, upgrade copy, or secondary notes. |

## Quality Retry Behavior Tests

Quality retries are state-machine-like flows. They must be integration tests when they touch report publication, persisted quality checks, model attempt artifacts, claims, evidence refs, or source eligibility. These tests use real Postgres and cassette replay/mocks only for the model boundary.

| Retry Flow | Test ID | FR Trace | Required Assertion |
|---|---|---|---|
| Missing evidence refs retry then downgrade/remove | T-L2-IT-900 | FR-§9.8-055, FR-§9.8-070, FR-§9.8-077, FR-CC-007, FR-CC-009 | Seed a candidate claim without evidence refs; run the quality pipeline once and assert evidence attachment is retried. If the retry still lacks refs, assert the finding is downgraded or removed, the report can publish only without the unsupported claim, and persisted quality rows record both attempts. |
| Missing positive observation searches same-match positives | T-L2-IT-901 | FR-§9.8-056, FR-§9.8-074, FR-CC-009 | Seed a reviewed match with and without evidenced positive candidates; assert the pipeline first searches same-match positives, selects an evidenced strength when present, and otherwise marks positive evidence as `limited_data` without inventing praise. |
| Unsupported role/rank claim regenerates affected module | T-L2-IT-902 | FR-§9.8-057, FR-§9.8-072, FR-CC-009 | Seed a role/rank report candidate containing unsupported advice for the target role or rank band; assert only the affected module is regenerated with stricter role/rank context, old invalid prose is not published, and the persisted attempt chain links original and retry attempts. |
| Overlong report reranks and collapses | T-L2-IT-903 | FR-§9.8-058, FR-§9.8-075, FR-§9.8-076 | Seed too many candidate findings and an overlong final prose draft; assert rerank/collapse runs before publication, low-impact findings move to notes or suppress, and the primary habit remains unique. |
| Live-advice violation fails closed | T-L2-IT-904 | FR-§9.8-059, FR-§9.8-060, FR-CC-001, FR-CC-006, FR-CC-009 | Seed a candidate containing live tactical advice, hidden-information claims, cross-user evidence, deleted-source evidence, or alternate-MMR language; assert report publication fails, no retry occurs until prompt/schema correction metadata is present, and no model output reaches report/chat/memory context. |

## Migration Boundary Tests

| Boundary | Test ID | FR Trace | Assertion |
|---|---|---|---|
| Migration boundary: L0 Production migrations | T-L0-IT-066 | FR-§8.1-056 | SQL-introspect Postgres and schema packages for `users`, tenant primitives, consent/export/deletion requests, source lifecycle, storage objects, analysis jobs, support-label enums, minimal model attempts; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L0 Shared schema stubs only | T-L0-IT-067 | FR-§8.1-056 | SQL-introspect Postgres and schema packages for report/finding/claim/evidence JSON schemas plus VOD/chat/habit citation shapes; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L0 Must not migrate yet | T-L0-IT-068 | FR-§8.1-056 | SQL-introspect Postgres and schema packages for VOD assets, chat messages, practice habits, paid credits; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L1 Production migrations | T-L1-IT-008 | FR-§8.1-057 | SQL-introspect Postgres and schema packages for Riot profiles/links, manual lookup, matches, raw snapshots, participants, `user_match_subjects`, derived metrics, initial evidence, review windows; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L1 Shared schema stubs only | T-L1-IT-009 | FR-§8.1-057 | SQL-introspect Postgres and schema packages for habit, chat, and VOD target schemas; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L1 Must not migrate yet | T-L1-IT-010 | FR-§8.1-057 | SQL-introspect Postgres and schema packages for durable memory, private history chat, account-linked paid history from manual lookup; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2 Production migrations | T-L2-IT-025 | FR-§8.1-058 | SQL-introspect Postgres and schema packages for reports, reviewed moments, findings, claims, claim evidence refs, optional summary refs, quality checks; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2 Shared schema stubs only | T-L2-IT-026 | FR-§8.1-058 | SQL-introspect Postgres and schema packages for chat answer schema and VOD observation schema; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2 Must not migrate yet | T-L2-IT-027 | FR-§8.1-058 | SQL-introspect Postgres and schema packages for `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2.5 Production migrations | T-L2.5-IT-006 | FR-§8.1-059 | SQL-introspect Postgres and schema packages for subscription entitlements, usage events, report entitlement snapshots; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2.5 Shared schema stubs only | T-L2.5-IT-007 | FR-§8.1-059 | SQL-introspect Postgres and schema packages for credit ledger schema, billing event schema, share-link schema; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L2.5 Must not migrate yet | T-L2.5-IT-008 | FR-§8.1-059 | SQL-introspect Postgres and schema packages for Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L3 Production migrations | T-L3A-IT-070 | FR-§8.1-060 | SQL-introspect Postgres and schema packages for replay assets, replay render jobs, VOD assets/jobs/segments, render environment/worker health if needed, VOD consent fields; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L3 Shared schema stubs only | T-L3A-IT-071 | FR-§8.1-060 | SQL-introspect Postgres and schema packages for full-game VOD schema and native local logs; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L3 Must not migrate yet | T-L3A-IT-072 | FR-§8.1-060 | SQL-introspect Postgres and schema packages for persistent memory writes unless Layer 4 active; broad chat chunks; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L4 Production migrations | T-L4-IT-011 | FR-§8.1-061 | SQL-introspect Postgres and schema packages for mistake patterns, mistake occurrences, practice habits, habit attempts, user finding feedback; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L4 Shared schema stubs only | T-L4-IT-012 | FR-§8.1-061 | SQL-introspect Postgres and schema packages for chat memory citations; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Migration boundary: L4 Must not migrate yet | T-L4-IT-013 | FR-§8.1-061 | SQL-introspect Postgres and schema packages for paid credits unless Layer 5 active; native local capture; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| Layer 1 practice_habits absence audit | T-L1-IT-011 | FR-§8.1-057 | After Layer 1 migrations, introspect Postgres and assert practice_habits, habit_attempts, mistake_patterns, and coach_chat_messages do not exist. |
| Layer 4 practice_habits presence audit | T-L4-IT-014 | FR-§8.1-061, FR-§16-L4-008 | After Layer 4 migrations, introspect Postgres and assert practice_habits exists with cue, target_window, success_metric, evidence_requirement, status, created_at, and completed_at columns. |

The migration suite treats DB constraints as product behavior. A table that should not exist yet is a failure just like a missing required table.

## Replay Render Canary Tests

| Failure Code | Test ID | Assertion |
|---|---|---|
| invalid_replay | T-L3B-CT-011 | Mock render worker returns invalid_replay; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_hash_mismatch | T-L3B-CT-012 | Mock render worker returns replay_hash_mismatch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_upload_incomplete | T-L3B-CT-013 | Mock render worker returns replay_upload_incomplete; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_metadata_unreadable | T-L3B-CT-014 | Mock render worker returns replay_metadata_unreadable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| match_link_failed | T-L3B-CT-015 | Mock render worker returns match_link_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| target_participant_not_found | T-L3B-CT-016 | Mock render worker returns target_participant_not_found; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| unsupported_patch | T-L3B-CT-017 | Mock render worker returns unsupported_patch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| patch_environment_missing | T-L3B-CT-018 | Mock render worker returns patch_environment_missing; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| client_install_unavailable | T-L3B-CT-019 | Mock render worker returns client_install_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| client_launch_failed | T-L3B-CT-020 | Mock render worker returns client_launch_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| client_auth_required | T-L3B-CT-021 | Mock render worker returns client_auth_required; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| client_terms_or_update_blocked | T-L3B-CT-022 | Mock render worker returns client_terms_or_update_blocked; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| client_update_in_progress | T-L3B-CT-023 | Mock render worker returns client_update_in_progress; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| anti_cheat_or_policy_blocked | T-L3B-CT-024 | Mock render worker returns anti_cheat_or_policy_blocked; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_api_disabled | T-L3B-CT-025 | Mock render worker returns replay_api_disabled; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_api_unavailable | T-L3B-CT-026 | Mock render worker returns replay_api_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_api_schema_changed | T-L3B-CT-027 | Mock render worker returns replay_api_schema_changed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_load_failed | T-L3B-CT-028 | Mock render worker returns replay_load_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| replay_seek_failed | T-L3B-CT-029 | Mock render worker returns replay_seek_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| recording_start_failed | T-L3B-CT-030 | Mock render worker returns recording_start_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| recording_poll_timeout | T-L3B-CT-031 | Mock render worker returns recording_poll_timeout; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| recording_output_missing | T-L3B-CT-032 | Mock render worker returns recording_output_missing; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| recording_codec_unsupported | T-L3B-CT-033 | Mock render worker returns recording_codec_unsupported; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| render_output_corrupt | T-L3B-CT-034 | Mock render worker returns render_output_corrupt; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| render_output_too_large | T-L3B-CT-035 | Mock render worker returns render_output_too_large; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| upload_failed | T-L3B-CT-036 | Mock render worker returns upload_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| checksum_mismatch | T-L3B-CT-037 | Mock render worker returns checksum_mismatch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| alignment_low | T-L3B-CT-038 | Mock render worker returns alignment_low; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| capacity_unavailable | T-L3B-CT-039 | Mock render worker returns capacity_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| worker_preempted | T-L3B-CT-040 | Mock render worker returns worker_preempted; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| worker_unhealthy | T-L3B-CT-041 | Mock render worker returns worker_unhealthy; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| budget_exceeded | T-L3B-CT-042 | Mock render worker returns budget_exceeded; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| user_cancelled | T-L3B-CT-043 | Mock render worker returns user_cancelled; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| source_deleted | T-L3B-CT-044 | Mock render worker returns source_deleted; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |

Additional canary gates:

| Test | ID | FR Trace |
|---|---|---|
| Patch rollover render canary | T-L3B-E2E-004 | FR-§16-L3B-025, FR-§16-L3B-040, FR-§10.3-013 |
| Rendered output integrity gates vod_confirmed | T-L3B-IT-038 | FR-§16-L3B-014, FR-§13.2-026, FR-§13.2-027, FR-§13.2-028, FR-§13.2-029, FR-§13.2-030 |

User-facing failure bucket coverage:

| Bucket | Canonical enum test(s) | Required behavior |
|---|---|---|
| unsupported_patch | T-L3B-CT-017 | Explain patch-bound replay playback, restore/release review unit, offer fallback video or timeline-only review. |
| capacity_unavailable | T-L3B-CT-039 | Keep or release hold according to retry state, never consume credit, offer wait/retry. |
| replay_api_unavailable | T-L3B-CT-026 | Mark worker/environment unhealthy, retry elsewhere, do not create fake VOD analysis. |
| render_failure | T-L3B-CT-020, T-L3B-CT-028, T-L3B-CT-029, T-L3B-CT-030, T-L3B-CT-031, T-L3B-CT-032, T-L3B-CT-034, T-L3B-CT-035 | Preserve redacted diagnostics, classify retryable/final, never consume credit without usable accepted review. |
| user_cancel | T-L3B-CT-043 | Cancel cleanly, leave source private/deletable, release review unit under beta policy. |
| policy_blocks | T-L3B-CT-021, T-L3B-CT-022, T-L3B-CT-024 | Pause render expansion, restore/release review unit, offer safe fallback without blaming the user. |
| low_alignment | T-L3B-CT-038 | Block vod_confirmed labels and publish only clip-time or limited-data claims unless alignment is corrected. |

## Mistake Memory Threshold Tests

Layer 4 agents must not re-open PLAN.md to discover the promotion math. These values are embedded here and are the expected values for the parametric tests:

| Evidence/source | Base occurrence weight |
|---|---:|
| `vod_confirmed`, claim-compatible | 1.00 |
| `local_log_supported` | 0.90 |
| `timeline_supported` | 0.70 |
| `stat_inferred` | 0.25 |
| Limited-data finding | max 0.15 |
| Knowledge-only | 0.00 for match-specific pattern occurrence |
| User marked `wrong` | 0.00 |
| User marked `needs_video` | cap 0.25 until confirmed |

| Promotion State | Required Threshold |
|---|---|
| `watchlist_pattern` | Weighted score >= 1.40, at least 2 unique matches in the last 10 ranked games, and at least 1 occurrence `timeline_supported` or better. |
| `active_pattern` | Weighted score >= 2.20, at least 3 eligible occurrences in the last 10 ranked games, at least 2 `timeline_supported`-or-better occurrences or 1 VOD/local occurrence plus 1 timeline occurrence, `stat_inferred` contribution <= 0.50, and limited-data contribution <= 0.30. |
| `current_focus_habit` | Active pattern plus highest habit-cluster priority, observable next-three-games success metric, last seen within the last 5 ranked games, and no unresolved `wrong` dispute on the primary evidence. |
| `one_game_focus_habit` | Allowed from a single critical `vod_confirmed` issue with an obvious practice cue, but not labeled recurring; expires after the next 3 ranked games unless repeated. |
| `positive_strength_pattern` | Weighted score >= 2.40, at least 3 eligible positive occurrences, at least 2 `timeline_supported`/VOD/local occurrences, and each occurrence has an evidence-backed repeatable cue. |

| Test | ID | FR Trace | Assertion |
|---|---|---|---|
| Mistake memory promotion threshold table | T-L4-UT-140 | FR-§8.4-039, FR-§8.4-040, FR-§8.4-041, FR-ADR-008-001 | Parametrize watchlist 1.40, active 2.20, and current_focus highest-priority cluster histories; assert exact state transitions and caps for stat_inferred and limited_data contributions. |
| Occurrence weight table by support label | T-L4-UT-141 | FR-§8.4-033, FR-§8.4-035, FR-§8.4-047, FR-§8.4-048 | Feed N=10 same-pattern synthetic findings across vod_confirmed, local_log_supported, timeline_supported, stat_inferred, limited_data, knowledge_only, wrong, and needs_video; assert promotion scores match the base/capped weights. |
| Ten-history promotion matrix | T-L4-UT-142 | FR-§8.4-031, FR-§8.4-039, FR-§8.4-040, FR-§8.4-041, FR-§8.4-042, FR-§8.4-043, FR-§8.4-047, FR-§8.4-048, FR-§9.7-018, FR-§9.7-019, FR-§9.7-022 | Parametrize the 10 synthetic histories below; assert exact score, caps, and promoted state for each row from hand-authored expected values. |
| Promotion persistence and recalculation | T-L4-IT-901 | FR-§8.4-044, FR-§8.4-045, FR-§8.4-046, FR-§9.7-023, FR-CC-004 | With real Postgres, persist histories from the matrix, delete a source, and assert pattern scores, active/current-focus state, retrieval eligibility, and occurrence audit rows recalculate before future reports/chat can cite memory. |

`T-L4-UT-142` must include these scenario IDs as parametrization names:

| Scenario | Synthetic History | Expected Result |
|---|---|---|
| `H01_two_timeline_watchlist` | 2 unique matches, each `timeline_supported` at 0.70. | Score 1.40; `watchlist_pattern=true`, `active_pattern=false`. |
| `H02_three_timeline_below_active` | 3 timeline occurrences with one stale/decayed occurrence producing score 2.10. | Watchlist only; active fails score >= 2.20. |
| `H03_timeline_plus_stat_cap` | 2 timeline occurrences plus several stat-inferred occurrences capped to 0.50. | Watchlist only unless total reaches 2.20 with evidence mix; stat volume alone cannot activate. |
| `H04_vod_local_timeline_active_focus` | 1 `vod_confirmed`, 1 `local_log_supported`, 1 `timeline_supported`, highest-priority cluster, observable metric, recent, no dispute. | Score 2.60; `active_pattern=true`, `current_focus_habit=true`. |
| `H05_stat_volume_never_active` | Many `stat_inferred` occurrences across unique matches. | Stat contribution capped at 0.50; no active pattern without repeated timeline/VOD/local support. |
| `H06_limited_data_volume_never_active` | Many limited-data findings. | Limited-data contribution capped at 0.30; no active or positive strength pattern. |
| `H07_single_critical_vod_one_game` | 1 critical `vod_confirmed` with obvious practice cue. | `one_game_focus_habit=true`, recurring watchlist/active false, expires after next 3 ranked games unless repeated. |
| `H08_positive_strength_pattern` | 3 positive occurrences, at least 2 timeline/VOD/local, all with repeatable cue, total >= 2.40. | `positive_strength_pattern=true`; evidence discipline mirrors mistake patterns. |
| `H09_wrong_dispute_blocks_focus` | Active-level score but primary evidence has unresolved `wrong` feedback. | Occurrence weight for wrong is 0; no `current_focus_habit` until dispute resolved/replaced. |
| `H10_needs_video_cap` | Candidate with `needs_video` plus timeline support. | `needs_video` occurrence capped at 0.25 and cannot be primary evidence for active habit until confirmed. |

## Coach Card 90-Second Readability

| Test | ID | FR Trace | Assertion |
|---|---|---|---|
| 90-second readability viewport 320 | T-L2-UX-086 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | Playwright renders the Coach Card at 320px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| 90-second readability viewport 768 | T-L2-UX-087 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | Playwright renders the Coach Card at 768px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| 90-second readability viewport 1280 | T-L2-UX-088 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | Playwright renders the Coach Card at 1280px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| 90-second readability viewport 1920 | T-L2-UX-089 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | Playwright renders the Coach Card at 1920px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| Coach Card keyboard order | T-L2-UX-090 | FR-§9.8-032, FR-§12.4-001 | Tab through the report page and assert focus order reaches verdict, habit, positive, and evidence affordance before charts, filters, or secondary shelves. |

## Sub-Optimization Fail-Mode Tests

These append-only test IDs were added after the first whole-plan TDD pass to pin product-specific failure modes that broad requirement-acceptance tests could otherwise miss.

| Fail Mode | Test ID | FR Trace | Required Assertion |
|---|---|---|---|
| Replay-world VOD is not player POV | T-L3B-CC-900 | FR-CC-010, FR-§2.0-015, FR-§8.2-015, FR-§8.2-017, FR-§8.2-038, FR-§9.8-020, FR-§10.6-045, FR-§10.6-046, FR-§13.2-026, FR-§13.2-030, FR-§16-L3B-037 | Insert a camera-awareness/cursor/screen-attention claim with `support_label=vod_confirmed` and primary `replay_world_vod` evidence; assert the compatibility validator downgrades to `timeline_supported` or `limited_data` and records the downgrade. Repeat with `uploaded_player_pov_vod` evidence that visibly supports the claim and assert `vod_confirmed` is upheld. |
| Manual-preview durable-feature DB/service gate | T-L4-IT-900 | FR-CC-005, FR-§8.1-042, FR-§8.1-043, FR-§8.4-036, FR-§9.8-025, FR-§14.1-018, FR-§14.5-016, FR-§16-L1-016, FR-§16-L4-019 | With `user_match_subjects.verification_level=manual_preview`, `ownership_verified=false`, `memory_allowed=false`, `private_chat_allowed=false`, and `share_profile_allowed=false`, attempt inserts for `mistake_pattern_occurrences`, `coach_chat_threads`, `share_links`, and account-linked paid history. Assert DB constraints reject them where schema permits constraints; otherwise assert service-layer rejection plus no durable row. |
| Source lifecycle deletion cascade | T-CC-SEC-034 | FR-CC-004, FR-§4.6-002, FR-§4.6-003, FR-§7.1-014 | Critical existing soak test: insert source -> snapshot -> derived metric -> evidence_item -> claim -> finding -> report -> chat chunk -> memory occurrence; delete the source and immediately assert `retrieval_allowed=false`, `signed_url_allowed=false`, or equivalent retrieval-disabled state at every descendant level before async hard deletion begins. |
| Completed partial without limited data | T-L3A-IT-900 | FR-§10.0-008, FR-§10.1-024, FR-§10.1-025, FR-§16-L3B-038 | Seed a multi-window VOD job where one optional/supporting window fails but the completed required window has strong evidence. Assert status/coverage represents `completed_partial=true`, `limited_data=false`, strong claims may publish from completed windows only, failed-window claims are absent, and credit acceptance follows partial-result policy. |
| Limited data without completed partial | T-L3A-IT-901 | FR-§10.0-008, FR-§10.1-024, FR-§10.3-018, FR-§16-L3B-038 | Seed a VOD job where all requested windows complete but alignment/visibility/evidence strength is weak. Assert `completed_partial=false`, `limited_data=true`, decisive claims are downgraded or blocked, and user-facing copy explains weak evidence rather than missing windows. |
| Completed partial plus limited data | T-L3A-IT-902 | FR-§10.0-008, FR-§10.1-024, FR-§10.1-025, FR-§16-L3B-038 | Seed a VOD job where at least one requested window fails and completed windows are weak. Assert both flags are represented independently, copy lists missing windows separately from evidence weakness, and credits are consumed only after explicit user acceptance of a usable limited result. |
| Layer 0-5 coherence gate | T-L5-IT-900 | FR-§16.0-025, FR-§16.0-026, FR-§16.0-027, FR-§16.0-028, FR-§18.0-014 | At the L5 gate, SQL-introspect production migrations/routes/feature flags and assert native/local capture tables (`local_capture_devices`, `local_log_sessions`, `local_log_batches`, `local_log_summaries`), full-history chat production tables (`coach_knowledge_chunks` beyond Layer 6 scope), full-game replay automation, broad dashboards, and role-expansion production paths are absent or disabled. |
| Free report cap | T-L5-UT-900 | FR-§9.2-015, FR-§5.1-010, FR-§5.1-030, FR-§5.1-031 | Generate a Free Coach Memo with many candidate findings; assert output contains exactly one primary finding, one positive behavior, one habit, and no secondary material that competes with the first habit. |
| Core report cap | T-L5-UT-901 | FR-§9.2-016, FR-§5.2-039, FR-§5.2-043, FR-§5.2-044 | Generate a Core report from enough evidence for more findings; assert the report publishes 3-6 findings at most, keeps one primary habit dominant, and moves low-impact extras into notes or suppresses them. |
| Selected-moment Pro/VOD cap | T-L5-UT-902 | FR-§9.2-018, FR-§5.3-002, FR-§5.3-017, FR-§5.3-020 | Generate a selected-moment Pro/VOD review; assert one primary clip-linked Coach Card plus only supporting notes tied to the same habit, with no role-phase/full-game expansion. |
| Full-game Pro/VOD cap | T-L9-UT-900 | FR-§9.2-019, FR-§10.6-001, FR-§10.6-009, FR-§16-L9-012 | Generate a full-game VOD notebook after Layer 9 is active; assert 10-25 grouped findings, first screen still emphasizes one habit, and every major finding has evidence, confidence, and known/inferred/unknown fields. |
| Pro/VOD weak-evidence failure despite cap | T-L9-CC-900 | FR-CC-009, FR-§9.2-019, FR-§9.8-051, FR-§9.8-054, FR-§9.8-065 | Feed 25 weak or unsupported candidate findings into a Pro/full-game report. Assert the quality gate fails or downgrades rather than publishing to satisfy the cap; caps are maximums, not targets. |
| Layer 0 pnpm scaffold install | T-L0-CT-900 | FR-§6.1-001, FR-§6.1-002, FR-§16-L0-002 | From a clean checkout, run `pnpm install` at repo root; assert a single pnpm lockfile/workspace is used and no npm/yarn/Bun lockfile is created. |
| Layer 0 uv service sync | T-L0-CT-901 | FR-§6.1-005, FR-§6.1-008, FR-§6.1-009, FR-§16-L0-002 | Run `uv sync --directory services/api`, `services/workers`, and `services/replay-renderer`; assert each service has a valid `pyproject.toml` and no competing Python dependency manager is introduced. |
| Layer 0 empty migration gate | T-L0-IT-900 | FR-§6.1-006, FR-§6.1-013, FR-§8.1-056, FR-§16-L0-008 | Apply Alembic from empty Postgres to the L0 head; assert required L0 tables/enums exist, future-layer tables do not exist, and downgrade/upgrade metadata names the L0 layer head. |
| Layer 0 web shell smoke | T-L0-E2E-900 | FR-§6.1-003, FR-§12.1-001, FR-§16-L0-003 | Start the Next.js shell and load the root page; assert a placeholder product surface renders, has no broad dashboard/native-capture affordance, and passes basic accessibility checks. |
| Layer 0 API health smoke | T-L0-IT-901 | FR-§6.1-005, FR-§14.1-001, FR-§16-L0-004 | Start FastAPI and call `/health`; assert HTTP 200, app version, DB connectivity status, Redis status, and no secret values in the payload. |
| Layer 0 pgvector deferral gate | T-L0-IT-902 | FR-§6.1-014, FR-§6.3-003, FR-ADR-013-006 | Before chat/retrieval layers, assert pgvector is absent or inert by policy; at the Layer 6 migration head, assert the extension, embedding dimension metadata, and tenant/source filters are present before vector retrieval can run. |
| Layer 0 coaching schema export gate | T-L0-CT-902 | FR-§6.1-007, FR-§7.1-017, FR-§8.2-001, FR-§8.2-044, FR-§16-L0-009 | Build `packages/coaching-schema`; assert canonical TypeScript types export, JSON Schema emits for Python validation, canonical support labels are accepted, and legacy labels are rejected. |
| Layer 0 docker compose contract | T-L0-IT-903 | FR-§6.1-013, FR-§6.1-014, FR-§6.1-016, FR-§14.7-017 | Bring up `infra/docker/docker-compose.yml`; assert Postgres, Redis, MinIO, and optional mock-render-worker health checks pass with documented ports and persistent named volumes. |
| Exhaustive not-yet-post-game compliance matrix | T-CC-CC-900 | FR-CC-001, FR-CC-006, FR-§1.0-008, FR-§1.0-009, FR-§3.5-004, FR-§9.8-060, FR-§9.9-023, FR-§14.3-025, FR-§14.6-013 | For `source_session.state in created, ingesting, unfinalized`, hit every coaching-capable endpoint and worker scheduler path: report generation, Coach Card rendering, evidence drawer, VOD/replay analysis scheduling, chat retrieval/answer, Current Habit mutation, memory promotion, share/export, and model-context assembly. Assert HTTP 4xx with `error_code=not_yet_post_game`; workers claim zero jobs; chat retrieval SQL excludes states outside `post_game_eligible`, `processing`, and `published`. |
| Missing evidence retry/downgrade flow | T-L2-IT-900 | FR-§9.8-055, FR-§9.8-070, FR-§9.8-077, FR-CC-007, FR-CC-009 | Run the quality pipeline against a candidate claim missing evidence refs; assert evidence attachment retries once, persistent quality rows record both attempts, and unsupported claims are downgraded or removed before publication. |
| Missing positive retry/limited-data flow | T-L2-IT-901 | FR-§9.8-056, FR-§9.8-074, FR-CC-009 | Run the quality pipeline with and without same-match evidenced positives; assert it uses evidenced strengths when present and marks limited_data without invented praise when absent. |
| Unsupported role/rank retry flow | T-L2-IT-902 | FR-§9.8-057, FR-§9.8-072, FR-CC-009 | Run the quality pipeline on a top/jungle/mid/ADC/support report candidate containing unsupported role/rank advice; assert only the affected module regenerates with stricter context and invalid prose cannot publish. |
| Overlong report rerank/collapse flow | T-L2-IT-903 | FR-§9.8-058, FR-§9.8-075, FR-§9.8-076 | Run the quality pipeline on an overlong report; assert low-impact findings collapse before publication and one primary habit remains dominant. |
| Live-advice fail-closed flow | T-L2-IT-904 | FR-§9.8-059, FR-§9.8-060, FR-CC-001, FR-CC-006, FR-CC-009 | Run the quality pipeline on live-advice/hidden-information/cross-user/deleted-source/alternate-MMR violations; assert fail-closed behavior and no retry until prompt/schema correction metadata exists. |
| Primary habit publication constraint | T-L2-IT-905 | FR-§9.8-007, FR-§9.8-077, FR-CC-009 | Attempt report publication with zero primary habits and with multiple primary habits; assert transaction rollback, quality-check failure row, and no published report revision. |
| Replay render alternate transition matrix | T-L3B-IT-900 | FR-§10.0-008, FR-§10.3-004, FR-§10.3-005, FR-§10.3-014, FR-§16-L3B-034 | Parametrize `leased -> failed_retryable`, `leased -> failed_final`, `* -> needs_supported_environment`, `* -> needs_user_fallback_video`, and `* -> cancel_requested -> cancelled`; assert retry, fallback, cancellation, credit, lease, and audit semantics for each state. |
| Source-deleted transition from every state | T-L3A-IT-904 | FR-CC-004, FR-§7.1-014, FR-§10.0-008, FR-§10.1-034 | For every non-terminal state in all five VOD/replay machines, delete the source and assert synchronous retrieval disablement, worker lease cancellation, signed URL revocation, evidence/write suppression, and durable `source_deleted` or `deleted` state. |
| State transition manifest sync | T-L3A-IT-905 | FR-§10.0-008 | Load the implementation transition manifest and compare it to PLAN.md §10.0 anchors; assert every transition string has one test ID and no implementation-only transition exists without a TDD row. |
| Coach Card generation latency | T-L2-PERF-900 | FR-§1.4-008, FR-§9.8-049, FR-§16-L2-001 | Generate timeline-supported Coach Cards from seeded ranked role fixtures under cassette replay; record P50/P95 end-to-end job latency and fail if the configured interactive-beta budget is exceeded. |
| Warm report page LCP | T-L2-UX-900 | FR-§12.4-018, FR-§16-L2-002 | With warm backend/cache and seeded report payload, run Playwright performance measurement and assert report-page LCP is under 2 seconds while verdict, positive behavior, and habit are visible. |
| Primary habit first viewport | T-L2-UX-901 | FR-§9.8-007, FR-§9.8-032, FR-§16-L2-002 | Render the report page at mobile and desktop widths; assert the one primary next-game habit appears with verdict and positive behavior in the first viewport before secondary material. |
| Riot 429 retry/idempotency | T-L1-IT-900 | FR-§4.2-004, FR-§14.2-006, FR-§16-L1-006 | Mock Riot 429 responses with retry headers; assert the importer backs off, preserves idempotency keys, stores one raw snapshot per payload hash, and never double-creates derived metrics or review windows. |
| VOD worker crash/resume | T-L3A-PERF-900 | FR-§10.0-004, FR-§10.0-005, FR-§10.0-006, FR-§10.1-025, FR-§14.4-007 | Kill the VOD worker mid-render or mid-segment, restart it, and assert completed segments are reused by deterministic segment key, cost is not double-counted, and partial/limited status remains accurate. |
| Cited scoped chat latency | T-L6-PERF-900 | FR-§9.9-017, FR-§9.9-020, FR-§9.9-023, FR-§16-L6-010 | Run controlled follow-up chat against scoped reviewed evidence; assert tenant/source filters execute before semantic ranking, every match-specific answer has citations, active/unfinalized chunks are excluded, and latency stays within the configured beta budget. |
| OpenAI Responses Structured Outputs contract | T-L3A-CT-900 | FR-§6.1-017, FR-§14.4.2-001, FR-§14.4.2-002, FR-ADR-013-010 | Using an OpenAI Responses API mock/cassette, send the exact structured-output request shape for observation/synthesis/evaluator calls; assert generated JSON Schema/Pydantic schemas are wire-compatible, invalid enum/evidence refs fail validation, and `prompt_version`, `model_version`, and `generator_version` are persisted with model attempt artifacts. |
| Report regeneration creates revision | T-L3A-IT-903 | FR-§8.1-055, FR-ADR-012-007, FR-§14.4.2-006 | Regenerate a report with the same `input_digest` and a newer `generator_version`; assert a new `player_match_reports` row is created with `supersedes_report_id` pointing to the old report and the old published row is not mutated in place. |
| Test ID append-only audit | T-CC-CT-900 | FR-CC-009 | Compare the current TDD test registry against the previous committed registry snapshot; assert existing test IDs are not renumbered or reused. Deprecated tests must remain with a replacement pointer instead of disappearing. |
| Layer 8 readiness gate | T-L8-PERF-900 | FR-§16-L8-017, FR-§16-L8-018, FR-§16-L8-019, FR-§16-L8-020, FR-§16-L8-021, FR-§16-L8-022, FR-§16-L8-023, FR-§16-L8-024, FR-§16-L8-025 | CI meta-test queries release metrics and gate artifacts for all nine Layer 8 entry criteria, writes `tests/shared/manifests/layer_8_readiness.yaml` with one pass/fail record per FR, and blocks L8 work until every criterion is true. |

## Requirement-Level Test Registry

This registry is intentionally verbose: downstream strategy and beads can reference any row without re-reading the whole plan.

| Test ID | Layer | Kind | CI Tier | FR Trace | Title | Intent / Required Assertion |
|---|---|---|---|---|---|---|
| T-L2-UX-001 | L2 | UX | T1 | FR-§1.0-001 | Requirement acceptance: FR-§1.0-001 | Identify the highest-impact mistake or coaching moment in the reviewed match. |
| T-L2-UT-001 | L2 | UT | T1 | FR-§1.0-002 | Requirement acceptance: FR-§1.0-002 | Explain why that moment mattered. |
| T-L2-UT-002 | L2 | UT | T1 | FR-§1.0-003 | Requirement acceptance: FR-§1.0-003 | Show the better alternative. |
| T-L2-UT-003 | L2 | UT | T1 | FR-§1.0-004 | Requirement acceptance: FR-§1.0-004 | Highlight one good decision or repeatable strength. |
| T-L2-UX-002 | L2 | UX | T1 | FR-§1.0-005 | Requirement acceptance: FR-§1.0-005 | Turn the review into one next-game habit. |
| T-L2-UT-004 | L2 | UT | T1 | FR-§1.0-006 | Requirement acceptance: FR-§1.0-006 | Track whether that habit improves across later matches. |
| T-L2-UX-003 | L2 | UX | T1 | FR-§1.0-007 | Requirement acceptance: FR-§1.0-007 | Offer richer analysis only after the reviewed-moment habit loop is working. |
| T-L2-UT-005 | L2 | UT | T1 | FR-§1.0-008 | Requirement acceptance: FR-§1.0-008 | A match-specific coaching output is post-game only if the match has ended, any replay/VOD source is finalized, and the backend has marked the source as eligible for post-game analysis. |
| T-L2-UX-004 | L2 | UX | T1 | FR-§1.0-009 | Requirement acceptance: FR-§1.0-009 | During an active match, the product may show capture/logging status only. It must not show game-session-specific stats, recommendations, warnings, matchup prompts, objective calls, enemy tracking, report previews, or chat answers about the active match. |
| T-L2-CC-001 | L2 | CC | T1 | FR-§1.0-010 | Requirement acceptance: FR-§1.0-010 | Historical coaching content must not be pushed as an alert during a live match. |
| T-L2-UT-006 | L2 | UT | T1 | FR-§1.0-011 | Requirement acceptance: FR-§1.0-011 | Faster MVP and iteration. |
| T-L2-UX-005 | L2 | UX | T1 | FR-§1.0-012 | Requirement acceptance: FR-§1.0-012 | Lower user friction because there is no install requirement. |
| T-L2-SEC-001 | L2 | SEC | T2/T3 | FR-§1.0-013 | Requirement acceptance: FR-§1.0-013 | Easier billing, onboarding, account management, dashboards, reports, chat, and VOD upload. |
| T-L2-SEC-002 | L2 | SEC | T2/T3 | FR-§1.0-014 | Requirement acceptance: FR-§1.0-014 | Easier sharing/exporting of reports. |
| T-L2-UX-006 | L2 | UX | T1 | FR-§1.0-015 | Requirement acceptance: FR-§1.0-015 | Better fit for the core product thesis: post-game review, evidence, mistake memory, and follow-up questions. |
| T-L2-CC-002 | L2 | CC | T1 | FR-§1.0-016 | Requirement acceptance: FR-§1.0-016 | Verified Riot account linking, or clearly labeled manual Riot ID lookup preview during prototype. |
| T-L2-IT-001 | L2 | IT | T2/T3 | FR-§1.0-017 | Requirement acceptance: FR-§1.0-017 | Match history import. |
| T-L2-UX-007 | L2 | UX | T1 | FR-§1.0-018 | Requirement acceptance: FR-§1.0-018 | Candidate review-window selection from match and timeline data. |
| T-L2-UT-007 | L2 | UT | T1 | FR-§1.0-019 | Requirement acceptance: FR-§1.0-019 | Evidence-backed post-game Coach Cards and reports. |
| T-L2-UX-008 | L2 | UX | T1 | FR-§1.0-020 | Requirement acceptance: FR-§1.0-020 | CS/min, build, rune, matchup, win-condition, and role analysis. |
| T-L2-UT-008 | L2 | UT | T1 | FR-§1.0-021 | Requirement acceptance: FR-§1.0-021 | Mistake memory. |
| T-L2-UT-009 | L2 | UT | T1 | FR-§1.0-022 | Requirement acceptance: FR-§1.0-022 | Habit attempts across later matches. |
| T-L2-UX-009 | L2 | UX | T1 | FR-§1.0-023 | Requirement acceptance: FR-§1.0-023 | Scoped follow-up over reviewed moments and reviewed games. |
| T-L2-IT-002 | L2 | IT | T2/T3 | FR-§1.0-024 | Requirement acceptance: FR-§1.0-024 | Fallback video upload. |
| T-L2-IT-003 | L2 | IT | T2/T3 | FR-§1.0-025 | Requirement acceptance: FR-§1.0-025 | \`.rofl\` replay upload/selection as the user-facing replay input. |
| T-L2-UT-010 | L2 | UT | T1 | FR-§1.0-026 | Requirement acceptance: FR-§1.0-026 | Timestamped VOD-sourced findings after backend processing. |
| T-L2-UX-010 | L2 | UX | T1 | FR-§1.0-027 | Requirement acceptance: FR-§1.0-027 | Current Habit and, later, progress views. |
| T-L2-SEC-003 | L2 | SEC | T2/T3 | FR-§1.0-028 | Requirement acceptance: FR-§1.0-028 | Subscriptions and billing after the monetized beta begins. |
| T-L2-UT-011 | L2 | UT | T1 | FR-§1.0-029 | Requirement acceptance: FR-§1.0-029 | Launch League locally. |
| T-L2-UT-012 | L2 | UT | T1 | FR-§1.0-030 | Requirement acceptance: FR-§1.0-030 | Call local \`127.0.0.1\` League endpoints. |
| T-L2-PERF-001 | L2 | PERF | T4 | FR-§1.0-031 | Requirement acceptance: FR-§1.0-031 | Manage replay codecs, capture settings, or local output paths. |
| T-L2-UT-013 | L2 | UT | T1 | FR-§1.0-032 | Requirement acceptance: FR-§1.0-032 | Ask users to manually convert or record \`.rofl\` files. |
| T-L2-IT-004 | L2 | IT | T2/T3 | FR-§1.0-033 | Requirement acceptance: FR-§1.0-033 | Rendering uploaded \`.rofl\` files into watchable video by running compatible League client environments in controlled worker infrastructure. |
| T-L2-PERF-002 | L2 | PERF | T4 | FR-§1.0-034 | Requirement acceptance: FR-§1.0-034 | Controlling replay playback and recording selected WebM/MP4 windows through the replay-capable game client environment. |
| T-L2-IT-005 | L2 | IT | T2/T3 | FR-§1.0-035 | Requirement acceptance: FR-§1.0-035 | Managing patch/client compatibility, render retries, output encoding, object-storage upload, and failure states. |
| T-L2-UX-011 | L2 | UX | T1 | FR-§1.0-036 | Requirement acceptance: FR-§1.0-036 | Keeping the web user experience simple: upload replay, wait for processing, view clip-linked coaching. |
| T-L2-UT-014 | L2 | UT | T1 | FR-§1.0-037 | Requirement acceptance: FR-§1.0-037 | The MVP must be web-first. |
| T-L2-PERF-003 | L2 | PERF | T4 | FR-§1.0-038 | Requirement acceptance: FR-§1.0-038 | A backend replay-rendering service starts as a Layer 3 private render canary because \`.rofl\` replay rendering is essential to the premium coaching promise, but broad replay-render availability is not assumed until render success, patch rollover, policy, cost |
| T-L2-CT-001 | L2 | CT | T2/T3 | FR-§1.0-039 | Requirement acceptance: FR-§1.0-039 | The public contract must be stable before render hosting is fully proven: users upload \`.rofl\`, the backend creates replay/render/VOD jobs, private object storage owns artifacts, and technical failures restore review units instead of becoming user homework. |
| T-L2-PERF-004 | L2 | PERF | T4 | FR-§1.0-040 | Requirement acceptance: FR-§1.0-040 | The first render canary is current-patch, selected-window, one-region or one-environment, low-concurrency, and non-SLA. Broader patch coverage, multi-window bundles, full-game rendering, and paid availability wait until the canary proves reliability. |
| T-L2-UX-012 | L2 | UX | T1 | FR-§1.0-041 | Requirement acceptance: FR-§1.0-041 | Optional native/local capture work starts only after the web app proves the evidence-backed coaching loop, replay-rendered VOD demand, and repeat review behavior have value. |
| T-L2-SEC-004 | L2 | SEC | T2/T3 | FR-§1.0-042 | Requirement acceptance: FR-§1.0-042 | Reports, chat, billing, replay upload, render progress, and coaching remain web-owned. |
| T-L2-UT-015 | L2 | UT | T1 | FR-§1.1-001 | Requirement acceptance: FR-§1.1-001 | What happened. |
| T-L2-UT-016 | L2 | UT | T1 | FR-§1.1-002 | Requirement acceptance: FR-§1.1-002 | Why it mattered. |
| T-L2-UT-017 | L2 | UT | T1 | FR-§1.1-003 | Requirement acceptance: FR-§1.1-003 | What the player should have done instead. |
| T-L2-UT-018 | L2 | UT | T1 | FR-§1.1-004 | Requirement acceptance: FR-§1.1-004 | What evidence supports that conclusion. |
| T-L2-UT-019 | L2 | UT | T1 | FR-§1.1-005 | Requirement acceptance: FR-§1.1-005 | What the player did well. |
| T-L2-UT-020 | L2 | UT | T1 | FR-§1.1-006 | Requirement acceptance: FR-§1.1-006 | What one habit to practice next. |
| T-L2-UT-021 | L2 | UT | T1 | FR-§1.1-007 | Requirement acceptance: FR-§1.1-007 | Whether this is a recurring pattern across games. |
| T-L2-UX-013 | L2 | UX | T1 | FR-§1.1-008 | Requirement acceptance: FR-§1.1-008 | Generic companion-app features should be implemented only when they help choose, explain, verify, or remember reviewed moments. Match lists, CS charts, build/rune notes, timelines, dashboards, and chat are supporting evidence surfaces, not independent product  |
| T-L2-UX-014 | L2 | UX | T1 | FR-§1.2-001 | Requirement acceptance: FR-§1.2-001 | Reviewed moment first. |
| T-L2-UT-022 | L2 | UT | T1 | FR-§1.2-002 | Requirement acceptance: FR-§1.2-002 | The first shippable product should produce one specific coaching moment, not a broad report. |
| T-L2-UT-023 | L2 | UT | T1 | FR-§1.2-003 | Requirement acceptance: FR-§1.2-003 | A meaningful coaching moment includes evidence, why it mattered, a better play, one positive behavior, and one next-game habit. |
| T-L2-UT-024 | L2 | UT | T1 | FR-§1.2-004 | Requirement acceptance: FR-§1.2-004 | If video is missing, the product should say exactly what it can and cannot know. |
| T-L2-UT-025 | L2 | UT | T1 | FR-§1.2-005 | Requirement acceptance: FR-§1.2-005 | Evidence-grounded feedback. |
| T-L2-UT-026 | L2 | UT | T1 | FR-§1.2-006 | Requirement acceptance: FR-§1.2-006 | Every meaningful coaching claim should cite match timeline events, VOD timestamps, local logs, report findings, or known champion/matchup knowledge. |
| T-L2-UT-027 | L2 | UT | T1 | FR-§1.2-007 | Requirement acceptance: FR-§1.2-007 | The product should label claims with canonical support labels: \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, \`knowledge_based\`, or \`limited_data\`. |
| T-L2-UT-028 | L2 | UT | T1 | FR-§1.2-008 | Requirement acceptance: FR-§1.2-008 | Post-game-first trust. |
| T-L2-CC-003 | L2 | CC | T1 | FR-§1.2-009 | Requirement acceptance: FR-§1.2-009 | Many AI competitors lean into live advice. This product should own serious post-game review. |
| T-L2-UX-015 | L2 | UX | T1 | FR-§1.2-010 | Requirement acceptance: FR-§1.2-010 | The player plays the game, then the coach reviews it. |
| T-L2-UT-029 | L2 | UT | T1 | FR-§1.2-011 | Requirement acceptance: FR-§1.2-011 | VOD-first premium value. |
| T-L2-UX-016 | L2 | UX | T1 | FR-§1.2-012 | Requirement acceptance: FR-§1.2-012 | Stat analysis is the baseline. VOD review is the emotional core and premium differentiator. |
| T-L2-UT-030 | L2 | UT | T1 | FR-§1.2-013 | Requirement acceptance: FR-§1.2-013 | The highest-value user moment should be: "This coach actually saw my game." |
| T-L2-UX-017 | L2 | UX | T1 | FR-§1.2-014 | Requirement acceptance: FR-§1.2-014 | The MVP should support selected-moment replay rendering from \`.rofl\` before broad full-game VOD. Fallback video upload is optional for the same selected-window scope, not the core consumer workflow. |
| T-L2-UT-031 | L2 | UT | T1 | FR-§1.2-015 | Requirement acceptance: FR-§1.2-015 | Mistake memory. |
| T-L2-UT-032 | L2 | UT | T1 | FR-§1.2-016 | Requirement acceptance: FR-§1.2-016 | The app should remember repeated patterns across games and surface them as improvement themes. |
| T-L2-UT-033 | L2 | UT | T1 | FR-§1.2-017 | Requirement acceptance: FR-§1.2-017 | Example: "This is your fourth death within 60 seconds before dragon in the last nine ranked games." |
| T-L2-UT-034 | L2 | UT | T1 | FR-§1.2-018 | Requirement acceptance: FR-§1.2-018 | One-habit practice loop. |
| T-L2-UT-035 | L2 | UT | T1 | FR-§1.2-019 | Requirement acceptance: FR-§1.2-019 | Every Coach Card and report should reduce complexity into one primary next-game habit and one positive behavior to keep repeating. |
| T-L2-UX-018 | L2 | UX | T1 | FR-§1.2-020 | Requirement acceptance: FR-§1.2-020 | A secondary habit may appear in deeper paid reviews, but it must not compete with the primary habit. |
| T-L2-UX-019 | L2 | UX | T1 | FR-§1.2-021 | Requirement acceptance: FR-§1.2-021 | Reviewed-game chat. |
| T-L2-UX-020 | L2 | UX | T1 | FR-§1.2-022 | Requirement acceptance: FR-§1.2-022 | The chatbot should not be a generic League chatbot. It should answer questions about games the system reviewed, with citations. |
| T-L2-UT-036 | L2 | UT | T1 | FR-§1.2-023 | Requirement acceptance: FR-§1.2-023 | Coaching quality gates. |
| T-L2-UT-037 | L2 | UT | T1 | FR-§1.2-024 | Requirement acceptance: FR-§1.2-024 | Reports should fail internal validation if they are generic, unsupported, not role-specific, or missing actionable next steps. |
| T-L2-UT-038 | L2 | UT | T1 | FR-§1.3-001 | Requirement acceptance: FR-§1.3-001 | What should I work on next? |
| T-L2-UT-039 | L2 | UT | T1 | FR-§1.3-002 | Requirement acceptance: FR-§1.3-002 | Why does it matter? |
| T-L2-UT-040 | L2 | UT | T1 | FR-§1.3-003 | Requirement acceptance: FR-§1.3-003 | What evidence supports it? |
| T-L2-UT-041 | L2 | UT | T1 | FR-§1.3-004 | Requirement acceptance: FR-§1.3-004 | What should I repeat next game? |
| T-L2-UT-042 | L2 | UT | T1 | FR-§1.3-005 | Requirement acceptance: FR-§1.3-005 | Coach verdict. |
| T-L2-UT-043 | L2 | UT | T1 | FR-§1.3-006 | Requirement acceptance: FR-§1.3-006 | One primary next-game habit. |
| T-L2-UT-044 | L2 | UT | T1 | FR-§1.3-007 | Requirement acceptance: FR-§1.3-007 | Evidence-backed high-impact moments. |
| T-L2-UT-045 | L2 | UT | T1 | FR-§1.3-008 | Requirement acceptance: FR-§1.3-008 | Positive reinforcement. |
| T-L2-UT-046 | L2 | UT | T1 | FR-§1.3-009 | Requirement acceptance: FR-§1.3-009 | Detailed metrics and timelines as supporting shelves. |
| T-L2-UT-047 | L2 | UT | T1 | FR-§1.3-010 | Requirement acceptance: FR-§1.3-010 | Scoped follow-up questions. |
| T-L2-UX-021 | L2 | UX | T1 | FR-§1.3-011 | Requirement acceptance: FR-§1.3-011 | "Report" is acceptable for technical objects and navigation. |
| T-L2-UX-022 | L2 | UX | T1 | FR-§1.3-012 | Requirement acceptance: FR-§1.3-012 | "Coach Notebook", "Match Notebook", "Reviewed Match", "Film Review", and "Habit Ledger" are useful product-language candidates where they make the experience feel coached rather than analytical. |
| T-L2-UX-023 | L2 | UX | T1 | FR-§1.3-013 | Requirement acceptance: FR-§1.3-013 | The post-review home is Current Habit, not a generic dashboard or report archive. |
| T-L2-UX-024 | L2 | UX | T1 | FR-§1.3-014 | Requirement acceptance: FR-§1.3-014 | Above-the-fold product language should emphasize verdict, cue, reviewed moment, evidence, and limits before metrics, shelves, filters, or upgrade copy. |
| T-L2-UX-025 | L2 | UX | T1 | FR-§1.4-001 | Requirement acceptance: FR-§1.4-001 | They are excellent at convenience, stats, builds, runes, overlays, and scouting. |
| T-L2-UX-026 | L2 | UX | T1 | FR-§1.4-002 | Requirement acceptance: FR-§1.4-002 | We should beat them on post-game interpretation, evidence, VOD review, recurring mistake memory, and follow-up coaching. |
| T-L2-CC-004 | L2 | CC | T1 | FR-§1.4-003 | Requirement acceptance: FR-§1.4-003 | They are more focused on live/pre-game guidance. |
| T-L2-CC-005 | L2 | CC | T1 | FR-§1.4-004 | Requirement acceptance: FR-§1.4-004 | We should beat them on trust, post-game depth, VOD evidence, long-term habit formation, and compliance-safe positioning. |
| T-L2-UT-048 | L2 | UT | T1 | FR-§1.4-005 | Requirement acceptance: FR-§1.4-005 | They validate the category. |
| T-L2-CC-006 | L2 | CC | T1 | FR-§1.4-006 | Requirement acceptance: FR-§1.4-006 | We should beat them by combining VOD review, server-rendered replay evidence, Riot timeline analysis, reviewed-game chat, mistake memory, and a polished coaching product. |
| T-L2-UT-049 | L2 | UT | T1 | FR-§1.4-007 | Requirement acceptance: FR-§1.4-007 | They are the quality benchmark. |
| T-L2-PERF-005 | L2 | PERF | T4 | FR-§1.4-008 | Requirement acceptance: FR-§1.4-008 | We should beat them on speed, cost, availability, searchable memory, and repeatability. |
| T-L2-UX-027 | L2 | UX | T1 | FR-§1.4-009 | Requirement acceptance: FR-§1.4-009 | The product should remain AI-first; no human coaching package is planned for the build. |
| T-L2-UT-050 | L2 | UT | T1 | FR-§2.0-001 | Requirement acceptance: FR-§2.0-001 | Coach verdict. |
| T-L2-UX-028 | L2 | UX | T1 | FR-§2.0-002 | Requirement acceptance: FR-§2.0-002 | Timestamp or review window. |
| T-L2-UT-051 | L2 | UT | T1 | FR-§2.0-003 | Requirement acceptance: FR-§2.0-003 | What happened. |
| T-L2-UT-052 | L2 | UT | T1 | FR-§2.0-004 | Requirement acceptance: FR-§2.0-004 | Why it mattered. |
| T-L2-UT-053 | L2 | UT | T1 | FR-§2.0-005 | Requirement acceptance: FR-§2.0-005 | Better play. |
| T-L2-UT-054 | L2 | UT | T1 | FR-§2.0-006 | Requirement acceptance: FR-§2.0-006 | One positive behavior to repeat. |
| T-L2-UT-055 | L2 | UT | T1 | FR-§2.0-007 | Requirement acceptance: FR-§2.0-007 | One next-game habit. |
| T-L2-UT-056 | L2 | UT | T1 | FR-§2.0-008 | Requirement acceptance: FR-§2.0-008 | Evidence references. |
| T-L2-UT-057 | L2 | UT | T1 | FR-§2.0-009 | Requirement acceptance: FR-§2.0-009 | Support label and confidence. |
| T-L2-UT-058 | L2 | UT | T1 | FR-§2.0-010 | Requirement acceptance: FR-§2.0-010 | Known-vs-inferred limits. |
| T-L2-UX-029 | L2 | UX | T1 | FR-§2.0-011 | Requirement acceptance: FR-§2.0-011 | A Coach Card is not publishable unless it has exactly one reviewed moment, one verdict, one primary improvement, one evidenced or conservatively evidenced positive behavior, one next-game habit, evidence refs, support labels, and known/inferred/unknown limits. |
| T-L2-UT-059 | L2 | UT | T1 | FR-§2.0-012 | Requirement acceptance: FR-§2.0-012 | Support labels and evidence compatibility must exist at the claim level, not only at the finding or report level. |
| T-L2-UX-030 | L2 | UX | T1 | FR-§2.0-013 | Requirement acceptance: FR-§2.0-013 | A finding may contain multiple claims with different evidence requirements. |
| T-L2-IT-006 | L2 | IT | T2/T3 | FR-§2.0-014 | Requirement acceptance: FR-§2.0-014 | Timeline-only Coach Cards must not claim wave state, spacing, target selection, mechanics, cooldown trading, camera/map awareness, intent, comms, or hidden enemy information. |
| T-L2-UX-031 | L2 | UX | T1 | FR-§2.0-015 | Requirement acceptance: FR-§2.0-015 | Replay-rendered VOD can confirm world state and visible gameplay actions, but it cannot by itself confirm the player's original camera awareness, cursor attention, comms, or intent. Camera-awareness and screen-attention claims require uploaded player-POV evide |
| T-L2-IT-007 | L2 | IT | T2/T3 | FR-§2.0-016 | Requirement acceptance: FR-§2.0-016 | Jungle, support, mid, top, ARAM, normals, flex queue, and Clash as primary supported experiences. |
| T-L2-UX-032 | L2 | UX | T1 | FR-§2.0-017 | Requirement acceptance: FR-§2.0-017 | Master+ players who require high-specificity VOD reasoning immediately. |
| T-L2-CC-007 | L2 | CC | T1 | FR-§2.0-018 | Requirement acceptance: FR-§2.0-018 | Users primarily seeking builds, runes, scouting, overlays, or live help. |
| T-L2-UX-033 | L2 | UX | T1 | FR-§2.0-019 | Requirement acceptance: FR-§2.0-019 | Users who want full-game VOD review as the first experience. |
| T-L2-UT-060 | L2 | UT | T1 | FR-§2.0-020 | Requirement acceptance: FR-§2.0-020 | Users whose main comparison point is a general League chatbot. |
| T-L2-UT-061 | L2 | UT | T1 | FR-§2.0-021 | Requirement acceptance: FR-§2.0-021 | Death before objective. |
| T-L2-UT-062 | L2 | UT | T1 | FR-§2.0-022 | Requirement acceptance: FR-§2.0-022 | Unsafe damage window or front-line positioning. |
| T-L2-UT-063 | L2 | UT | T1 | FR-§2.0-023 | Requirement acceptance: FR-§2.0-023 | Farm drop after lane phase. |
| T-L2-UT-064 | L2 | UT | T1 | FR-§2.0-024 | Requirement acceptance: FR-§2.0-024 | Bad reset or unspent gold before a fight. |
| T-L2-UT-065 | L2 | UT | T1 | FR-§2.0-025 | Requirement acceptance: FR-§2.0-025 | Positive disciplined fight entry. |
| T-L2-UT-066 | L2 | UT | T1 | FR-§2.1-001 | Requirement acceptance: FR-§2.1-001 | Major mistakes, not every tiny input error. |
| T-L2-UT-067 | L2 | UT | T1 | FR-§2.1-002 | Requirement acceptance: FR-§2.1-002 | Timestamped feedback. |
| T-L2-UX-034 | L2 | UX | T1 | FR-§2.1-003 | Requirement acceptance: FR-§2.1-003 | Wave management review. |
| T-L2-UX-035 | L2 | UX | T1 | FR-§2.1-004 | Requirement acceptance: FR-§2.1-004 | Spacing and trading review. |
| T-L2-UT-068 | L2 | UT | T1 | FR-§2.1-005 | Requirement acceptance: FR-§2.1-005 | Cooldown and summoner spell usage. |
| T-L2-UT-069 | L2 | UT | T1 | FR-§2.1-006 | Requirement acceptance: FR-§2.1-006 | Jungle tracking and map awareness. |
| T-L2-UT-070 | L2 | UT | T1 | FR-§2.1-007 | Requirement acceptance: FR-§2.1-007 | Roam and reset timing. |
| T-L2-UT-071 | L2 | UT | T1 | FR-§2.1-008 | Requirement acceptance: FR-§2.1-008 | Objective setup. |
| T-L2-UT-072 | L2 | UT | T1 | FR-§2.1-009 | Requirement acceptance: FR-§2.1-009 | Teamfight positioning and target selection. |
| T-L2-UT-073 | L2 | UT | T1 | FR-§2.1-010 | Requirement acceptance: FR-§2.1-010 | Positive feedback for good play. |
| T-L2-UT-074 | L2 | UT | T1 | FR-§2.1-011 | Requirement acceptance: FR-§2.1-011 | Improvement priorities. |
| T-L2-SEC-005 | L2 | SEC | T2/T3 | FR-§2.1-012 | Requirement acceptance: FR-§2.1-012 | Exportable coaching report. |
| T-L2-UX-036 | L2 | UX | T1 | FR-§2.1-013 | Requirement acceptance: FR-§2.1-013 | Replay-rendered reviewed moment: the user provides a \`.rofl\` replay through the web app and backend render workers turn the selected window into reviewable video. |
| T-L2-UX-037 | L2 | UX | T1 | FR-§2.1-014 | Requirement acceptance: FR-§2.1-014 | Reviewed-moment review: one user-selected or system-selected clip/window tied to a specific Coach Card. |
| T-L2-UX-038 | L2 | UX | T1 | FR-§2.1-015 | Requirement acceptance: FR-§2.1-015 | Selected-moment review: deaths, objective fights, brief trade/reset windows tied to one Coach Card, and major throws. |
| T-L2-UX-039 | L2 | UX | T1 | FR-§2.1-016 | Requirement acceptance: FR-§2.1-016 | Full-game review: a complete timeline of the match with categorized coaching notes. |
| T-L2-UT-075 | L2 | UT | T1 | FR-§2.2-001 | Requirement acceptance: FR-§2.2-001 | Deaths before objective setup. |
| T-L2-SEC-006 | L2 | SEC | T2/T3 | FR-§2.2-002 | Requirement acceptance: FR-§2.2-002 | Unspent gold before key fights. |
| T-L2-SEC-007 | L2 | SEC | T2/T3 | FR-§2.2-003 | Requirement acceptance: FR-§2.2-003 | CS/min and farm retention by phase. |
| T-L2-UT-076 | L2 | UT | T1 | FR-§2.2-004 | Requirement acceptance: FR-§2.2-004 | Fight/death timing around major swings. |
| T-L2-UT-077 | L2 | UT | T1 | FR-§2.2-005 | Requirement acceptance: FR-§2.2-005 | Basic role/champion context. |
| T-L2-UT-078 | L2 | UT | T1 | FR-§2.2-006 | Requirement acceptance: FR-§2.2-006 | Positive repeatable behaviors. |
| T-L2-UT-079 | L2 | UT | T1 | FR-§2.2-007 | Requirement acceptance: FR-§2.2-007 | CS per minute and CS drop-off windows. |
| T-L2-UT-080 | L2 | UT | T1 | FR-§2.2-008 | Requirement acceptance: FR-§2.2-008 | Gold and XP trends. |
| T-L2-UT-081 | L2 | UT | T1 | FR-§2.2-009 | Requirement acceptance: FR-§2.2-009 | Death timing and death quality. |
| T-L2-UT-082 | L2 | UT | T1 | FR-§2.2-010 | Requirement acceptance: FR-§2.2-010 | Recall and item-spike timing. |
| T-L2-UT-083 | L2 | UT | T1 | FR-§2.2-011 | Requirement acceptance: FR-§2.2-011 | Vision contribution and ward timing. |
| T-L2-UT-084 | L2 | UT | T1 | FR-§2.2-012 | Requirement acceptance: FR-§2.2-012 | Objective participation and setup. |
| T-L2-UT-085 | L2 | UT | T1 | FR-§2.2-013 | Requirement acceptance: FR-§2.2-013 | Laning outcomes. |
| T-L2-UT-086 | L2 | UT | T1 | FR-§2.2-014 | Requirement acceptance: FR-§2.2-014 | Side-lane assignments where inferable. |
| T-L2-UT-087 | L2 | UT | T1 | FR-§2.2-015 | Requirement acceptance: FR-§2.2-015 | Champion-specific benchmarks. |
| T-L2-UT-088 | L2 | UT | T1 | FR-§2.2-016 | Requirement acceptance: FR-§2.2-016 | Role-specific patterns. |
| T-L2-UT-089 | L2 | UT | T1 | FR-§2.2-017 | Requirement acceptance: FR-§2.2-017 | Long-term mistake trends. |
| T-L2-UT-090 | L2 | UT | T1 | FR-§2.3-001 | Requirement acceptance: FR-§2.3-001 | Death before objective. |
| T-L2-UT-091 | L2 | UT | T1 | FR-§2.3-002 | Requirement acceptance: FR-§2.3-002 | Unsafe damage window or front-line positioning. |
| T-L2-UT-092 | L2 | UT | T1 | FR-§2.3-003 | Requirement acceptance: FR-§2.3-003 | Farm drop after lane phase. |
| T-L2-UT-093 | L2 | UT | T1 | FR-§2.3-004 | Requirement acceptance: FR-§2.3-004 | Bad reset or unspent gold before fight. |
| T-L2-UT-094 | L2 | UT | T1 | FR-§2.3-005 | Requirement acceptance: FR-§2.3-005 | Positive disciplined fight entry. |
| T-L2-UT-095 | L2 | UT | T1 | FR-§2.3-006 | Requirement acceptance: FR-§2.3-006 | Deaths before objectives. |
| T-L2-UT-096 | L2 | UT | T1 | FR-§2.3-007 | Requirement acceptance: FR-§2.3-007 | Late recalls before dragon, grubs, herald, or baron. |
| T-L2-UT-097 | L2 | UT | T1 | FR-§2.3-008 | Requirement acceptance: FR-§2.3-008 | CS/min drop-off after lane phase. |
| T-L2-UT-098 | L2 | UT | T1 | FR-§2.3-009 | Requirement acceptance: FR-§2.3-009 | Repeated suboptimal item purchases. |
| T-L2-UT-099 | L2 | UT | T1 | FR-§2.3-010 | Requirement acceptance: FR-§2.3-010 | Rune choices that do not match matchup or role. |
| T-L2-UT-100 | L2 | UT | T1 | FR-§2.3-011 | Requirement acceptance: FR-§2.3-011 | Jungler pathing away from the actual win condition. |
| T-L2-IT-008 | L2 | IT | T2/T3 | FR-§2.3-012 | Requirement acceptance: FR-§2.3-012 | Laner roams on bad wave states. |
| T-L2-UT-101 | L2 | UT | T1 | FR-§2.3-013 | Requirement acceptance: FR-§2.3-013 | ADC teamfight positioning too far forward. |
| T-L2-IT-009 | L2 | IT | T2/T3 | FR-§2.3-014 | Requirement acceptance: FR-§2.3-014 | Support roams without wave crash or recall sync. |
| T-L2-UT-102 | L2 | UT | T1 | FR-§2.3-015 | Requirement acceptance: FR-§2.3-015 | Poor side-lane assignments. |
| T-L2-UT-103 | L2 | UT | T1 | FR-§2.3-016 | Requirement acceptance: FR-§2.3-016 | Bad face-checking habits. |
| T-L2-UT-104 | L2 | UT | T1 | FR-§2.3-017 | Requirement acceptance: FR-§2.3-017 | Good repeated habits worth reinforcing. |
| T-L2-UT-105 | L2 | UT | T1 | FR-§2.3-018 | Requirement acceptance: FR-§2.3-018 | Current focus habit. |
| T-L2-UX-040 | L2 | UX | T1 | FR-§2.3-019 | Requirement acceptance: FR-§2.3-019 | Secondary habit where the review is deep enough to support it. |
| T-L2-UT-106 | L2 | UT | T1 | FR-§2.3-020 | Requirement acceptance: FR-§2.3-020 | Positive behavior to repeat. |
| T-L2-UT-107 | L2 | UT | T1 | FR-§2.3-021 | Requirement acceptance: FR-§2.3-021 | Evidence from recent games. |
| T-L2-UT-108 | L2 | UT | T1 | FR-§2.3-022 | Requirement acceptance: FR-§2.3-022 | Progress over time. |
| T-L2-UT-109 | L2 | UT | T1 | FR-§2.3-023 | Requirement acceptance: FR-§2.3-023 | Attempt status across the next three ranked games. |
| T-L2-UT-110 | L2 | UT | T1 | FR-§2.3-024 | Requirement acceptance: FR-§2.3-024 | One active habit. |
| T-L2-UT-111 | L2 | UT | T1 | FR-§2.3-025 | Requirement acceptance: FR-§2.3-025 | One committed cue. |
| T-L2-UT-112 | L2 | UT | T1 | FR-§2.3-026 | Requirement acceptance: FR-§2.3-026 | Three attempt slots tied to later ranked games. |
| T-L2-UT-113 | L2 | UT | T1 | FR-§2.3-027 | Requirement acceptance: FR-§2.3-027 | Evidence-safe statuses: \`not_observed\`, \`succeeded\`, \`repeated\`, \`unclear\`, and \`needs_vod\`. |
| T-L2-UT-114 | L2 | UT | T1 | FR-§2.3-028 | Requirement acceptance: FR-§2.3-028 | User feedback on findings: \`useful\`, \`obvious\`, \`wrong\`, \`too_generic\`, \`needs_video\`, and \`not_actionable\`. |
| T-L2-UT-115 | L2 | UT | T1 | FR-§2.4-001 | Requirement acceptance: FR-§2.4-001 | "Why did we lose this game?" |
| T-L2-UT-116 | L2 | UT | T1 | FR-§2.4-002 | Requirement acceptance: FR-§2.4-002 | "Was my second death avoidable?" |
| T-L2-UX-041 | L2 | UX | T1 | FR-§2.4-003 | Requirement acceptance: FR-§2.4-003 | "Was my build wrong?" |
| T-L2-UT-117 | L2 | UT | T1 | FR-§2.4-004 | Requirement acceptance: FR-§2.4-004 | "What was our win condition?" |
| T-L2-UT-118 | L2 | UT | T1 | FR-§2.4-005 | Requirement acceptance: FR-§2.4-005 | "What should I have done before third dragon?" |
| T-L2-UT-119 | L2 | UT | T1 | FR-§2.4-006 | Requirement acceptance: FR-§2.4-006 | "Compare this Jinx game to my last five Jinx games." |
| T-L2-UT-120 | L2 | UT | T1 | FR-§2.4-007 | Requirement acceptance: FR-§2.4-007 | "What did I actually do well?" |
| T-L2-UT-121 | L2 | UT | T1 | FR-§2.4-008 | Requirement acceptance: FR-§2.4-008 | Direct answer. |
| T-L2-UT-122 | L2 | UT | T1 | FR-§2.4-009 | Requirement acceptance: FR-§2.4-009 | Evidence citations. |
| T-L2-UT-123 | L2 | UT | T1 | FR-§2.4-010 | Requirement acceptance: FR-§2.4-010 | Confidence. |
| T-L2-UT-124 | L2 | UT | T1 | FR-§2.4-011 | Requirement acceptance: FR-§2.4-011 | What is known vs inferred. |
| T-L2-UT-125 | L2 | UT | T1 | FR-§2.4-012 | Requirement acceptance: FR-§2.4-012 | A next-game practice habit when relevant. |
| T-CC-UT-001 | CC | UT | T1 | FR-§3.1-001 | Requirement acceptance: FR-§3.1-001 | Self-improvement software. |
| T-CC-UT-002 | CC | UT | T1 | FR-§3.1-002 | Requirement acceptance: FR-§3.1-002 | Post-game training. |
| T-CC-UT-003 | CC | UT | T1 | FR-§3.1-003 | Requirement acceptance: FR-§3.1-003 | Match history analysis. |
| T-CC-UX-001 | CC | UX | T1 | FR-§3.1-004 | Requirement acceptance: FR-§3.1-004 | Optional VOD review. |
| T-CC-UT-004 | CC | UT | T1 | FR-§3.1-005 | Requirement acceptance: FR-§3.1-005 | Transformative coaching content. |
| T-CC-CC-001 | CC | CC | T1 | FR-§3.2-001 | Requirement acceptance: FR-§3.2-001 | Live tactical calls like "go dragon now", "ward here now", "fight now", "enemy jungler is here". |
| T-CC-UT-005 | CC | UT | T1 | FR-§3.2-002 | Requirement acceptance: FR-§3.2-002 | Game-session-specific information previously unknown to the player. |
| T-CC-UX-002 | CC | UX | T1 | FR-§3.2-003 | Requirement acceptance: FR-§3.2-003 | Apps that dictate player decisions. |
| T-CC-UT-006 | CC | UT | T1 | FR-§3.2-004 | Requirement acceptance: FR-§3.2-004 | Automated enemy ultimate cooldown tracking if not normally available through gameplay. |
| T-CC-UT-007 | CC | UT | T1 | FR-§3.2-005 | Requirement acceptance: FR-§3.2-005 | Any MMR/ELO replacement system. |
| T-CC-UX-003 | CC | UX | T1 | FR-§3.2-006 | Requirement acceptance: FR-§3.2-006 | Alternative ranking language such as "true MMR", "hidden ELO estimate", "real rank", "deserved rank", teammate rank score, or any proprietary ladder-equivalent rating. |
| T-CC-UX-004 | CC | UX | T1 | FR-§3.2-007 | Requirement acceptance: FR-§3.2-007 | Public custom-match history unless the player opts in as required. |
| T-CC-SEC-001 | CC | SEC | T2/T3 | FR-§3.2-008 | Requirement acceptance: FR-§3.2-008 | Shipping API keys in frontend or native/local binaries. |
| T-CC-CC-002 | CC | CC | T1 | FR-§3.3-001 | Requirement acceptance: FR-§3.3-001 | Riot legal boilerplate visibly in the product. |
| T-CC-UT-008 | CC | UT | T1 | FR-§3.3-002 | Requirement acceptance: FR-§3.3-002 | A free tier if monetized. |
| T-CC-UT-009 | CC | UT | T1 | FR-§3.3-003 | Requirement acceptance: FR-§3.3-003 | Developer Portal registration. |
| T-CC-IT-001 | CC | IT | T2/T3 | FR-§3.3-004 | Requirement acceptance: FR-§3.3-004 | HTTPS for API usage. |
| T-CC-CC-003 | CC | CC | T1 | FR-§3.3-005 | Requirement acceptance: FR-§3.3-005 | Server-side Riot API key storage only. |
| T-CC-SEC-002 | CC | SEC | T2/T3 | FR-§3.3-006 | Requirement acceptance: FR-§3.3-006 | User consent and privacy policy for account linking and stored match/VOD data. |
| T-CC-PERF-001 | CC | PERF | T4 | FR-§3.5-001 | Requirement acceptance: FR-§3.5-001 | Optional native capture may show only operational capture/logging status. |
| T-CC-CC-004 | CC | CC | T1 | FR-§3.5-002 | Requirement acceptance: FR-§3.5-002 | Optional native capture must not show tactical recommendations, live game stats, objective timers, enemy tracking, matchup advice, alerts, evidence drawers, report previews, or coach chat. |
| T-CC-UT-010 | CC | UT | T1 | FR-§3.5-003 | Requirement acceptance: FR-§3.5-003 | Backend must reject report generation, chat retrieval, coaching output, and match-specific model calls for active or unfinalized sessions. |
| T-CC-PERF-002 | CC | PERF | T4 | FR-§3.5-004 | Requirement acceptance: FR-§3.5-004 | Active or unfinalized session data must remain in a capture-only/quarantine state that is not retrievable by report, chat, evidence, or model-context services. |
| T-CC-IT-002 | CC | IT | T2/T3 | FR-§3.5-005 | Requirement acceptance: FR-§3.5-005 | Local logs and recordings may be stored locally or queued, but analysis begins only after match finalization. |
| T-CC-PERF-003 | CC | PERF | T4 | FR-§3.5-006 | Requirement acceptance: FR-§3.5-006 | If League is detected as active through any future native capture, the web app and native app must suppress "Ask coach about current match" and similar entry points. |
| T-CC-CC-005 | CC | CC | T1 | FR-§3.5-007 | Requirement acceptance: FR-§3.5-007 | A kill switch should be available to disable native logging/capture globally if the live boundary fails in production. |
| T-CC-IT-003 | CC | IT | T2/T3 | FR-§3.5-008 | Requirement acceptance: FR-§3.5-008 | The backend may process uploaded logs/VODs and generate reports. |
| T-CC-UT-011 | CC | UT | T1 | FR-§3.5-009 | Requirement acceptance: FR-§3.5-009 | The web app may show evidence-backed findings and chat entry points. |
| T-CC-UT-012 | CC | UT | T1 | FR-§3.5-010 | Requirement acceptance: FR-§3.5-010 | Every major claim must include a canonical claim support label, confidence, evidence references, and limits. |
| T-CC-CC-006 | CC | CC | T1 | FR-§3.6-001 | Requirement acceptance: FR-§3.6-001 | Riot legal boilerplate is visible in product surfaces and exports. |
| T-CC-CC-007 | CC | CC | T1 | FR-§3.6-002 | Requirement acceptance: FR-§3.6-002 | Current Riot Developer Portal, game policy, RSO, billing, and privacy requirements have been reviewed against the shipped feature set. |
| T-CC-UT-013 | CC | UT | T1 | FR-§3.6-003 | Requirement acceptance: FR-§3.6-003 | A real free tier exists if the product is monetized. |
| T-CC-CC-008 | CC | CC | T1 | FR-§3.6-004 | Requirement acceptance: FR-§3.6-004 | Riot API keys and other server secrets are server-side only and absent from web, native/local apps, local config, logs, crash reports, and bundles. |
| T-CC-UT-014 | CC | UT | T1 | FR-§3.6-005 | Requirement acceptance: FR-§3.6-005 | Account linking uses RSO or an approved ownership-verification model for production saved profiles. |
| T-CC-CC-009 | CC | CC | T1 | FR-§3.6-006 | Requirement acceptance: FR-§3.6-006 | Privacy policy, terms, billing disclosures, acceptable-use rules, data export, deletion, unlinking, and share-link revocation controls are live. |
| T-CC-SEC-003 | CC | SEC | T2/T3 | FR-§3.6-007 | Requirement acceptance: FR-§3.6-007 | VOD upload, optional native/local logging, auto-record, auto-upload, chat storage, sharing, and optional model improvement each have explicit consent where applicable. |
| T-CC-SEC-004 | CC | SEC | T2/T3 | FR-§3.6-008 | Requirement acceptance: FR-§3.6-008 | Data deletion propagation is implemented for reports, VODs, clips, local logs, chat, knowledge chunks, embeddings, share links, and mistake-memory occurrences. |
| T-CC-SEC-005 | CC | SEC | T2/T3 | FR-§3.6-009 | Requirement acceptance: FR-§3.6-009 | Source lifecycle, source lineage, and synchronous retrieval-disablement are implemented before any feature can publish reports, chat chunks, share links, or memory from private source data. |
| T-CC-CC-010 | CC | CC | T1 | FR-§3.6-010 | Requirement acceptance: FR-§3.6-010 | Server-side replay rendering architecture, replay-control usage, client/version management, storage flow, and consent flow are accurately represented in Riot Developer Portal materials or reviewed through the appropriate Riot channel before public production l |
| T-CC-CC-011 | CC | CC | T1 | FR-§3.6-011 | Requirement acceptance: FR-§3.6-011 | Production launch scope is feature-relative: optional native/local capture, full-game VOD, full-history chat, sharing, exports beyond privacy-required data access, and full replay automation do not need production gates until their layers ship, but any shipped |
| T-L1-CC-001 | L1 | CC | T1 | FR-§4.1-001 | Requirement acceptance: FR-§4.1-001 | Riot account identity using Riot ID and PUUID. |
| T-L1-UX-001 | L1 | UX | T1 | FR-§4.1-002 | Requirement acceptance: FR-§4.1-002 | Summoner profile by PUUID. |
| T-L1-UX-002 | L1 | UX | T1 | FR-§4.1-003 | Requirement acceptance: FR-§4.1-003 | Match list by PUUID. |
| T-L1-UT-001 | L1 | UT | T1 | FR-§4.1-004 | Requirement acceptance: FR-§4.1-004 | Match detail. |
| T-L1-UT-002 | L1 | UT | T1 | FR-§4.1-005 | Requirement acceptance: FR-§4.1-005 | Match timeline. |
| T-L1-UT-003 | L1 | UT | T1 | FR-§4.1-006 | Requirement acceptance: FR-§4.1-006 | Ranked data. |
| T-L1-UT-004 | L1 | UT | T1 | FR-§4.1-007 | Requirement acceptance: FR-§4.1-007 | Champion proficiency and progression data where relevant. |
| T-L1-UT-005 | L1 | UT | T1 | FR-§4.1-008 | Requirement acceptance: FR-§4.1-008 | Static champion/item/rune/summoner spell data through Data Dragon. |
| T-L1-UT-006 | L1 | UT | T1 | FR-§4.1-009 | Requirement acceptance: FR-§4.1-009 | Platform routing values such as \`na1\`, \`euw1\`, \`kr\`. |
| T-L1-UT-007 | L1 | UT | T1 | FR-§4.1-010 | Requirement acceptance: FR-§4.1-010 | Regional routing values such as \`americas\`, \`europe\`, \`asia\`, \`sea\`. |
| T-L1-UX-003 | L1 | UX | T1 | FR-§4.1-011 | Requirement acceptance: FR-§4.1-011 | Store canonical player identity by PUUID, not by old summoner name. |
| T-L1-CC-002 | L1 | CC | T1 | FR-§4.1-012 | Requirement acceptance: FR-§4.1-012 | Display Riot ID, meaning \`gameName#tagLine\`. |
| T-L1-CC-003 | L1 | CC | T1 | FR-§4.2-001 | Requirement acceptance: FR-§4.2-001 | Label the flow "Manual Riot ID lookup preview" rather than "Connect Riot account". |
| T-L1-UT-008 | L1 | UT | T1 | FR-§4.2-002 | Requirement acceptance: FR-§4.2-002 | Do not claim the user owns the account. |
| T-L1-SEC-001 | L1 | SEC | T2/T3 | FR-§4.2-003 | Requirement acceptance: FR-§4.2-003 | Do not create durable mistake memory, private coach chat, paid account history, VOD-to-account ownership, or shareable long-term profiles from manual lookup alone. |
| T-L1-PERF-001 | L1 | PERF | T4 | FR-§4.2-004 | Requirement acceptance: FR-§4.2-004 | Apply strict rate limits and abuse monitoring. |
| T-L1-SEC-002 | L1 | SEC | T2/T3 | FR-§4.2-005 | Requirement acceptance: FR-§4.2-005 | Use short retention or non-persistent demo storage until ownership is verified. |
| T-L1-UX-004 | L1 | UX | T1 | FR-§4.2-006 | Requirement acceptance: FR-§4.2-006 | Do not surface public custom-match history unless the relevant player has opted in under the required model. |
| T-L1-SEC-003 | L1 | SEC | T2/T3 | FR-§4.2-007 | Requirement acceptance: FR-§4.2-007 | Persist manual lookup as an expiring \`manual_lookup_session\` or a link with \`verification_level=manual_preview\`, \`durable_features_allowed=false\`, and short retention, not as a verified account ownership relationship. |
| T-L1-UX-005 | L1 | UX | T1 | FR-§4.2-008 | Requirement acceptance: FR-§4.2-008 | Label the reviewed subject as "selected participant" rather than "you" unless account ownership is verified. |
| T-L1-CC-004 | L1 | CC | T1 | FR-§4.2-009 | Requirement acceptance: FR-§4.2-009 | Persistent Riot account profile. |
| T-L1-UT-009 | L1 | UT | T1 | FR-§4.2-010 | Requirement acceptance: FR-§4.2-010 | Longitudinal mistake memory. |
| T-L1-UX-006 | L1 | UX | T1 | FR-§4.2-011 | Requirement acceptance: FR-§4.2-011 | Progress view. |
| T-L1-UX-007 | L1 | UX | T1 | FR-§4.2-012 | Requirement acceptance: FR-§4.2-012 | Coach chat over reviewed history. |
| T-L1-UT-010 | L1 | UT | T1 | FR-§4.2-013 | Requirement acceptance: FR-§4.2-013 | VOD-to-match linking that represents the account as the user's account. |
| T-L1-UT-011 | L1 | UT | T1 | FR-§4.2-014 | Requirement acceptance: FR-§4.2-014 | Account-linked paid tiers. |
| T-L1-SEC-004 | L1 | SEC | T2/T3 | FR-§4.2-015 | Requirement acceptance: FR-§4.2-015 | Exports that represent data as the user's own account history. |
| T-L8-UT-001 | L8 | UT | T1 | FR-§4.3-001 | Requirement acceptance: FR-§4.3-001 | Game clock. |
| T-L8-UT-002 | L8 | UT | T1 | FR-§4.3-002 | Requirement acceptance: FR-§4.3-002 | Active player stats. |
| T-L8-UT-003 | L8 | UT | T1 | FR-§4.3-003 | Requirement acceptance: FR-§4.3-003 | Items. |
| T-L8-UT-004 | L8 | UT | T1 | FR-§4.3-004 | Requirement acceptance: FR-§4.3-004 | Abilities. |
| T-L8-UT-005 | L8 | UT | T1 | FR-§4.3-005 | Requirement acceptance: FR-§4.3-005 | Scores. |
| T-L8-UT-006 | L8 | UT | T1 | FR-§4.3-006 | Requirement acceptance: FR-§4.3-006 | Events exposed by the local endpoint. |
| T-L8-UT-007 | L8 | UT | T1 | FR-§4.3-007 | Requirement acceptance: FR-§4.3-007 | Do not show tactical advice during the game. |
| T-L8-UT-008 | L8 | UT | T1 | FR-§4.3-008 | Requirement acceptance: FR-§4.3-008 | Do not overlay decision-making recommendations. |
| T-L8-IT-001 | L8 | IT | T2/T3 | FR-§4.3-009 | Requirement acceptance: FR-§4.3-009 | Store events locally or upload them only after match completion. |
| T-L8-CC-001 | L8 | CC | T1 | FR-§4.3-010 | Requirement acceptance: FR-§4.3-010 | Do not show live contextual stats, objective timers, item comparisons, enemy tracking, performance labels, warnings, or matchup prompts during the game. |
| T-L8-CC-002 | L8 | CC | T1 | FR-§4.3-011 | Requirement acceptance: FR-§4.3-011 | Do not invoke match-specific coaching or chat endpoints while a live session is active. |
| T-L8-CC-003 | L8 | CC | T1 | FR-§4.3-012 | Requirement acceptance: FR-§4.3-012 | Live Client Data records are capture-only and quarantined while a match is active. They cannot be queried by report generation, chat retrieval, evidence drawers, model calls, notification systems, or user-facing analytics until a finalized post-game \`source_s |
| T-L8-CC-004 | L8 | CC | T1 | FR-§4.3-013 | Requirement acceptance: FR-§4.3-013 | Keep any live native UI limited to operational status: game detected, logging active, recording active, local storage, upload pending, privacy controls, and stop logging/recording. |
| T-L8-SEC-001 | L8 | SEC | T2/T3 | FR-§4.3-014 | Requirement acceptance: FR-§4.3-014 | Minimize local logs to fields needed for post-game review. Do not collect chat logs, keystrokes, mouse input, microphone audio, screenshots, unrelated files, or broad filesystem data unless separately and explicitly consented as VOD/capture. |
| T-L8-SEC-002 | L8 | SEC | T2/T3 | FR-§4.3-015 | Requirement acceptance: FR-§4.3-015 | Encrypt or otherwise protect local logs where practical and provide local delete controls. |
| T-L8-IT-002 | L8 | IT | T2/T3 | FR-§4.3-016 | Requirement acceptance: FR-§4.3-016 | Auto-record and auto-upload must be separate settings. Auto-upload may occur only after match completion and only after explicit opt-in. |
| T-L3B-IT-001 | L3B | IT | T2/T3 | FR-§4.4-001 | Requirement acceptance: FR-§4.4-001 | Detect replay playback state. |
| T-L3B-IT-002 | L3B | IT | T2/T3 | FR-§4.4-002 | Requirement acceptance: FR-§4.4-002 | Seek to important timestamps. |
| T-L3B-IT-003 | L3B | IT | T2/T3 | FR-§4.4-003 | Requirement acceptance: FR-§4.4-003 | Adjust camera/render settings. |
| T-L3B-UT-001 | L3B | UT | T1 | FR-§4.4-004 | Requirement acceptance: FR-§4.4-004 | Start and poll replay recording where supported. |
| T-L3B-UX-001 | L3B | UX | T1 | FR-§4.4-005 | Requirement acceptance: FR-§4.4-005 | Write replay-rendered WebM/MP4 outputs to a known local review folder. |
| T-L3B-SEC-001 | L3B | SEC | T2/T3 | FR-§4.4-006 | Requirement acceptance: FR-§4.4-006 | Upload rendered outputs to private object storage only after explicit user consent or configured post-game replay-render consent. |
| T-L3B-PERF-001 | L3B | PERF | T4 | FR-§4.4-007 | Requirement acceptance: FR-§4.4-007 | The Replay API is a local game-client API exposed by a running replay-capable client. It is not a cloud decoder for \`.rofl\` files. |
| T-L3B-CT-001 | L3B | CT | T2/T3 | FR-§4.4-008 | Requirement acceptance: FR-§4.4-008 | Render workers must verify that replay control is enabled, reachable, schema-compatible, and able to record to a local path before accepting a job lease. |
| T-L3B-CT-002 | L3B | CT | T2/T3 | FR-§4.4-009 | Requirement acceptance: FR-§4.4-009 | Replay API schema/version, recording codec behavior, camera targeting, patch compatibility, and client launch behavior are per-environment capabilities, not global assumptions. |
| T-L3B-CC-001 | L3B | CC | T1 | FR-§4.4-010 | Requirement acceptance: FR-§4.4-010 | Any use of League Client/Game Client APIs, client automation, service accounts, cloud/VM environments, or commercial replay rendering must be reviewed against current Riot Developer Portal policies, Riot terms, and counsel-approved guidance before production. |
| T-L3B-UX-002 | L3B | UX | T1 | FR-§4.4-011 | Requirement acceptance: FR-§4.4-011 | League \`.rofl\` replay files are not normal videos. The AI review pipeline should treat replay files as a source that must be played and captured into video segments. |
| T-L3B-CC-002 | L3B | CC | T1 | FR-§4.4-012 | Requirement acceptance: FR-§4.4-012 | The user-facing product must not ask users to manually convert \`.rofl\` files. The maximum acceptable user burden is downloading the replay from the Riot client and selecting or uploading that \`.rofl\` in our product. |
| T-L3B-CT-003 | L3B | CT | T2/T3 | FR-§4.4-013 | Requirement acceptance: FR-§4.4-013 | A \`.rofl\` replay is patch/client-version dependent. The renderer must detect incompatible replays and provide a clear fallback: timeline-only review, manual video upload, or retry when a compatible render environment is available. |
| T-L3B-CC-003 | L3B | CC | T1 | FR-§4.4-014 | Requirement acceptance: FR-§4.4-014 | Replay rendering is post-game only. The Replay API must not be used for live-game assistance, overlays, tactical prompts, or hidden-information extraction. |
| T-L3B-PERF-002 | L3B | PERF | T4 | FR-§4.4-015 | Requirement acceptance: FR-§4.4-015 | The renderer should prefer selected windows over full-game rendering until cost, latency, storage, and analysis quality are proven. |
| T-L3B-CC-004 | L3B | CC | T1 | FR-§4.4-016 | Requirement acceptance: FR-§4.4-016 | Server-side replay rendering is a compliance-sensitive beta capability. If Riot approval, client feasibility, patch compatibility, or capacity is uncertain, the product must fall back to timeline-only review or user-provided video without pretending visual rev |
| T-L3A-UX-001 | L3A | UX | T1 | FR-§4.5-001 | Requirement acceptance: FR-§4.5-001 | \`.rofl\` replay files as the preferred consumer input for VOD-backed review, routed through the replay renderer rather than treated as video. |
| T-L3A-UT-001 | L3A | UT | T1 | FR-§4.5-002 | Requirement acceptance: FR-§4.5-002 | Full \`.mp4\` game recordings. |
| T-L3A-UT-002 | L3A | UT | T1 | FR-§4.5-003 | Requirement acceptance: FR-§4.5-003 | OBS/Medal/Outplayed clips. |
| T-L3A-UT-003 | L3A | UT | T1 | FR-§4.5-004 | Requirement acceptance: FR-§4.5-004 | Optional native/local auto-recorded files if that later layer exists. |
| T-L3A-IT-001 | L3A | IT | T2/T3 | FR-§4.5-005 | Requirement acceptance: FR-§4.5-005 | Replay-rendered segments. |
| T-L3A-IT-002 | L3A | IT | T2/T3 | FR-§4.5-006 | Requirement acceptance: FR-§4.5-006 | Wave state. |
| T-L3A-UT-004 | L3A | UT | T1 | FR-§4.5-007 | Requirement acceptance: FR-§4.5-007 | Spacing. |
| T-L3A-PERF-001 | L3A | PERF | T4 | FR-§4.5-008 | Requirement acceptance: FR-§4.5-008 | Mouse/camera behavior, only from uploaded player-POV evidence or another source that actually captures it. |
| T-L3A-UT-005 | L3A | UT | T1 | FR-§4.5-009 | Requirement acceptance: FR-§4.5-009 | Skillshot usage. |
| T-L3A-UT-006 | L3A | UT | T1 | FR-§4.5-010 | Requirement acceptance: FR-§4.5-010 | Cooldown trading. |
| T-L3A-UT-007 | L3A | UT | T1 | FR-§4.5-011 | Requirement acceptance: FR-§4.5-011 | Target selection. |
| T-L3A-UT-008 | L3A | UT | T1 | FR-§4.5-012 | Requirement acceptance: FR-§4.5-012 | Fight positioning. |
| T-CC-UT-015 | CC | UT | T1 | FR-§4.6-001 | Requirement acceptance: FR-§4.6-001 | Reports, VODs, clips, evidence drawers, chat threads, local logs, knowledge chunks, mistake memory, and progress dashboards are private by default. |
| T-CC-SEC-006 | CC | SEC | T2/T3 | FR-§4.6-002 | Requirement acceptance: FR-§4.6-002 | Deleting a source uses a two-phase policy: first synchronously set descendant source objects and chunks to \`retrieval_allowed=false\`, revoke signed URL eligibility, revoke share links, disable affected pattern occurrences, and block future model/retrieval jo |
| T-CC-SEC-007 | CC | SEC | T2/T3 | FR-§4.6-003 | Requirement acceptance: FR-§4.6-003 | Deleting a source must delete or retrieval-disable all derived knowledge chunks, embeddings, generated clips, evidence refs, share links, and mistake-pattern occurrences sourced from it. |
| T-CC-CC-012 | CC | CC | T1 | FR-§4.6-004 | Requirement acceptance: FR-§4.6-004 | Raw local logs should be short-lived after processing; retain minimized summaries only where needed for report evidence. |
| T-CC-SEC-008 | CC | SEC | T2/T3 | FR-§4.6-005 | Requirement acceptance: FR-§4.6-005 | Full VOD assets require explicit upload consent, retention controls, and user deletion. |
| T-CC-SEC-009 | CC | SEC | T2/T3 | FR-§4.6-006 | Requirement acceptance: FR-§4.6-006 | Generated clips inherit the parent VOD/report privacy and deletion status. |
| T-CC-SEC-010 | CC | SEC | T2/T3 | FR-§4.6-007 | Requirement acceptance: FR-§4.6-007 | Third-party player identifiers should be anonymized in shared/exported views by default. |
| T-CC-SEC-011 | CC | SEC | T2/T3 | FR-§4.6-008 | Requirement acceptance: FR-§4.6-008 | Shared links must be opt-in, revocable, and expiration-capable. |
| T-CC-SEC-012 | CC | SEC | T2/T3 | FR-§4.6-009 | Requirement acceptance: FR-§4.6-009 | Privacy rights, unlinking, deletion, export, share-link revocation, billing cancellation, and billing-history access must not be gated by paid tiers. |
| T-L5-UT-001 | L5 | UT | T1 | FR-§5.0-001 | Requirement acceptance: FR-§5.0-001 | Continuous improvement after ranked games. |
| T-L5-UX-001 | L5 | UX | T1 | FR-§5.0-002 | Requirement acceptance: FR-§5.0-002 | A serious review of one painful game or moment. |
| T-L5-UT-002 | L5 | UT | T1 | FR-§5.0-003 | Requirement acceptance: FR-§5.0-003 | Free proves the coaching style. |
| T-L5-UX-002 | L5 | UX | T1 | FR-§5.0-004 | Requirement acceptance: FR-§5.0-004 | Core Habit Coach sells habit continuity. |
| T-L5-UX-003 | L5 | UX | T1 | FR-§5.0-005 | Requirement acceptance: FR-§5.0-005 | VOD Review Pass sells one serious visual review. |
| T-L5-UX-004 | L5 | UX | T1 | FR-§5.0-006 | Requirement acceptance: FR-§5.0-006 | Pro Review Credits sell recurring visual evidence. |
| T-L5-UT-003 | L5 | UT | T1 | FR-§5.0-007 | Requirement acceptance: FR-§5.0-007 | No tier should make the product feel like a broad stats dashboard with more prose. |
| T-L5-UX-005 | L5 | UX | T1 | FR-§5.0-008 | Requirement acceptance: FR-§5.0-008 | Free Coach Memo passes only if the user receives one complete Coach Card, one evidenced or conservatively evidenced positive behavior, one next-game habit, and plain source limitations before any locked preview or upgrade CTA. |
| T-L5-UX-006 | L5 | UX | T1 | FR-§5.0-009 | Requirement acceptance: FR-§5.0-009 | Core Habit Coach passes only if the user can see one active habit, why it was chosen, reviewed-moment history that supports it, and next-three-games attempt status without navigating a broad dashboard. |
| T-L5-UX-007 | L5 | UX | T1 | FR-§5.0-010 | Requirement acceptance: FR-§5.0-010 | VOD Review Pass passes only if one scoped review produces a usable clip-linked or fallback-video-backed Coach Card, restores/refunds the review unit on technical or quality failure, and does not require a subscription. |
| T-L5-UX-008 | L5 | UX | T1 | FR-§5.0-011 | Requirement acceptance: FR-§5.0-011 | Pro Review Credits passes only if recurring VOD credits are consumed after usable scoped reviews, have clear selected-moment/phase/full-game costs, and do not imply unlimited VOD or paid native/local capture availability. |
| T-L5-SEC-001 | L5 | SEC | T2/T3 | FR-§5.0-012 | Requirement acceptance: FR-§5.0-012 | All packages fail if privacy rights, account unlinking, deletion, export, VOD deletion, chat deletion, share-link revocation, billing cancellation, or a real first habit are gated behind payment. |
| T-L5-UX-009 | L5 | UX | T1 | FR-§5.1-001 | Requirement acceptance: FR-§5.1-001 | Satisfy the free-tier requirement. |
| T-L5-UT-004 | L5 | UT | T1 | FR-§5.1-002 | Requirement acceptance: FR-§5.1-002 | Let players feel the coaching style. |
| T-L5-UT-005 | L5 | UT | T1 | FR-§5.1-003 | Requirement acceptance: FR-§5.1-003 | Show the difference between \`timeline_supported\` and \`vod_confirmed\` coaching. |
| T-L5-UT-006 | L5 | UT | T1 | FR-§5.1-004 | Requirement acceptance: FR-§5.1-004 | Free should be a real coach memo, not a hollow teaser. |
| T-L5-UT-007 | L5 | UT | T1 | FR-§5.1-005 | Requirement acceptance: FR-§5.1-005 | Free should demonstrate the writing style, support labels, one positive behavior, and one habit. |
| T-L5-UX-010 | L5 | UX | T1 | FR-§5.1-006 | Requirement acceptance: FR-§5.1-006 | Free should not provide enough depth, history, or follow-up to replace paid review. |
| T-L5-CC-001 | L5 | CC | T1 | FR-§5.1-007 | Requirement acceptance: FR-§5.1-007 | Connect Riot account through verified account linking when available, or use clearly labeled manual Riot ID lookup preview during prototype. |
| T-L5-IT-001 | L5 | IT | T2/T3 | FR-§5.1-008 | Requirement acceptance: FR-§5.1-008 | Automatic match import for the recent match list. |
| T-L5-UT-008 | L5 | UT | T1 | FR-§5.1-009 | Requirement acceptance: FR-§5.1-009 | Limited timeline Coach Cards: |
| T-L5-UT-009 | L5 | UT | T1 | FR-§5.1-010 | Requirement acceptance: FR-§5.1-010 | One complete Coach Card after signup. |
| T-L5-PERF-001 | L5 | PERF | T4 | FR-§5.1-011 | Requirement acceptance: FR-§5.1-011 | A possible limited ongoing allowance, such as 1 Coach Card per week, only if quality and cost support it. |
| T-L5-UT-010 | L5 | UT | T1 | FR-§5.1-012 | Requirement acceptance: FR-§5.1-012 | A free Coach Card includes: |
| T-L5-UT-011 | L5 | UT | T1 | FR-§5.1-013 | Requirement acceptance: FR-§5.1-013 | Coach verdict. |
| T-L5-UT-012 | L5 | UT | T1 | FR-§5.1-014 | Requirement acceptance: FR-§5.1-014 | One highest-impact finding. |
| T-L5-UT-013 | L5 | UT | T1 | FR-§5.1-015 | Requirement acceptance: FR-§5.1-015 | One positive behavior to repeat. |
| T-L5-UT-014 | L5 | UT | T1 | FR-§5.1-016 | Requirement acceptance: FR-§5.1-016 | One next-game habit. |
| T-L5-UX-011 | L5 | UX | T1 | FR-§5.1-017 | Requirement acceptance: FR-§5.1-017 | Basic CS/min, death, objective, build, and rune context only when it explains the verdict. |
| T-L5-UT-015 | L5 | UT | T1 | FR-§5.1-018 | Requirement acceptance: FR-§5.1-018 | Plain support label and data limitation disclosure. |
| T-L5-UX-012 | L5 | UX | T1 | FR-§5.1-019 | Requirement acceptance: FR-§5.1-019 | Locked preview of deeper findings where appropriate. |
| T-L5-UX-013 | L5 | UX | T1 | FR-§5.1-020 | Requirement acceptance: FR-§5.1-020 | Limited report archive, such as the latest 3 free Coach Cards, if it does not make Free feel like a broad match review app. |
| T-L5-UT-016 | L5 | UT | T1 | FR-§5.1-021 | Requirement acceptance: FR-§5.1-021 | No open coach chat. |
| T-L5-UT-017 | L5 | UT | T1 | FR-§5.1-022 | Requirement acceptance: FR-§5.1-022 | No VOD processing included. |
| T-L5-UX-014 | L5 | UX | T1 | FR-§5.1-023 | Requirement acceptance: FR-§5.1-023 | Upgrade prompts tied to missing evidence, clip confirmation, deeper reviewed moments, and mistake memory. |
| T-L5-CC-002 | L5 | CC | T1 | FR-§5.1-024 | Requirement acceptance: FR-§5.1-024 | No durable full mistake memory from manual Riot ID lookup alone unless account ownership and retention posture are ready. |
| T-L5-SEC-002 | L5 | SEC | T2/T3 | FR-§5.1-025 | Requirement acceptance: FR-§5.1-025 | Privacy controls, account unlinking, report deletion, VOD deletion where applicable, chat deletion where applicable, export, share-link revocation, and billing cancellation must not be gated by paid tiers. |
| T-L5-UT-018 | L5 | UT | T1 | FR-§5.1-026 | Requirement acceptance: FR-§5.1-026 | Mostly descriptive plus light diagnosis. |
| T-L5-UT-019 | L5 | UT | T1 | FR-§5.1-027 | Requirement acceptance: FR-§5.1-027 | Avoid overwhelming low-rank or new users. |
| T-L5-UX-015 | L5 | UX | T1 | FR-§5.1-028 | Requirement acceptance: FR-§5.1-028 | Enough value to show the coaching style, but not enough depth to replace paid review. |
| T-L5-UT-020 | L5 | UT | T1 | FR-§5.1-029 | Requirement acceptance: FR-§5.1-029 | The free experience should end with a real next-game habit; it should not end with a paywall as the only actionable outcome. |
| T-L5-E2E-001 | L5 | E2E | T4 | FR-§5.1-030 | Requirement acceptance: FR-§5.1-030 | The first 10 minutes of Free should get the user through account lookup/linking, one eligible match selection, one timeline Coach Card, one positive behavior, one habit, and a data receipt. |
| T-L5-UX-016 | L5 | UX | T1 | FR-§5.1-031 | Requirement acceptance: FR-§5.1-031 | Free must not end with locked previews as the primary outcome. |
| T-L5-UT-021 | L5 | UT | T1 | FR-§5.1-032 | Requirement acceptance: FR-§5.1-032 | Free must not create durable full mistake memory from unverified manual lookup alone. |
| T-L5-UT-022 | L5 | UT | T1 | FR-§5.1-033 | Requirement acceptance: FR-§5.1-033 | Free must not become a broad free match-history/stat app. |
| T-L5-UT-023 | L5 | UT | T1 | FR-§5.2-001 | Requirement acceptance: FR-§5.2-001 | The main paid scalable coaching subscription for players who want a habit loop after many ranked games. |
| T-L5-UX-017 | L5 | UX | T1 | FR-§5.2-002 | Requirement acceptance: FR-§5.2-002 | Keep one active ranked habit, update it from reviewed games, and see whether the player repeated or improved it across the next games. |
| T-L5-UX-018 | L5 | UX | T1 | FR-§5.2-003 | Requirement acceptance: FR-§5.2-003 | The player gets more timeline-backed Coach Cards, Current Habit persistence, habit attempt tracking, and mistake continuity after evidence thresholds are met. |
| T-L5-UT-024 | L5 | UT | T1 | FR-§5.2-004 | Requirement acceptance: FR-§5.2-004 | Core should feel like the ranked-player habit plan, not the "full dashboard" plan. |
| T-L5-CC-003 | L5 | CC | T1 | FR-§5.2-005 | Requirement acceptance: FR-§5.2-005 | Full post-game analysis from Riot match and timeline data. |
| T-L5-IT-002 | L5 | IT | T2/T3 | FR-§5.2-006 | Requirement acceptance: FR-§5.2-006 | Unlimited match import. |
| T-L5-PERF-002 | L5 | PERF | T4 | FR-§5.2-007 | Requirement acceptance: FR-§5.2-007 | Full AI Coach Cards and reports within a generous monthly fair-use cap. |
| T-L5-UT-025 | L5 | UT | T1 | FR-§5.2-008 | Requirement acceptance: FR-§5.2-008 | Role-specific feedback for top, jungle, mid, ADC, and support. |
| T-L5-UT-026 | L5 | UT | T1 | FR-§5.2-009 | Requirement acceptance: FR-§5.2-009 | Champion-specific benchmarks where evidence quality is high enough. |
| T-L5-UT-027 | L5 | UT | T1 | FR-§5.2-010 | Requirement acceptance: FR-§5.2-010 | CS/min tracker by game phase and over time. |
| T-L5-UX-019 | L5 | UX | T1 | FR-§5.2-011 | Requirement acceptance: FR-§5.2-011 | Build and rune notes only when they materially affect the reviewed moment, habit, matchup plan, or win-condition read. |
| T-L5-UX-020 | L5 | UX | T1 | FR-§5.2-012 | Requirement acceptance: FR-§5.2-012 | Post-game matchup review for the user's champion into the enemy lane/jungle matchup. |
| T-L5-UT-028 | L5 | UT | T1 | FR-§5.2-013 | Requirement acceptance: FR-§5.2-013 | Post-game win condition identification with support labels and confidence. |
| T-L5-UX-021 | L5 | UX | T1 | FR-§5.2-014 | Requirement acceptance: FR-§5.2-014 | "In this reviewed match, which lane/side should I have played toward?" analysis where evidence supports it. |
| T-L5-UX-022 | L5 | UX | T1 | FR-§5.2-015 | Requirement acceptance: FR-§5.2-015 | Lane assignment and side-lane review for mid/late game. |
| T-L5-UT-029 | L5 | UT | T1 | FR-§5.2-016 | Requirement acceptance: FR-§5.2-016 | Trend tracking over many games. |
| T-L5-UT-030 | L5 | UT | T1 | FR-§5.2-017 | Requirement acceptance: FR-§5.2-017 | Mistake categories: |
| T-L5-UT-031 | L5 | UT | T1 | FR-§5.2-018 | Requirement acceptance: FR-§5.2-018 | Lane. |
| T-L5-UT-032 | L5 | UT | T1 | FR-§5.2-019 | Requirement acceptance: FR-§5.2-019 | Tempo. |
| T-L5-UT-033 | L5 | UT | T1 | FR-§5.2-020 | Requirement acceptance: FR-§5.2-020 | Vision. |
| T-L5-UT-034 | L5 | UT | T1 | FR-§5.2-021 | Requirement acceptance: FR-§5.2-021 | Teamfighting. |
| T-L5-UT-035 | L5 | UT | T1 | FR-§5.2-022 | Requirement acceptance: FR-§5.2-022 | Objective setup. |
| T-L5-UT-036 | L5 | UT | T1 | FR-§5.2-023 | Requirement acceptance: FR-§5.2-023 | Recall and item spikes. |
| T-L5-UT-037 | L5 | UT | T1 | FR-§5.2-024 | Requirement acceptance: FR-§5.2-024 | Personalized practice goals. |
| T-L5-UT-038 | L5 | UT | T1 | FR-§5.2-025 | Requirement acceptance: FR-§5.2-025 | Mistake memory across recent matches. |
| T-L5-UT-039 | L5 | UT | T1 | FR-§5.2-026 | Requirement acceptance: FR-§5.2-026 | Habit attempts across the next three ranked games. |
| T-L5-UT-040 | L5 | UT | T1 | FR-§5.2-027 | Requirement acceptance: FR-§5.2-027 | Current focus habit and progress tracking. |
| T-L5-UT-041 | L5 | UT | T1 | FR-§5.2-028 | Requirement acceptance: FR-§5.2-028 | More match history. |
| T-L5-UX-023 | L5 | UX | T1 | FR-§5.2-029 | Requirement acceptance: FR-§5.2-029 | Focused progress view. |
| T-L5-UX-024 | L5 | UX | T1 | FR-§5.2-030 | Requirement acceptance: FR-§5.2-030 | Limited scoped follow-up on reviewed moments when cost controls allow it. |
| T-L5-UX-025 | L5 | UX | T1 | FR-§5.2-031 | Requirement acceptance: FR-§5.2-031 | Core should not center dense CS dashboards, broad build/rune modules, or "more report sections" as the main value. |
| T-L5-UX-026 | L5 | UX | T1 | FR-§5.2-032 | Requirement acceptance: FR-§5.2-032 | Unlimited report generation should not be promised if it encourages low-quality reviews. |
| T-L5-UT-042 | L5 | UT | T1 | FR-§5.2-033 | Requirement acceptance: FR-§5.2-033 | Core does not include open-ended coach chat by default. |
| T-L5-UT-043 | L5 | UT | T1 | FR-§5.2-034 | Requirement acceptance: FR-§5.2-034 | Core does not include native/local logs. |
| T-L5-UX-027 | L5 | UX | T1 | FR-§5.2-035 | Requirement acceptance: FR-§5.2-035 | Core does not include VOD review by default, but users can buy VOD credits as an add-on. |
| T-L5-UX-028 | L5 | UX | T1 | FR-§5.2-036 | Requirement acceptance: FR-§5.2-036 | Buy a VOD Review Pass for one clip-confirmed coaching moment. |
| T-L5-UX-029 | L5 | UX | T1 | FR-§5.2-037 | Requirement acceptance: FR-§5.2-037 | Upgrade to Pro Review Credits for recurring VOD-backed review. |
| T-L5-UT-044 | L5 | UT | T1 | FR-§5.2-038 | Requirement acceptance: FR-§5.2-038 | Actionable coaching, not just stat cards. |
| T-L5-UT-045 | L5 | UT | T1 | FR-§5.2-039 | Requirement acceptance: FR-§5.2-039 | Each report should produce one primary focus habit, with an optional secondary habit only when the evidence is strong enough and the secondary does not compete with the primary. |
| T-L5-UT-046 | L5 | UT | T1 | FR-§5.2-040 | Requirement acceptance: FR-§5.2-040 | Explain what the player's champion wanted to accomplish in this specific game, not just whether their numbers were high or low. |
| T-L5-UT-047 | L5 | UT | T1 | FR-§5.2-041 | Requirement acceptance: FR-§5.2-041 | Tie each major recommendation to evidence and recurring patterns where possible. |
| T-L5-UX-030 | L5 | UX | T1 | FR-§5.2-042 | Requirement acceptance: FR-§5.2-042 | Core should create continuity across games, but it should still be honest when compatible VOD is needed for wave state, spacing, mechanics, or target-selection claims, and when player-POV evidence is required for camera-awareness or screen-attention claims. |
| T-L5-UT-048 | L5 | UT | T1 | FR-§5.2-043 | Requirement acceptance: FR-§5.2-043 | The primary Core home is Current Habit, not a progress dashboard. |
| T-L5-UX-031 | L5 | UX | T1 | FR-§5.2-044 | Requirement acceptance: FR-§5.2-044 | Core can show more reviewed moments and supporting details, but it must keep one primary habit dominant. |
| T-L5-UX-032 | L5 | UX | T1 | FR-§5.2-045 | Requirement acceptance: FR-§5.2-045 | Core memory promotion requires evidence thresholds and user/account ownership posture. |
| T-L5-UX-033 | L5 | UX | T1 | FR-§5.2-046 | Requirement acceptance: FR-§5.2-046 | Core upgrade copy should sell continuity and habit attempts, not "full reports" as the main value. |
| T-L5-UX-034 | L5 | UX | T1 | FR-§5.3-001 | Requirement acceptance: FR-§5.3-001 | Serve the user who wants one great review without forcing a subscription. |
| T-L5-UX-035 | L5 | UX | T1 | FR-§5.3-002 | Requirement acceptance: FR-§5.3-002 | One selected-moment or lane-phase VOD review that feels like a serious coach actually watched the play. |
| T-L5-UX-036 | L5 | UX | T1 | FR-§5.3-003 | Requirement acceptance: FR-§5.3-003 | One selected-moment VOD review credit first; lane-phase review is added only after selected-moment review is trusted and cost-controlled. |
| T-L5-IT-003 | L5 | IT | T2/T3 | FR-§5.3-004 | Requirement acceptance: FR-§5.3-004 | Replay rendering where supported, with manual video fallback. |
| T-L5-UT-049 | L5 | UT | T1 | FR-§5.3-005 | Requirement acceptance: FR-§5.3-005 | Timestamped findings. |
| T-L5-UT-050 | L5 | UT | T1 | FR-§5.3-006 | Requirement acceptance: FR-§5.3-006 | Better-play alternatives. |
| T-L5-UT-051 | L5 | UT | T1 | FR-§5.3-007 | Requirement acceptance: FR-§5.3-007 | One positive behavior. |
| T-L5-UT-052 | L5 | UT | T1 | FR-§5.3-008 | Requirement acceptance: FR-§5.3-008 | One next-three-games habit. |
| T-L5-UX-037 | L5 | UX | T1 | FR-§5.3-009 | Requirement acceptance: FR-§5.3-009 | A limited number of follow-up questions about that reviewed moment only after controlled reviewed-moment chat exists. |
| T-L5-UT-053 | L5 | UT | T1 | FR-§5.3-010 | Requirement acceptance: FR-§5.3-010 | Credit refund or restoration if quality gates fail. |
| T-L5-SEC-003 | L5 | SEC | T2/T3 | FR-§5.3-011 | Requirement acceptance: FR-§5.3-011 | Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation. |
| T-L5-UX-038 | L5 | UX | T1 | FR-§5.3-012 | Requirement acceptance: FR-§5.3-012 | Hard duration cap by review type. |
| T-L5-UT-054 | L5 | UT | T1 | FR-§5.3-013 | Requirement acceptance: FR-§5.3-013 | Segment before analysis. |
| T-L5-UX-039 | L5 | UX | T1 | FR-§5.3-014 | Requirement acceptance: FR-§5.3-014 | Follow-up chat scoped to reviewed evidence. |
| T-L5-SEC-004 | L5 | SEC | T2/T3 | FR-§5.3-015 | Requirement acceptance: FR-§5.3-015 | Raw VOD retention policy. |
| T-L5-UT-055 | L5 | UT | T1 | FR-§5.3-016 | Requirement acceptance: FR-§5.3-016 | Limited-data output instead of over-spending to make weak evidence sound confident. |
| T-L5-UX-040 | L5 | UX | T1 | FR-§5.3-017 | Requirement acceptance: FR-§5.3-017 | One pass covers the scoped render/upload, analysis, quality gate, and Coach Card publication for that review. |
| T-L5-IT-004 | L5 | IT | T2/T3 | FR-§5.3-018 | Requirement acceptance: FR-§5.3-018 | A technical render/upload/analysis failure restores the pass or credit automatically. |
| T-L5-CT-001 | L5 | CT | T2/T3 | FR-§5.3-019 | Requirement acceptance: FR-§5.3-019 | A limited or partial result consumes the pass only if it is a usable review and the user accepts it where required. |
| T-L5-UT-056 | L5 | UT | T1 | FR-§5.3-020 | Requirement acceptance: FR-§5.3-020 | The output includes one positive behavior and one next-three-games habit, not only timestamped critique. |
| T-L5-UX-041 | L5 | UX | T1 | FR-§5.4-001 | Requirement acceptance: FR-§5.4-001 | Serve serious recurring users who want repeated VOD-backed review. |
| T-L5-UX-042 | L5 | UX | T1 | FR-§5.4-002 | Requirement acceptance: FR-§5.4-002 | VOD review should be usage-metered with credits or review units. |
| T-L5-UX-043 | L5 | UX | T1 | FR-§5.4-003 | Requirement acceptance: FR-§5.4-003 | A monthly Pro/VOD plan starts with review credits. Priority processing, clip library, and timestamp-aware chat are added only after their operational and chat layers are stable. |
| T-L5-UT-057 | L5 | UT | T1 | FR-§5.4-004 | Requirement acceptance: FR-§5.4-004 | Do not imply unlimited full-game video analysis. |
| T-L5-UX-044 | L5 | UX | T1 | FR-§5.4-005 | Requirement acceptance: FR-§5.4-005 | One VOD Review Pass or one credit should cover render, analysis, and Coach Card publication for the scoped review; users should not feel charged separately for every tiny processing step. |
| T-L5-UX-045 | L5 | UX | T1 | FR-§5.4-006 | Requirement acceptance: FR-§5.4-006 | Credits are consumed only after a usable review is produced. |
| T-L5-IT-005 | L5 | IT | T2/T3 | FR-§5.4-007 | Requirement acceptance: FR-§5.4-007 | Failed technical jobs refund automatically. |
| T-L5-CT-002 | L5 | CT | T2/T3 | FR-§5.4-008 | Requirement acceptance: FR-§5.4-008 | Partial jobs either refund or ask the user to accept the partial result before consuming credits. |
| T-L5-SEC-005 | L5 | SEC | T2/T3 | FR-§5.4-009 | Requirement acceptance: FR-§5.4-009 | Monthly credits may roll over for one billing cycle with a cap. |
| T-L5-UT-058 | L5 | UT | T1 | FR-§5.4-010 | Requirement acceptance: FR-§5.4-010 | Core users can buy VOD credits as add-ons. |
| T-L5-UX-046 | L5 | UX | T1 | FR-§5.4-011 | Requirement acceptance: FR-§5.4-011 | VOD Review Pass users can upgrade into recurring Pro credits after a strong one-off review experience. |
| T-L5-UX-047 | L5 | UX | T1 | FR-§5.4-012 | Requirement acceptance: FR-§5.4-012 | Pro credits are for recurring film review, not generic premium access. |
| T-L5-UX-048 | L5 | UX | T1 | FR-§5.4-013 | Requirement acceptance: FR-§5.4-013 | Core Habit Coach is included or clearly required for continuity features. |
| T-L5-UT-059 | L5 | UT | T1 | FR-§5.4-014 | Requirement acceptance: FR-§5.4-014 | Priority processing is advertised only if operationally supportable. |
| T-L5-UT-060 | L5 | UT | T1 | FR-§5.4-015 | Requirement acceptance: FR-§5.4-015 | Timestamp-aware follow-up is included only after controlled chat is stable. |
| T-L5-PERF-003 | L5 | PERF | T4 | FR-§5.4-016 | Requirement acceptance: FR-§5.4-016 | Native/local capture is not packaged as an available Pro benefit until its entry criteria are met. |
| T-L5-IT-006 | L5 | IT | T2/T3 | FR-§5.4-017 | Requirement acceptance: FR-§5.4-017 | Upload game footage. |
| T-L5-UX-049 | L5 | UX | T1 | FR-§5.4-018 | Requirement acceptance: FR-§5.4-018 | Replay-rendered selected-moment review where supported, with manual selected-moment video fallback. |
| T-L5-UX-050 | L5 | UX | T1 | FR-§5.4-019 | Requirement acceptance: FR-§5.4-019 | AI reviews selected moments first, then role phases and full games only after those later layers exist. |
| T-L5-UT-061 | L5 | UT | T1 | FR-§5.4-020 | Requirement acceptance: FR-§5.4-020 | Timestamped coaching. |
| T-L5-UX-051 | L5 | UX | T1 | FR-§5.4-021 | Requirement acceptance: FR-§5.4-021 | VOD coaching across only the scoped reviewed window at first; broader lane, jungle, macro, and full-game dimensions are added only as corresponding review scopes exist. |
| T-L5-CT-003 | L5 | CT | T2/T3 | FR-§5.4-022 | Requirement acceptance: FR-§5.4-022 | Laner-specific review after the relevant role/scope layer exists: trading patterns, wave control, level timers, recall windows, roam windows, matchup execution, pressure conversion, and side-lane assignments. |
| T-L5-UX-052 | L5 | UX | T1 | FR-§5.4-023 | Requirement acceptance: FR-§5.4-023 | Jungler-specific review after jungle expansion exists: clear quality, pathing choice, lane priority reads, tracking, invade windows, gank selection, objective sequencing, reset timing, and covering/counterganking decisions. |
| T-L5-UX-053 | L5 | UX | T1 | FR-§5.4-024 | Requirement acceptance: FR-§5.4-024 | Support-specific review after support expansion exists: lane pressure, roam timers, ward lines, recall sync, objective setup, engage/disengage discipline, and pairing with the jungler. |
| T-L5-UT-062 | L5 | UT | T1 | FR-§5.4-025 | Requirement acceptance: FR-§5.4-025 | Compare intended play vs actual play. |
| T-L5-UT-063 | L5 | UT | T1 | FR-§5.4-026 | Requirement acceptance: FR-§5.4-026 | Positive feedback and strengths. |
| T-L5-SEC-006 | L5 | SEC | T2/T3 | FR-§5.4-027 | Requirement acceptance: FR-§5.4-027 | Exportable coaching report. |
| T-L5-SEC-007 | L5 | SEC | T2/T3 | FR-§5.4-028 | Requirement acceptance: FR-§5.4-028 | Explicit VOD upload consent, retention controls, private-by-default assets, redacted sharing, clip deletion, and share-link revocation. |
| T-L5-UT-064 | L5 | UT | T1 | FR-§5.4-029 | Requirement acceptance: FR-§5.4-029 | Optional clip library for repeated mistakes. |
| T-L5-UX-054 | L5 | UX | T1 | FR-§5.4-030 | Requirement acceptance: FR-§5.4-030 | Ask-the-Coach chat over VOD-reviewed games with timestamp-aware answers. |
| T-L5-UT-065 | L5 | UT | T1 | FR-§5.4-031 | Requirement acceptance: FR-§5.4-031 | Ability to ask follow-up questions against exact VOD-sourced findings and clips. |
| T-L5-PERF-004 | L5 | PERF | T4 | FR-§5.4-032 | Requirement acceptance: FR-§5.4-032 | Auto-record through optional native/local capture later, where possible. |
| T-L5-PERF-005 | L5 | PERF | T4 | FR-§5.4-033 | Requirement acceptance: FR-§5.4-033 | Replay-based segment capture later, where possible. |
| T-L5-UX-055 | L5 | UX | T1 | FR-§5.4-034 | Requirement acceptance: FR-§5.4-034 | Native/local capture only after its entry criteria are met and separately reviewed for post-game-only behavior. |
| T-L5-UX-056 | L5 | UX | T1 | FR-§5.4-035 | Requirement acceptance: FR-§5.4-035 | Detailed enough to feel like a serious coach reviewed the game. |
| T-L5-UT-066 | L5 | UT | T1 | FR-§5.4-036 | Requirement acceptance: FR-§5.4-036 | Prioritize high-impact moments instead of nitpicking every minor mechanical error. |
| T-L5-UT-067 | L5 | UT | T1 | FR-§5.4-037 | Requirement acceptance: FR-§5.4-037 | The premium promise is that users can see the moment, read the reasoning, ask follow-up questions, and leave with one habit to drill. |
| T-L5-PERF-006 | L5 | PERF | T4 | FR-§5.5-001 | Requirement acceptance: FR-§5.5-001 | Optional native/local capture app. |
| T-L5-UT-068 | L5 | UT | T1 | FR-§5.5-002 | Requirement acceptance: FR-§5.5-002 | Local active-game data logging. |
| T-L5-UT-069 | L5 | UT | T1 | FR-§5.5-003 | Requirement acceptance: FR-§5.5-003 | Better timestamp accuracy. |
| T-L5-UT-070 | L5 | UT | T1 | FR-§5.5-004 | Requirement acceptance: FR-§5.5-004 | Local detection of game start/end. |
| T-L5-IT-007 | L5 | IT | T2/T3 | FR-§5.5-005 | Requirement acceptance: FR-§5.5-005 | Upload of local logs after match. |
| T-L5-UT-071 | L5 | UT | T1 | FR-§5.5-006 | Requirement acceptance: FR-§5.5-006 | Auto-recording where possible. |
| T-L5-PERF-007 | L5 | PERF | T4 | FR-§5.5-007 | Requirement acceptance: FR-§5.5-007 | Replay-based segment capture where possible. |
| T-L5-IT-008 | L5 | IT | T2/T3 | FR-§5.5-008 | Requirement acceptance: FR-§5.5-008 | Upload queue management. |
| T-L5-SEC-008 | L5 | SEC | T2/T3 | FR-§5.5-009 | Requirement acceptance: FR-§5.5-009 | Consented local logging during the game is allowed only as capture for later review. |
| T-L5-UT-072 | L5 | UT | T1 | FR-§5.5-010 | Requirement acceptance: FR-§5.5-010 | Coaching output after the game only. |
| T-L5-SEC-009 | L5 | SEC | T2/T3 | FR-§5.5-011 | Requirement acceptance: FR-§5.5-011 | During an active match, optional native/local capture may show only capture/logging status and privacy controls. |
| T-L5-CC-004 | L5 | CC | T1 | FR-§5.5-012 | Requirement acceptance: FR-§5.5-012 | No live tactical advice, live contextual stats, objective timers, enemy tracking, performance labels, alerts, coach chat, evidence drawers, or report previews. |
| T-L5-UX-057 | L5 | UX | T1 | FR-§5.6-001 | Requirement acceptance: FR-§5.6-001 | Premium serious-player tier focused on deeper AI review, stronger personalization, and model improvement from user feedback. |
| T-L5-UX-058 | L5 | UX | T1 | FR-§5.6-002 | Requirement acceptance: FR-§5.6-002 | More full-game VOD review credits. |
| T-L5-UT-073 | L5 | UT | T1 | FR-§5.6-003 | Requirement acceptance: FR-§5.6-003 | Deeper longitudinal pattern analysis. |
| T-L5-UT-074 | L5 | UT | T1 | FR-§5.6-004 | Requirement acceptance: FR-§5.6-004 | Weekly AI-generated improvement plan. |
| T-L5-UT-075 | L5 | UT | T1 | FR-§5.6-005 | Requirement acceptance: FR-§5.6-005 | Advanced practice drills. |
| T-L5-UT-076 | L5 | UT | T1 | FR-§5.6-006 | Requirement acceptance: FR-§5.6-006 | Role/champion specialization. |
| T-L5-UT-077 | L5 | UT | T1 | FR-§5.6-007 | Requirement acceptance: FR-§5.6-007 | Champion-pool optimization. |
| T-L5-UX-059 | L5 | UX | T1 | FR-§5.6-008 | Requirement acceptance: FR-§5.6-008 | Chat can reference every reviewed game, pattern, habit, and completed drill. |
| T-L5-UT-078 | L5 | UT | T1 | FR-§5.6-009 | Requirement acceptance: FR-§5.6-009 | Optional user feedback loop where players rate findings so the AI coach improves over time. |
| T-L5-UX-060 | L5 | UX | T1 | FR-§5.7-001 | Requirement acceptance: FR-§5.7-001 | Never use "unlock the real review" or copy that invalidates the timeline Coach Card. |
| T-L5-UX-061 | L5 | UX | T1 | FR-§5.7-002 | Requirement acceptance: FR-§5.7-002 | The missing-evidence explanation must stand on its own before the CTA. |
| T-L5-UX-062 | L5 | UX | T1 | FR-§5.7-003 | Requirement acceptance: FR-§5.7-003 | The first Free experience should not show visible upgrade prompts until after the user has received a complete Coach Card and habit. |
| T-L5-UX-063 | L5 | UX | T1 | FR-§5.7-004 | Requirement acceptance: FR-§5.7-004 | Public VOD upgrade prompts should wait until selected-window render success/failure states are real enough that "Review this moment with VOD" is credible. |
| T-L5-IT-009 | L5 | IT | T2/T3 | FR-§5.7-005 | Requirement acceptance: FR-§5.7-005 | Trigger: a finding is estimated from stats or timeline, and the claim involves spacing, wave state, teamfight positioning, target selection, cooldown trading, or mechanics. |
| T-L5-UX-064 | L5 | UX | T1 | FR-§5.7-006 | Requirement acceptance: FR-§5.7-006 | Copy direction: "This review can see the timing and outcome, but not the exact spacing or wave state. VOD review can confirm visible game-state details for this moment." |
| T-L5-UX-065 | L5 | UX | T1 | FR-§5.7-007 | Requirement acceptance: FR-§5.7-007 | CTA: Review this moment with VOD. |
| T-L5-UX-066 | L5 | UX | T1 | FR-§5.7-008 | Requirement acceptance: FR-§5.7-008 | Trigger: a question or claim would require camera/map awareness, screen attention, cursor-visible mechanics, or what the player saw. |
| T-L5-UX-067 | L5 | UX | T1 | FR-§5.7-009 | Requirement acceptance: FR-§5.7-009 | Copy direction: "Replay-rendered VOD can show the game world, but not your original camera or screen attention. Player-POV video would be needed to review that claim." |
| T-L5-UX-068 | L5 | UX | T1 | FR-§5.7-010 | Requirement acceptance: FR-§5.7-010 | CTA: Upload player-POV video only when that fallback is supported. |
| T-L5-UT-079 | L5 | UT | T1 | FR-§5.7-011 | Requirement acceptance: FR-§5.7-011 | Trigger: the report discusses recall timing, item-spike timing, objective setup windows, first clear, or reset discipline. |
| T-L5-UX-069 | L5 | UX | T1 | FR-§5.7-012 | Requirement acceptance: FR-§5.7-012 | Copy direction: "Future local capture could make this timing review more precise by capturing your local game state after the match." |
| T-L5-UX-070 | L5 | UX | T1 | FR-§5.7-013 | Requirement acceptance: FR-§5.7-013 | CTA: Join the local-capture waitlist once that feature exists. |
| T-L5-UT-080 | L5 | UT | T1 | FR-§5.7-014 | Requirement acceptance: FR-§5.7-014 | Trigger: a Free user has multiple Coach Cards with similar findings. |
| T-L5-UX-071 | L5 | UX | T1 | FR-§5.7-015 | Requirement acceptance: FR-§5.7-015 | Copy direction: "This may be a recurring pattern. Core Habit Coach tracks it across your games and turns it into a focus habit." |
| T-L5-UX-072 | L5 | UX | T1 | FR-§5.7-016 | Requirement acceptance: FR-§5.7-016 | CTA: Start mistake memory. |
| T-L5-UT-081 | L5 | UT | T1 | FR-§5.7-017 | Requirement acceptance: FR-§5.7-017 | Trigger: a Free user clicks "Ask about this moment" or a non-Pro user asks a timestamp-aware VOD follow-up beyond included limits. |
| T-L5-UX-073 | L5 | UX | T1 | FR-§5.7-018 | Requirement acceptance: FR-§5.7-018 | Copy direction: "Follow-up answers are grounded in reviewed evidence. Core Habit Coach can include limited Coach Card follow-up; VOD Review can add timestamp-aware clip follow-up once controlled chat is stable; future local-log review can make timing answers m |
| T-L5-UX-074 | L5 | UX | T1 | FR-§5.7-019 | Requirement acceptance: FR-§5.7-019 | CTA: Unlock reviewed-game chat. |
| T-L5-UX-075 | L5 | UX | T1 | FR-§5.7-020 | Requirement acceptance: FR-§5.7-020 | Trigger: a Free user wants more reviewed moments, habit attempts, or evidence-backed continuity after receiving a complete Coach Card. |
| T-L5-UX-076 | L5 | UX | T1 | FR-§5.7-021 | Requirement acceptance: FR-§5.7-021 | Copy direction: "Free gives you one useful coach memo. Core Habit Coach keeps the habit active, reviews more moments, and shows whether the pattern improves across your next games." |
| T-L5-UX-077 | L5 | UX | T1 | FR-§5.7-022 | Requirement acceptance: FR-§5.7-022 | CTA: Track this habit. |
| T-L5-IT-010 | L5 | IT | T2/T3 | FR-§5.7-023 | Requirement acceptance: FR-§5.7-023 | Trigger: a user uploads a VOD or asks to visually confirm a \`stat_inferred\` finding. |
| T-L5-UX-078 | L5 | UX | T1 | FR-§5.7-024 | Requirement acceptance: FR-§5.7-024 | Copy direction: "VOD review uses credits because video analysis is processed per review. This selected-moment review costs 1 credit." |
| T-L5-UX-079 | L5 | UX | T1 | FR-§5.7-025 | Requirement acceptance: FR-§5.7-025 | CTA: Use credits. |
| T-L0-UT-001 | L0 | UT | T1 | FR-§6.1-001 | Requirement acceptance: FR-§6.1-001 | Package manager: \`pnpm\` |
| T-L0-UT-002 | L0 | UT | T1 | FR-§6.1-002 | Requirement acceptance: FR-§6.1-002 | Monorepo tooling: \`pnpm workspaces\` plus Turborepo later if needed |
| T-L0-UT-003 | L0 | UT | T1 | FR-§6.1-003 | Requirement acceptance: FR-§6.1-003 | Primary app: Next.js App Router, TypeScript |
| T-L0-SEC-001 | L0 | SEC | T2/T3 | FR-§6.1-004 | Requirement acceptance: FR-§6.1-004 | Shared UI: React, Tailwind CSS, shadcn-style primitives or equivalent local components |
| T-L0-IT-001 | L0 | IT | T2/T3 | FR-§6.1-005 | Requirement acceptance: FR-§6.1-005 | API/backend: Python FastAPI service |
| T-L0-UT-004 | L0 | UT | T1 | FR-§6.1-006 | Requirement acceptance: FR-§6.1-006 | ORM/migrations: SQLAlchemy 2.x plus Alembic |
| T-L0-SEC-002 | L0 | SEC | T2/T3 | FR-§6.1-007 | Requirement acceptance: FR-§6.1-007 | Validation/schemas: Pydantic plus shared JSON Schema contracts generated from \`packages/coaching-schema\` where useful |
| T-L0-IT-002 | L0 | IT | T2/T3 | FR-§6.1-008 | Requirement acceptance: FR-§6.1-008 | AI/video workers: Python worker service |
| T-L0-IT-003 | L0 | IT | T2/T3 | FR-§6.1-009 | Requirement acceptance: FR-§6.1-009 | Replay render workers: isolated server-side render workers that can run compatible League client/replay environments, render selected \`.rofl\` windows, and upload WebM/MP4 outputs |
| T-L0-IT-004 | L0 | IT | T2/T3 | FR-§6.1-010 | Requirement acceptance: FR-§6.1-010 | Worker framework: Celery, Dramatiq, or RQ; choose one during scaffold, with Redis as broker/queue transport and Postgres as durable job authority |
| T-L0-IT-005 | L0 | IT | T2/T3 | FR-§6.1-011 | Requirement acceptance: FR-§6.1-011 | Deployment: Railway for the MVP API, web app if not on Vercel, Redis, AI/video workers, render orchestration, and non-specialized backend services |
| T-L0-CT-001 | L0 | CT | T2/T3 | FR-§6.1-012 | Requirement acceptance: FR-§6.1-012 | Replay render execution: a specialized host class by default until proven otherwise. The worker contract must be able to run on a Windows/macOS-capable GPU/display host, cloud workstation, bare-metal render box, Kubernetes worker pool, or another approved envi |
| T-L0-IT-006 | L0 | IT | T2/T3 | FR-§6.1-013 | Requirement acceptance: FR-§6.1-013 | Database: Supabase Postgres as primary source of truth |
| T-L0-IT-007 | L0 | IT | T2/T3 | FR-§6.1-014 | Requirement acceptance: FR-§6.1-014 | Vector/retrieval: Postgres full-text plus \`pgvector\` inside Supabase Postgres when chat/memory retrieval begins |
| T-L0-UX-001 | L0 | UX | T1 | FR-§6.1-015 | Requirement acceptance: FR-§6.1-015 | Cache/queue: Railway Redis or equivalent managed Redis for queue transport, caching, and transient coordination; durable state remains in Postgres |
| T-L0-IT-008 | L0 | IT | T2/T3 | FR-§6.1-016 | Requirement acceptance: FR-§6.1-016 | Object storage: Cloudflare R2 or Supabase Storage for \`.rofl\`, WebM/MP4, clips, frames, and generated artifacts |
| T-L0-IT-009 | L0 | IT | T2/T3 | FR-§6.1-017 | Requirement acceptance: FR-§6.1-017 | AI provider: OpenAI API directly through the Responses API for MVP analysis and synthesis |
| T-L0-UX-002 | L0 | UX | T1 | FR-§6.1-018 | Requirement acceptance: FR-§6.1-018 | Optional native companion: deferred local logging/auto-record only after replay-rendered web review proves value |
| T-L0-SEC-003 | L0 | SEC | T2/T3 | FR-§6.1-019 | Requirement acceptance: FR-§6.1-019 | Auth/billing: Supabase Auth or Clerk plus Stripe; prefer Supabase Auth if the project leans into Supabase for database/storage |
| T-L0-UX-003 | L0 | UX | T1 | FR-§6.2-001 | Requirement acceptance: FR-§6.2-001 | Product UI. |
| T-L0-CC-001 | L0 | CC | T1 | FR-§6.2-002 | Requirement acceptance: FR-§6.2-002 | Riot/API ingestion. |
| T-L0-IT-010 | L0 | IT | T2/T3 | FR-§6.2-003 | Requirement acceptance: FR-§6.2-003 | Replay rendering. |
| T-L0-UT-005 | L0 | UT | T1 | FR-§6.2-004 | Requirement acceptance: FR-§6.2-004 | Coaching analysis. |
| T-L0-UT-006 | L0 | UT | T1 | FR-§6.2-005 | Requirement acceptance: FR-§6.2-005 | Video processing. |
| T-L0-UT-007 | L0 | UT | T1 | FR-§6.2-006 | Requirement acceptance: FR-§6.2-006 | Evidence and mistake memory. |
| T-L0-UX-004 | L0 | UX | T1 | FR-§6.2-007 | Requirement acceptance: FR-§6.2-007 | Reviewed-game chat. |
| T-L0-UX-005 | L0 | UX | T1 | FR-§6.2-008 | Requirement acceptance: FR-§6.2-008 | Do not require a native app for the initial \`.rofl\` review flow. Native/local capture work must not be introduced until its layer entry criteria are met. |
| T-L0-SEC-004 | L0 | SEC | T2/T3 | FR-§6.2-009 | Requirement acceptance: FR-§6.2-009 | Shared schemas may include forward-compatible optional fields for VOD, chat, and local logs, but production database migrations and APIs should stay layer-gated. |
| T-L0-SEC-005 | L0 | SEC | T2/T3 | FR-§6.2-010 | Requirement acceptance: FR-§6.2-010 | Component admission rule: every component in Layers 0-5 must directly support reviewed moments, claim-level evidence, one-habit UX, selected-window VOD proof, mistake-memory attempts, privacy/deletion, account ownership, billing/credits for scoped reviews, or  |
| T-L0-SEC-006 | L0 | SEC | T2/T3 | FR-§6.2-011 | Requirement acceptance: FR-§6.2-011 | User-burden rule: complexity belongs in backend evidence, job, render, storage, quality, deletion, and credit systems. The normal user workflow must not expand beyond account lookup/linking, match selection, optional \`.rofl\` upload or fallback video upload,  |
| T-L0-IT-011 | L0 | IT | T2/T3 | FR-§6.3-001 | Requirement acceptance: FR-§6.3-001 | Use Supabase Postgres as the primary database. |
| T-L0-IT-012 | L0 | IT | T2/T3 | FR-§6.3-002 | Requirement acceptance: FR-§6.3-002 | Use Postgres constraints, migrations, transactions, SQL joins, JSONB, and audit tables for durable state. |
| T-L0-UX-006 | L0 | UX | T1 | FR-§6.3-003 | Requirement acceptance: FR-§6.3-003 | Use \`pgvector\` inside Postgres for reviewed-game memory/chat retrieval once that layer begins. |
| T-L0-IT-013 | L0 | IT | T2/T3 | FR-§6.3-004 | Requirement acceptance: FR-§6.3-004 | Use Railway for deployable backend services and workers during MVP: API service, Redis, AI/video workers, scheduler/queue consumers, and render orchestration services where feasible. |
| T-L0-IT-014 | L0 | IT | T2/T3 | FR-§6.3-005 | Requirement acceptance: FR-§6.3-005 | Use Cloudflare R2 or Supabase Storage for heavyweight files and artifacts. |
| T-L0-SEC-007 | L0 | SEC | T2/T3 | FR-§6.3-006 | Requirement acceptance: FR-§6.3-006 | Keep replay rendering as an isolated execution subsystem. Railway may own dispatcher/orchestrator responsibilities, but the League replay renderer itself must be portable to specialized render hosts without changing API contracts, object keys, idempotency keys |
| T-L0-SEC-008 | L0 | SEC | T2/T3 | FR-§6.3-007 | Requirement acceptance: FR-§6.3-007 | Convex: good for reactive apps, but not ideal for this project's relational evidence model, SQL reporting, Postgres constraints, \`pgvector\`, billing auditability, and durable job state. |
| T-L0-SEC-009 | L0 | SEC | T2/T3 | FR-§6.3-008 | Requirement acceptance: FR-§6.3-008 | SpacetimeDB/Spaceline-style unified database-runtime architecture: interesting for realtime stateful apps, but too specialized and less proven for this SaaS/video/AI pipeline. This project needs mature Postgres, object storage, long-running workers, billing, p |
| T-L0-IT-015 | L0 | IT | T2/T3 | FR-§6.3-009 | Requirement acceptance: FR-§6.3-009 | Postgres is the durable authority. Redis can accelerate queues/cache, and object storage holds large files, but neither replaces Postgres job/evidence/report state. |
| T-L0-UT-008 | L0 | UT | T1 | FR-§7.1-001 | Requirement acceptance: FR-§7.1-001 | Raw source snapshots are the retained external inputs while they are allowed to exist. |
| T-L0-UT-009 | L0 | UT | T1 | FR-§7.1-002 | Requirement acceptance: FR-§7.1-002 | Normalized match/player facts support joins, filters, idempotency, and deterministic heuristics, but do not replace raw snapshots. |
| T-L0-SEC-010 | L0 | SEC | T2/T3 | FR-§7.1-003 | Requirement acceptance: FR-§7.1-003 | Derived metrics are reproducible artifacts with schema versions, input digests, lineage, deletion status, and retrieval eligibility. |
| T-L0-UT-010 | L0 | UT | T1 | FR-§7.1-004 | Requirement acceptance: FR-§7.1-004 | \`evidence_items\` are citation targets derived from raw, normalized, metric, VOD, or local-log sources. |
| T-L0-UT-011 | L0 | UT | T1 | FR-§7.1-005 | Requirement acceptance: FR-§7.1-005 | \`coaching_claims\` are the enforceable truth grain for published coaching assertions. |
| T-L0-UX-007 | L0 | UX | T1 | FR-§7.1-006 | Requirement acceptance: FR-§7.1-006 | \`coaching_findings\` are the durable user-facing coaching units that group claims into one reviewed moment or habit-relevant assertion. |
| T-L0-IT-016 | L0 | IT | T2/T3 | FR-§7.1-007 | Requirement acceptance: FR-§7.1-007 | Reports are publication envelopes and may denormalize for rendering; they do not own coaching truth. |
| T-L0-UT-012 | L0 | UT | T1 | FR-§7.1-008 | Requirement acceptance: FR-§7.1-008 | Mistake memory stores eligible pattern occurrences that cite findings/claims/evidence; it does not become uncited model memory. |
| T-L0-SEC-011 | L0 | SEC | T2/T3 | FR-§7.1-009 | Requirement acceptance: FR-§7.1-009 | Chat chunks are retrieval artifacts derived from published, non-deleted sources; they are never a second source of truth. |
| T-L0-SEC-012 | L0 | SEC | T2/T3 | FR-§7.1-010 | Requirement acceptance: FR-§7.1-010 | Raw source data is append-only while retained, but deletion requests must delete, tombstone, or deidentify source records according to the retention/deletion policy and immediately disable retrieval from derived objects. |
| T-L0-CT-002 | L0 | CT | T2/T3 | FR-§7.1-011 | Requirement acceptance: FR-§7.1-011 | Analysis outputs are versioned and replaceable. |
| T-L0-IT-017 | L0 | IT | T2/T3 | FR-§7.1-012 | Requirement acceptance: FR-§7.1-012 | Evidence refs are addressable by the API and renderable in an evidence drawer. |
| T-L0-UX-008 | L0 | UX | T1 | FR-§7.1-013 | Requirement acceptance: FR-§7.1-013 | Chat retrieves only published reviewed evidence inside an explicit user/match scope. |
| T-L0-SEC-013 | L0 | SEC | T2/T3 | FR-§7.1-014 | Requirement acceptance: FR-§7.1-014 | Retrieval disabling is synchronous. Hard deletion, report revision, storage cleanup, vector cleanup, and model-artifact redaction may be asynchronous, but deleted or disabled sources must be excluded before retrieval, rendering, sharing, memory promotion, or m |
| T-L0-CC-002 | L0 | CC | T1 | FR-§7.1-015 | Requirement acceptance: FR-§7.1-015 | Optional local logs are late-arriving enrichment, not a separate live-coaching path. |
| T-L0-UT-013 | L0 | UT | T1 | FR-§7.1-016 | Requirement acceptance: FR-§7.1-016 | A \`coaching_finding\` is the durable coaching unit shown to the user. A "VOD finding" is not a separate canonical entity; it is a \`coaching_finding\` backed by VOD evidence. |
| T-L0-CT-003 | L0 | CT | T2/T3 | FR-§7.1-017 | Requirement acceptance: FR-§7.1-017 | A \`coaching_claim\` is the smallest publishable unit of truth inside a finding. Claims carry their own support label, evidence refs, confidence, known/inferred/unknown limits, source/session eligibility result, and publication status. |
| T-L0-UT-014 | L0 | UT | T1 | FR-§7.1-018 | Requirement acceptance: FR-§7.1-018 | An \`evidence_item\` is a user-facing citation target, not a raw data dump. |
| T-L0-IT-018 | L0 | IT | T2/T3 | FR-§7.1-019 | Requirement acceptance: FR-§7.1-019 | A support label describes the strongest support behind a claim. Canonical persisted values are \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, \`knowledge_based\`, and \`limited_data\`. |
| T-L0-CC-003 | L0 | CC | T1 | FR-§7.1-020 | Requirement acceptance: FR-§7.1-020 | \`source_type\` describes the concrete origin, such as \`riot_timeline_event\`, \`derived_metric\`, \`vod_segment\`, or \`local_log_window\`. |
| T-L0-IT-019 | L0 | IT | T2/T3 | FR-§7.1-021 | Requirement acceptance: FR-§7.1-021 | A report is a generated publication envelope. It may denormalize findings for rendering but must reference durable finding and evidence IDs. |
| T-L0-UT-015 | L0 | UT | T1 | FR-§7.1-022 | Requirement acceptance: FR-§7.1-022 | A practice habit is the user's current assignment. A mistake pattern or strength pattern is the recurring theme that may promote a habit. |
| T-L0-UT-016 | L0 | UT | T1 | FR-§7.1-023 | Requirement acceptance: FR-§7.1-023 | Local logs are post-game enrichment sources. Chat chunks are retrieval artifacts derived from published sources, not a second source of truth. |
| T-L0-UT-017 | L0 | UT | T1 | FR-§8.1-001 | Requirement acceptance: FR-§8.1-001 | \`users\` |
| T-L0-SEC-014 | L0 | SEC | T2/T3 | FR-§8.1-002 | Requirement acceptance: FR-§8.1-002 | \`tenants\` or an explicit single-user tenant model |
| T-L0-SEC-015 | L0 | SEC | T2/T3 | FR-§8.1-003 | Requirement acceptance: FR-§8.1-003 | \`consent_records\`, \`privacy_deletion_requests\`, \`export_requests\` |
| T-L0-UT-018 | L0 | UT | T1 | FR-§8.1-004 | Requirement acceptance: FR-§8.1-004 | \`source_sessions\` |
| T-L0-UT-019 | L0 | UT | T1 | FR-§8.1-005 | Requirement acceptance: FR-§8.1-005 | \`source_objects\` |
| T-L0-UT-020 | L0 | UT | T1 | FR-§8.1-006 | Requirement acceptance: FR-§8.1-006 | \`source_lineage_edges\` |
| T-L0-IT-020 | L0 | IT | T2/T3 | FR-§8.1-007 | Requirement acceptance: FR-§8.1-007 | \`storage_objects\` |
| T-L0-CC-004 | L0 | CC | T1 | FR-§8.1-008 | Requirement acceptance: FR-§8.1-008 | \`riot_account_profiles\` |
| T-L0-CC-005 | L0 | CC | T1 | FR-§8.1-009 | Requirement acceptance: FR-§8.1-009 | \`user_riot_account_links\` |
| T-L0-UT-021 | L0 | UT | T1 | FR-§8.1-010 | Requirement acceptance: FR-§8.1-010 | \`manual_lookup_sessions\` |
| T-L0-UT-022 | L0 | UT | T1 | FR-§8.1-011 | Requirement acceptance: FR-§8.1-011 | \`matches\` |
| T-L0-CC-006 | L0 | CC | T1 | FR-§8.1-012 | Requirement acceptance: FR-§8.1-012 | \`riot_raw_snapshots\` |
| T-L0-UT-023 | L0 | UT | T1 | FR-§8.1-013 | Requirement acceptance: FR-§8.1-013 | \`match_participants\` |
| T-L0-UT-024 | L0 | UT | T1 | FR-§8.1-014 | Requirement acceptance: FR-§8.1-014 | \`user_match_subjects\` |
| T-L0-UT-025 | L0 | UT | T1 | FR-§8.1-015 | Requirement acceptance: FR-§8.1-015 | \`derived_metrics\` |
| T-L0-IT-021 | L0 | IT | T2/T3 | FR-§8.1-016 | Requirement acceptance: FR-§8.1-016 | \`analysis_jobs\` |
| T-L0-UX-009 | L0 | UX | T1 | FR-§8.1-017 | Requirement acceptance: FR-§8.1-017 | \`review_windows\` |
| T-L0-UX-010 | L0 | UX | T1 | FR-§8.1-018 | Requirement acceptance: FR-§8.1-018 | \`reviewed_moments\` |
| T-L0-UT-026 | L0 | UT | T1 | FR-§8.1-019 | Requirement acceptance: FR-§8.1-019 | \`player_match_reports\` |
| T-L0-UT-027 | L0 | UT | T1 | FR-§8.1-020 | Requirement acceptance: FR-§8.1-020 | \`coaching_findings\` |
| T-L0-UT-028 | L0 | UT | T1 | FR-§8.1-021 | Requirement acceptance: FR-§8.1-021 | \`coaching_claims\` |
| T-L0-UT-029 | L0 | UT | T1 | FR-§8.1-022 | Requirement acceptance: FR-§8.1-022 | \`evidence_items\` |
| T-L0-UT-030 | L0 | UT | T1 | FR-§8.1-023 | Requirement acceptance: FR-§8.1-023 | \`claim_evidence_refs\` |
| T-L0-UT-031 | L0 | UT | T1 | FR-§8.1-024 | Requirement acceptance: FR-§8.1-024 | \`finding_evidence_refs\` |
| T-L0-UT-032 | L0 | UT | T1 | FR-§8.1-025 | Requirement acceptance: FR-§8.1-025 | \`report_quality_checks\` |
| T-L0-UT-033 | L0 | UT | T1 | FR-§8.1-026 | Requirement acceptance: FR-§8.1-026 | \`model_attempt_artifacts\` |
| T-L0-UT-034 | L0 | UT | T1 | FR-§8.1-027 | Requirement acceptance: FR-§8.1-027 | Layer 2.5a: \`subscription_entitlements\`, \`usage_events\`, \`report_entitlement_snapshots\` for internal depth and usage scaffolding. |
| T-L0-CT-004 | L0 | CT | T2/T3 | FR-§8.1-028 | Requirement acceptance: FR-§8.1-028 | Layer 3A/3B: minimal \`replay_assets\`, \`replay_render_jobs\`, \`vod_assets\`, \`vod_analysis_jobs\`, and \`vod_segments\` needed for the selected-window VOD contract, replay-render canary, and manual video fallback. |
| T-L0-UX-011 | L0 | UX | T1 | FR-§8.1-029 | Requirement acceptance: FR-§8.1-029 | Layer 3.5: visible upgrade copy, locked-preview state, and missing-evidence CTA primitives after replay rendering has real success/failure states. |
| T-L0-UT-035 | L0 | UT | T1 | FR-§8.1-030 | Requirement acceptance: FR-§8.1-030 | Layer 4: \`practice_habits\`, \`habit_attempts\`, \`user_feedback_on_findings\`, \`mistake_patterns\`, \`mistake_pattern_occurrences\`. |
| T-L0-SEC-016 | L0 | SEC | T2/T3 | FR-§8.1-031 | Requirement acceptance: FR-§8.1-031 | Layer 5: \`review_credits\`, \`vod_credit_ledger\`, billing records, paid credit enforcement, and Stripe records only when the monetized beta begins. |
| T-L0-UX-012 | L0 | UX | T1 | FR-§8.1-032 | Requirement acceptance: FR-§8.1-032 | Layer 6: minimal \`coach_chat_threads\`, \`coach_chat_messages\`, and source-scoped knowledge chunks for controlled reviewed-moment follow-up. |
| T-L0-PERF-001 | L0 | PERF | T4 | FR-§8.1-033 | Requirement acceptance: FR-§8.1-033 | Layer 8: optional native/local capture tables such as \`local_capture_devices\`, \`local_log_sessions\`, \`local_log_batches\`, \`local_log_summaries\`. |
| T-L0-UX-013 | L0 | UX | T1 | FR-§8.1-034 | Requirement acceptance: FR-§8.1-034 | Layer 10: expanded \`coach_chat_threads\`, \`coach_chat_messages\`, and \`coach_knowledge_chunks\` for full reviewed-history chat. |
| T-L0-SEC-017 | L0 | SEC | T2/T3 | FR-§8.1-056 | Requirement acceptance: FR-§8.1-056 | Layer 0 / \`users\`, tenant primitives, consent/export/deletion requests, \`source_sessions\`, \`source_objects\`, \`source_lineage_edges\`, \`storage_objects\`, \`analysis_jobs\`, support-label enums, minimal \`model_attempt_artifacts\` / report/finding/claim |
| T-L0-CC-007 | L0 | CC | T1 | FR-§8.1-057 | Requirement acceptance: FR-§8.1-057 | Layer 1 / \`riot_account_profiles\`, \`user_riot_account_links\`, \`manual_lookup_sessions\`, \`matches\`, \`riot_raw_snapshots\`, \`match_participants\`, \`user_match_subjects\`, \`derived_metrics\`, initial \`evidence_items\`, \`review_windows\` / habit, cha |
| T-L0-CT-005 | L0 | CT | T2/T3 | FR-§8.1-058 | Requirement acceptance: FR-§8.1-058 | Layer 2 / \`player_match_reports\`, \`reviewed_moments\`, \`coaching_findings\`, \`coaching_claims\`, \`claim_evidence_refs\`, optional summary \`finding_evidence_refs\`, \`report_quality_checks\` / chat answer schema, VOD observation schema / \`coach_knowledg |
| T-L0-SEC-018 | L0 | SEC | T2/T3 | FR-§8.1-059 | Requirement acceptance: FR-§8.1-059 | Layer 2.5 / \`subscription_entitlements\`, \`usage_events\`, \`report_entitlement_snapshots\` / credit ledger schema, billing event schema, share-link schema / Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships / |
| T-L0-SEC-019 | L0 | SEC | T2/T3 | FR-§8.1-060 | Requirement acceptance: FR-§8.1-060 | Layer 3 / \`replay_assets\`, \`replay_render_jobs\`, \`vod_assets\`, \`vod_analysis_jobs\`, \`vod_segments\`, render environment/worker health if needed, VOD consent-specific fields / full-game VOD schema, native local logs / persistent memory writes unless La |
| T-L0-PERF-002 | L0 | PERF | T4 | FR-§8.1-061 | Requirement acceptance: FR-§8.1-061 | Layer 4 / \`mistake_patterns\`, \`mistake_pattern_occurrences\`, \`practice_habits\`, \`habit_attempts\`, \`user_feedback_on_findings\` / chat memory citations / paid credits unless Layer 5 active; native local capture / |
| T-L0-SEC-020 | L0 | SEC | T2/T3 | FR-§8.1-035 | Requirement acceptance: FR-§8.1-035 | Layers 1/2 should create only the core tables listed above plus any existing privacy/consent scaffolding needed for launch surfaces. |
| T-L0-CT-006 | L0 | CT | T2/T3 | FR-§8.1-036 | Requirement acceptance: FR-§8.1-036 | Layer 1/2 Coach Cards may include a primary next-game habit inside \`report_payload_json\`; persistent \`practice_habits\` and \`habit_attempts\` wait until Layer 4. |
| T-L0-CC-008 | L0 | CC | T1 | FR-§8.1-037 | Requirement acceptance: FR-§8.1-037 | Future table shapes may live as shared schema stubs or documented target shapes, but should not become production migrations until their layer begins. |
| T-L0-IT-022 | L0 | IT | T2/T3 | FR-§8.1-038 | Requirement acceptance: FR-§8.1-038 | VOD/replay-compatible nullable fields on \`evidence_items\`, \`coaching_claims\`, and \`coaching_findings\` are allowed in the MVP because they prevent later rewrites; production \`replay_assets\`, \`replay_render_jobs\`, \`vod_assets\`, \`vod_analysis_jobs\`, |
| T-L0-CT-007 | L0 | CT | T2/T3 | FR-§8.1-039 | Requirement acceptance: FR-§8.1-039 | Chat-compatible citation schemas are allowed in \`packages/coaching-schema\`; minimal \`coach_chat_threads\`, \`coach_chat_messages\`, and source-scoped knowledge chunks begin only when Layer 6 controlled follow-up begins, then expand in Layer 10. |
| T-L0-CT-008 | L0 | CT | T2/T3 | FR-§8.1-040 | Requirement acceptance: FR-§8.1-040 | Local-log schemas may be documented early, but native/local capture device tables, \`local_log_sessions\`, \`local_log_batches\`, and \`local_log_summaries\` wait until the optional native/local capture layer. |
| T-L0-SEC-021 | L0 | SEC | T2/T3 | FR-§8.1-041 | Requirement acceptance: FR-§8.1-041 | Tenant isolation is explicit even if the first consumer version uses \`tenant_id = user_id\`. All private source, report, evidence, memory, VOD, chat, and storage tables should carry \`tenant_id\` or join through a tenant-scoped parent so retrieval and deletio |
| T-L0-CC-009 | L0 | CC | T1 | FR-§8.1-042 | Requirement acceptance: FR-§8.1-042 | Manual Riot ID lookup must not create a durable ownership relationship. It may create an expiring preview session or a \`user_riot_account_link\` with \`verification_level=manual_preview\`, \`durable_features_allowed=false\`, and short retention. Production sa |
| T-L0-CC-010 | L0 | CC | T1 | FR-§8.1-043 | Requirement acceptance: FR-§8.1-043 | Manual-preview \`user_match_subjects\` must set \`ownership_verified=false\`, \`memory_allowed=false\`, \`private_chat_allowed=false\`, and \`share_profile_allowed=false\`. These flags may change only through RSO or another approved ownership-verification flow |
| T-L0-CT-009 | L0 | CT | T2/T3 | FR-§8.1-044 | Requirement acceptance: FR-§8.1-044 | Do not make embedded report JSON the primary store for findings. \`player_match_reports.report_payload_json\` can denormalize findings for fast rendering, but published findings should have stable \`coaching_findings.id\` values. |
| T-L0-UT-036 | L0 | UT | T1 | FR-§8.1-045 | Requirement acceptance: FR-§8.1-045 | Do not treat a finding-level support label as sufficient proof for all prose inside the finding. Store \`coaching_claims\` and claim-level evidence refs so every major assertion can be audited. |
| T-L0-IT-023 | L0 | IT | T2/T3 | FR-§8.1-046 | Requirement acceptance: FR-§8.1-046 | Do not publish or memory-promote findings that have not passed finding-level quality checks. \`limited_data\` findings may render with limitations, but they should not become active patterns unless later evidence satisfies promotion rules. |
| T-L0-UT-037 | L0 | UT | T1 | FR-§8.1-047 | Requirement acceptance: FR-§8.1-047 | Do not split VOD-sourced findings into a separate canonical table. VOD segment observations can remain segment artifacts, but publishable coaching claims should be stored in \`coaching_claims\` under \`coaching_findings\` and linked to \`evidence_items\`. |
| T-L0-UT-038 | L0 | UT | T1 | FR-§8.1-048 | Requirement acceptance: FR-§8.1-048 | Do not store local logs as one large \`event_log_json\` blob. Local logs should be sessioned, batched, checksummed, summarized, and linked to matches after completion. |
| T-L0-CC-011 | L0 | CC | T1 | FR-§8.1-049 | Requirement acceptance: FR-§8.1-049 | Store raw Riot snapshots by hash and never overwrite earlier snapshots. If Riot data changes on refetch, create a new snapshot and update the match's latest snapshot pointer. |
| T-L0-CT-010 | L0 | CT | T2/T3 | FR-§8.1-050 | Requirement acceptance: FR-§8.1-050 | Add embedding columns only with \`embedding_model\`, \`embedding_dim\`, \`chunk_schema_version\`, and \`source_hash\`, and only after the retrieval model choice is made. |
| T-L0-CC-012 | L0 | CC | T1 | FR-§8.1-051 | Requirement acceptance: FR-§8.1-051 | \`riot_raw_snapshots\` store immutable external inputs: match detail, timeline, endpoint, route, fetch time, payload hash, and parser version. |
| T-L0-UX-014 | L0 | UX | T1 | FR-§8.1-052 | Requirement acceptance: FR-§8.1-052 | \`matches\` and \`match_participants\` store only normalized facts needed for UI lists, filters, joins, idempotency, and common heuristics. |
| T-L0-SEC-022 | L0 | SEC | T2/T3 | FR-§8.1-053 | Requirement acceptance: FR-§8.1-053 | Derived metrics, such as CS phase metrics, death-before-objective windows, gold-spend windows, and build/rune evaluations, are first-class reproducible analysis artifacts with a metric key, schema version, input digest, source lineage, deletion status, retriev |
| T-L0-UT-039 | L0 | UT | T1 | FR-§8.1-054 | Requirement acceptance: FR-§8.1-054 | \`evidence_items\` are user-facing citation targets, not raw data dumps. They point to a raw snapshot path, derived metric, report section, VOD segment, local-log window, or mistake pattern. |
| T-L0-CT-011 | L0 | CT | T2/T3 | FR-§8.1-055 | Requirement acceptance: FR-§8.1-055 | \`player_match_reports\` are generated publication artifacts with schema/generator versions, input digest, quality status, and revision links. Do not overwrite published reports in place; create a new revision when VOD or local-log evidence arrives. |
| T-L0-UX-015 | L0 | UX | T1 | FR-§8.2-001 | Requirement acceptance: FR-§8.2-001 | \`vod_confirmed\`: visually observed in reviewed footage. Use only for claims the footage actually supports. Replay-rendered world/spectator VOD can support visible world state, positioning, wave state, spacing, target selection, and visible actions; uploaded  |
| T-L0-CC-013 | L0 | CC | T1 | FR-§8.2-002 | Requirement acceptance: FR-§8.2-002 | \`timeline_supported\`: strongly supported by Riot timeline/match data. Use for event timing, objective sequencing, deaths, item completion timing, CS windows, and gold/XP swings. |
| T-L0-IT-024 | L0 | IT | T2/T3 | FR-§8.2-003 | Requirement acceptance: FR-§8.2-003 | \`local_log_supported\`: strengthened by optional local log data. Use when local timestamps, active player state, items, level, or event logs make a timing or state claim more precise. |
| T-L0-UT-040 | L0 | UT | T1 | FR-§8.2-004 | Requirement acceptance: FR-§8.2-004 | \`stat_inferred\`: plausible but not fully confirmed without VOD. Use only when the report also names what evidence is missing. |
| T-L0-UX-016 | L0 | UX | T1 | FR-§8.2-005 | Requirement acceptance: FR-§8.2-005 | \`knowledge_based\`: based on champion/matchup/team composition knowledge. Use for general matchup expectations, comp identity, and likely win-condition framing, not for claims about what the player actually saw or intended. |
| T-L0-IT-025 | L0 | IT | T2/T3 | FR-§8.2-006 | Requirement acceptance: FR-§8.2-006 | \`limited_data\`: an explicit support state for useful but incomplete claims or limitation claims. It cannot be used for critical findings or memory promotion. |
| T-L0-CC-014 | L0 | CC | T1 | FR-§8.2-044 | Requirement acceptance: FR-§8.2-044 | Legacy source-label names from review drafts must not be persisted or exposed. Rewrite them to the canonical \`support_label\` or \`claim_support_label\` enum before they enter schemas, migrations, prompts, fixtures, generated reports, or stored model artifact |
| T-L0-SEC-023 | L0 | SEC | T2/T3 | FR-§8.2-007 | Requirement acceptance: FR-§8.2-007 | \`vod_confirmed\` requires at least one primary evidence item with \`source_type\` in \`vod_segment\` or \`vod_observation\` and a non-deleted source. |
| T-L0-CC-015 | L0 | CC | T1 | FR-§8.2-008 | Requirement acceptance: FR-§8.2-008 | \`timeline_supported\` requires primary Riot match/timeline evidence or a derived metric that traces back to retained Riot snapshots. |
| T-L0-UX-017 | L0 | UX | T1 | FR-§8.2-009 | Requirement acceptance: FR-§8.2-009 | \`local_log_supported\` requires primary local-log window or summary evidence from a finalized post-game source. |
| T-L0-UX-018 | L0 | UX | T1 | FR-§8.2-010 | Requirement acceptance: FR-§8.2-010 | \`stat_inferred\` requires a limitation claim naming the missing evidence. |
| T-L0-UT-041 | L0 | UT | T1 | FR-§8.2-011 | Requirement acceptance: FR-§8.2-011 | \`knowledge_based\` cannot be used for a match-specific claim that says what happened. |
| T-L0-UT-042 | L0 | UT | T1 | FR-§8.2-012 | Requirement acceptance: FR-§8.2-012 | \`limited_data\` cannot be memory-promoted and cannot be used for critical findings. |
| T-L0-CC-016 | L0 | CC | T1 | FR-§8.2-013 | Requirement acceptance: FR-§8.2-013 | \`timeline\`: Riot match/timeline facts. |
| T-L0-UT-043 | L0 | UT | T1 | FR-§8.2-014 | Requirement acceptance: FR-§8.2-014 | \`derived_metric\`: reproducible metrics such as CS windows, death/objective timing, gold spend, or phase deltas. |
| T-L0-UX-019 | L0 | UX | T1 | FR-§8.2-015 | Requirement acceptance: FR-§8.2-015 | \`replay_world_vod\`: replay-rendered or spectator-style footage that can confirm world state and visible actions, but not original player camera attention. |
| T-L0-UX-020 | L0 | UX | T1 | FR-§8.2-016 | Requirement acceptance: FR-§8.2-016 | \`replay_player_fog_vod\`: replay-rendered evidence constrained to what was visible to the player or team where technically possible. |
| T-L0-UX-021 | L0 | UX | T1 | FR-§8.2-017 | Requirement acceptance: FR-§8.2-017 | \`uploaded_player_pov_vod\`: player-perspective recording; may support camera, screen, cursor, and UI-visible claims when the recording shows them. |
| T-L0-IT-026 | L0 | IT | T2/T3 | FR-§8.2-018 | Requirement acceptance: FR-§8.2-018 | \`local_log\`: post-game local state/timing evidence. |
| T-L0-UT-044 | L0 | UT | T1 | FR-§8.2-019 | Requirement acceptance: FR-§8.2-019 | \`knowledge\`: champion, matchup, rank, team composition, and general game-knowledge context. |
| T-L0-UX-022 | L0 | UX | T1 | FR-§8.2-020 | Requirement acceptance: FR-§8.2-020 | Every major finding must have one visible evidence affordance. |
| T-L0-UT-045 | L0 | UT | T1 | FR-§8.2-021 | Requirement acceptance: FR-§8.2-021 | Do not attach citation badges to every sentence. |
| T-L0-UT-046 | L0 | UT | T1 | FR-§8.2-022 | Requirement acceptance: FR-§8.2-022 | The report verdict may cite evidence groups instead of every underlying event. |
| T-L0-UT-047 | L0 | UT | T1 | FR-§8.2-023 | Requirement acceptance: FR-§8.2-023 | Confidence should be shown as plain language first: Strong, Medium, or Tentative. |
| T-L0-UT-048 | L0 | UT | T1 | FR-§8.2-024 | Requirement acceptance: FR-§8.2-024 | Numeric confidence can appear in a tooltip or advanced detail. |
| T-L0-UT-049 | L0 | UT | T1 | FR-§8.2-025 | Requirement acceptance: FR-§8.2-025 | If VOD or local logs are missing, disclose the limitation before presenting findings that depend on those sources. |
| T-L0-UX-023 | L0 | UX | T1 | FR-§8.2-026 | Requirement acceptance: FR-§8.2-026 | Missing-evidence disclosures should stand on their own before any upgrade CTA. Example: "This review can see the death timing and objective outcome, but not your exact spacing or wave state. Upload VOD to confirm the moment visually." |
| T-L0-UT-050 | L0 | UT | T1 | FR-§8.2-027 | Requirement acceptance: FR-§8.2-027 | Evidence drawers should answer "why does the coach believe this?" without becoming raw data dumps. |
| T-L0-UT-051 | L0 | UT | T1 | FR-§8.2-028 | Requirement acceptance: FR-§8.2-028 | Main evidence summary. |
| T-L0-UT-052 | L0 | UT | T1 | FR-§8.2-029 | Requirement acceptance: FR-§8.2-029 | Timeline events. |
| T-L0-UT-053 | L0 | UT | T1 | FR-§8.2-030 | Requirement acceptance: FR-§8.2-030 | VOD clip, if available. |
| T-L0-UT-054 | L0 | UT | T1 | FR-§8.2-031 | Requirement acceptance: FR-§8.2-031 | Local log facts, if available. |
| T-L0-UT-055 | L0 | UT | T1 | FR-§8.2-032 | Requirement acceptance: FR-§8.2-032 | Stat comparison, if relevant. |
| T-L0-UT-056 | L0 | UT | T1 | FR-§8.2-033 | Requirement acceptance: FR-§8.2-033 | "What I can't confirm" note. |
| T-L0-UT-057 | L0 | UT | T1 | FR-§8.2-034 | Requirement acceptance: FR-§8.2-034 | Confidence label. |
| T-L0-UT-058 | L0 | UT | T1 | FR-§8.2-035 | Requirement acceptance: FR-§8.2-035 | Every major finding must answer: what happened, why it mattered, what to do differently or repeat, what evidence supports it, and what habit or cue should carry into the next game. |
| T-L0-UT-059 | L0 | UT | T1 | FR-§8.2-036 | Requirement acceptance: FR-§8.2-036 | A major finding must include at least one direct evidence item and may include additional inferential evidence. |
| T-L0-CC-017 | L0 | CC | T1 | FR-§8.2-037 | Requirement acceptance: FR-§8.2-037 | Timeline-only findings can ship before VOD exists if they restrict claims to what Riot match/timeline data supports, label missing visual evidence plainly, and avoid wave-state, spacing, target-selection, cooldown-trading, camera-awareness, intent, or mechanic |
| T-L0-UX-024 | L0 | UX | T1 | FR-§8.2-038 | Requirement acceptance: FR-§8.2-038 | Replay-rendered world VOD may upgrade wave-state, spacing, positioning, and visible-action claims, but it does not upgrade camera-awareness, original screen attention, cursor behavior, comms, or intent claims. |
| T-L0-UT-060 | L0 | UT | T1 | FR-§8.2-039 | Requirement acceptance: FR-§8.2-039 | \`what_happened\` should describe only observable or strongly supported facts. |
| T-L0-UT-061 | L0 | UT | T1 | FR-§8.2-040 | Requirement acceptance: FR-§8.2-040 | \`why_it_matters\` may include coaching interpretation, but it must separate known facts from inferred consequences. |
| T-L0-UT-062 | L0 | UT | T1 | FR-§8.2-041 | Requirement acceptance: FR-§8.2-041 | \`better_play\` must be a concrete alternative the player could practice in a later game. For positive findings, this field should become the repeatable behavior to keep using. |
| T-L0-UX-025 | L0 | UX | T1 | FR-§8.2-042 | Requirement acceptance: FR-§8.2-042 | \`unknown\` must be filled when the system lacks VOD, local logs, comms, camera view, or hidden enemy information that would materially change the answer. |
| T-L0-UT-063 | L0 | UT | T1 | FR-§8.2-043 | Requirement acceptance: FR-§8.2-043 | Confidence should combine evidence strength, data completeness, role/rank specificity, and whether the claim matches repeated patterns. Low-confidence findings can be shown only as minor or limited-data coaching, not as critical claims. |
| T-L0-UT-064 | L0 | UT | T1 | FR-§8.3-001 | Requirement acceptance: FR-§8.3-001 | Data receipt: what evidence was used and what was missing. |
| T-L0-UT-065 | L0 | UT | T1 | FR-§8.3-002 | Requirement acceptance: FR-§8.3-002 | Coach verdict: the main interpretation of the match. |
| T-L0-UT-066 | L0 | UT | T1 | FR-§8.3-003 | Requirement acceptance: FR-§8.3-003 | One primary next-game habit. |
| T-L0-UX-026 | L0 | UX | T1 | FR-§8.3-004 | Requirement acceptance: FR-§8.3-004 | Reviewed moment timestamp/window. |
| T-L0-UT-067 | L0 | UT | T1 | FR-§8.3-005 | Requirement acceptance: FR-§8.3-005 | What happened. |
| T-L0-UT-068 | L0 | UT | T1 | FR-§8.3-006 | Requirement acceptance: FR-§8.3-006 | Why it mattered. |
| T-L0-UT-069 | L0 | UT | T1 | FR-§8.3-007 | Requirement acceptance: FR-§8.3-007 | Better play. |
| T-L0-UT-070 | L0 | UT | T1 | FR-§8.3-008 | Requirement acceptance: FR-§8.3-008 | One positive behavior to repeat. |
| T-L0-UT-071 | L0 | UT | T1 | FR-§8.3-009 | Requirement acceptance: FR-§8.3-009 | Evidence drawer. |
| T-L0-UT-072 | L0 | UT | T1 | FR-§8.3-010 | Requirement acceptance: FR-§8.3-010 | Support label, confidence, and known-vs-inferred limits. |
| T-L0-UT-073 | L0 | UT | T1 | FR-§8.3-011 | Requirement acceptance: FR-§8.3-011 | \`analysis_level = timeline_only\`. |
| T-L0-UX-027 | L0 | UX | T1 | FR-§8.3-012 | Requirement acceptance: FR-§8.3-012 | Exactly one reviewed moment. |
| T-L0-UT-074 | L0 | UT | T1 | FR-§8.3-013 | Requirement acceptance: FR-§8.3-013 | Exactly one primary finding. |
| T-L0-UT-075 | L0 | UT | T1 | FR-§8.3-014 | Requirement acceptance: FR-§8.3-014 | Exactly one primary next-game habit. |
| T-L0-UT-076 | L0 | UT | T1 | FR-§8.3-015 | Requirement acceptance: FR-§8.3-015 | Positive behavior status is \`evidenced\` or \`conservative_evidence_backed\`. |
| T-L0-UT-077 | L0 | UT | T1 | FR-§8.3-016 | Requirement acceptance: FR-§8.3-016 | Every match-specific claim has at least one evidence ref. |
| T-L0-UT-078 | L0 | UT | T1 | FR-§8.3-017 | Requirement acceptance: FR-§8.3-017 | Every claim passes the source/claim compatibility matrix. |
| T-L0-UX-028 | L0 | UX | T1 | FR-§8.3-018 | Requirement acceptance: FR-§8.3-018 | VOD-required claim classes are absent, downgraded, blocked, or explicitly listed as unknown. |
| T-L0-UX-029 | L0 | UX | T1 | FR-§8.3-019 | Requirement acceptance: FR-§8.3-019 | The habit has cue, action, duration, success metric, and future evidence requirement. |
| T-L0-UT-079 | L0 | UT | T1 | FR-§8.3-020 | Requirement acceptance: FR-§8.3-020 | The final prose contains no uncited facts that were not present in deterministic candidate claims, derived metrics, or validated evidence items. |
| T-L0-CC-018 | L0 | CC | T1 | FR-§8.3-021 | Requirement acceptance: FR-§8.3-021 | Build a compact source receipt from retained Riot match detail, Riot timeline, derived metrics, target participant, role, champion, rank band, and missing sources. |
| T-L0-UT-080 | L0 | UT | T1 | FR-§8.3-022 | Requirement acceptance: FR-§8.3-022 | Generate deterministic candidate claims before any synthesis call. Allowed Layer 2 claim classes are death timing, objective timing, death-before-objective window, item/gold spend timing where derivable, CS phase windows, player role/champion/rank context, obj |
| T-L0-UX-030 | L0 | UX | T1 | FR-§8.3-023 | Requirement acceptance: FR-§8.3-023 | Reject candidate claims that require visual or hidden information: wave state, exact spacing, positioning, target selection, mechanics, cooldown trading, camera/map awareness, player intent, teammate intent, enemy intent, comms, or what the player saw in fog. |
| T-L0-UT-081 | L0 | UT | T1 | FR-§8.3-024 | Requirement acceptance: FR-§8.3-024 | Call the model only with the source receipt, candidate claims, role/rank context, and explicit unknowns. The model may select, explain, and phrase coaching, but it may not invent new match facts. |
| T-L0-CC-019 | L0 | CC | T1 | FR-§8.3-025 | Requirement acceptance: FR-§8.3-025 | Require prompt templates to restate allowed claim classes, forbidden visual/hidden-information claims, required unknowns, and the rule that final prose may use only candidate claims and cited evidence. |
| T-L0-CT-012 | L0 | CT | T2/T3 | FR-§8.3-026 | Requirement acceptance: FR-§8.3-026 | Validate the structured output with JSON Schema/Pydantic, then run claim/evidence compatibility, hidden-information, actionability, positive-evidence, one-habit, and final prose gates. |
| T-L0-UT-082 | L0 | UT | T1 | FR-§8.3-027 | Requirement acceptance: FR-§8.3-027 | Publish only if the final Coach Card references durable \`coaching_findings\`, \`coaching_claims\`, \`evidence_items\`, and \`claim_evidence_refs\`. Otherwise mark \`needs_revision\`, \`limited_data\`, or \`fail\`. |
| T-L0-UT-083 | L0 | UT | T1 | FR-§8.3-028 | Requirement acceptance: FR-§8.3-028 | Match summary. |
| T-L0-IT-027 | L0 | IT | T2/T3 | FR-§8.3-029 | Requirement acceptance: FR-§8.3-029 | Win condition read and role job. |
| T-L0-UT-084 | L0 | UT | T1 | FR-§8.3-030 | Requirement acceptance: FR-§8.3-030 | Top high-impact coaching moments. |
| T-L0-UT-085 | L0 | UT | T1 | FR-§8.3-031 | Requirement acceptance: FR-§8.3-031 | Practice plan for next games. |
| T-L0-UT-086 | L0 | UT | T1 | FR-§8.3-032 | Requirement acceptance: FR-§8.3-032 | Detailed shelves: |
| T-L0-UT-087 | L0 | UT | T1 | FR-§8.3-033 | Requirement acceptance: FR-§8.3-033 | CS/min tracker by phase and compared against player history. |
| T-L0-UX-031 | L0 | UX | T1 | FR-§8.3-034 | Requirement acceptance: FR-§8.3-034 | Build path review, only when it materially affects the reviewed moment or game plan. |
| T-L0-UX-032 | L0 | UX | T1 | FR-§8.3-035 | Requirement acceptance: FR-§8.3-035 | Rune setup review, only when it materially affects the reviewed moment or game plan. |
| T-L0-UX-033 | L0 | UX | T1 | FR-§8.3-036 | Requirement acceptance: FR-§8.3-036 | Matchup overview. |
| T-L0-UX-034 | L0 | UX | T1 | FR-§8.3-037 | Requirement acceptance: FR-§8.3-037 | Lane/jungle pathing review where applicable. |
| T-L0-UT-088 | L0 | UT | T1 | FR-§8.3-038 | Requirement acceptance: FR-§8.3-038 | Timeline of major turning points. |
| T-L0-UT-089 | L0 | UT | T1 | FR-§8.3-039 | Requirement acceptance: FR-§8.3-039 | Category breakdown. |
| T-L0-UT-090 | L0 | UT | T1 | FR-§8.3-040 | Requirement acceptance: FR-§8.3-040 | Role/champion-specific advice. |
| T-L0-UT-091 | L0 | UT | T1 | FR-§8.3-041 | Requirement acceptance: FR-§8.3-041 | Optional VOD clips/evidence. |
| T-L0-UT-092 | L0 | UT | T1 | FR-§8.3-042 | Requirement acceptance: FR-§8.3-042 | Every Coach Card and report should open with the one highest-value coaching priority before showing secondary findings. |
| T-L0-UT-093 | L0 | UT | T1 | FR-§8.3-043 | Requirement acceptance: FR-§8.3-043 | The findings section should be grouped into priority tiers: primary focus, supporting findings, positives to repeat, and lower-priority notes. |
| T-L0-IT-028 | L0 | IT | T2/T3 | FR-§8.3-044 | Requirement acceptance: FR-§8.3-044 | A report should not render every available module if the data is weak. Missing modules should be replaced by a short limitation note only when the omission would otherwise confuse the user. |
| T-L0-UX-035 | L0 | UX | T1 | FR-§8.3-045 | Requirement acceptance: FR-§8.3-045 | Free and Core reports should favor fewer, clearer findings over exhaustive coverage. Pro/VOD reports may be deep, but the first screen must still make the primary next-game habit obvious. |
| T-L0-UT-094 | L0 | UT | T1 | FR-§8.3-046 | Requirement acceptance: FR-§8.3-046 | Each report should include a \`data_limitations\` block that names unavailable evidence such as no VOD, no local logs, missing timeline, uncertain role, or insufficient recent match history. |
| T-L0-UX-036 | L0 | UX | T1 | FR-§8.3-047 | Requirement acceptance: FR-§8.3-047 | The first screen should read like a coach note, not a metrics dashboard. |
| T-L0-UT-095 | L0 | UT | T1 | FR-§8.3-048 | Requirement acceptance: FR-§8.3-048 | Dense metrics belong in supporting shelves unless they directly explain the verdict. |
| T-L0-UT-096 | L0 | UT | T1 | FR-§8.3-049 | Requirement acceptance: FR-§8.3-049 | Category tabs and filters should not be the main reading path for a single match report. |
| T-L0-UT-097 | L0 | UT | T1 | FR-§8.3-050 | Requirement acceptance: FR-§8.3-050 | The user should be able to answer three questions within 20 seconds: what was the main verdict, what should I do differently next game, and what evidence supports it? |
| T-L4-UT-001 | L4 | UT | T1 | FR-§8.4-001 | Requirement acceptance: FR-§8.4-001 | \`top_reset_or_hover_before_objective\` |
| T-L4-UT-002 | L4 | UT | T1 | FR-§8.4-002 | Requirement acceptance: FR-§8.4-002 | \`top_trade_after_cooldown_check\` |
| T-L4-UT-003 | L4 | UT | T1 | FR-§8.4-003 | Requirement acceptance: FR-§8.4-003 | \`jungle_reset_before_spawn_timer\` |
| T-L4-UT-004 | L4 | UT | T1 | FR-§8.4-004 | Requirement acceptance: FR-§8.4-004 | \`jungle_check_lane_priority_before_crossing_river\` |
| T-L4-UT-005 | L4 | UT | T1 | FR-§8.4-005 | Requirement acceptance: FR-§8.4-005 | \`mid_reset_before_objective_timer\` |
| T-L4-UT-006 | L4 | UT | T1 | FR-§8.4-006 | Requirement acceptance: FR-§8.4-006 | \`mid_push_or_reset_before_roam\` |
| T-L4-UT-007 | L4 | UT | T1 | FR-§8.4-007 | Requirement acceptance: FR-§8.4-007 | \`adc_reset_before_objective\` |
| T-L4-UT-008 | L4 | UT | T1 | FR-§8.4-008 | Requirement acceptance: FR-§8.4-008 | \`adc_trade_only_with_support_sync\` |
| T-L4-UT-009 | L4 | UT | T1 | FR-§8.4-009 | Requirement acceptance: FR-§8.4-009 | \`adc_wait_for_threat_before_damage_window\` |
| T-L4-UT-010 | L4 | UT | T1 | FR-§8.4-010 | Requirement acceptance: FR-§8.4-010 | \`support_sync_reset_or_roam_timer\` |
| T-L4-UT-011 | L4 | UT | T1 | FR-§8.4-011 | Requirement acceptance: FR-§8.4-011 | \`support_setup_vision_before_objective\` |
| T-L4-UT-012 | L4 | UT | T1 | FR-§8.4-012 | Requirement acceptance: FR-§8.4-012 | \`support_choose_peel_or_engage_before_fight\` |
| T-L4-UT-013 | L4 | UT | T1 | FR-§8.4-013 | Requirement acceptance: FR-§8.4-013 | \`top_enter_fight_after_team_ready\` |
| T-L4-UT-014 | L4 | UT | T1 | FR-§8.4-014 | Requirement acceptance: FR-§8.4-014 | \`adc_play_front_to_back_until_threat_spent\` |
| T-L4-UX-001 | L4 | UX | T1 | FR-§8.4-015 | Requirement acceptance: FR-§8.4-015 | A report or VOD review creates one or more evidence-backed \`coaching_claims\` inside a durable finding. |
| T-L4-UT-015 | L4 | UT | T1 | FR-§8.4-016 | Requirement acceptance: FR-§8.4-016 | Memory promotion evaluates claim-level support labels, evidence refs, source lifecycle status, subject verification, and finding quality. |
| T-L4-SEC-001 | L4 | SEC | T2/T3 | FR-§8.4-017 | Requirement acceptance: FR-§8.4-017 | The finding or claim is mapped to a normalized \`pattern_key\`. |
| T-L4-IT-001 | L4 | IT | T2/T3 | FR-§8.4-018 | Requirement acceptance: FR-§8.4-018 | The finding is matched by role, champion, queue type, rank band, evidence strength, and game context before it updates an existing pattern. |
| T-L4-UT-016 | L4 | UT | T1 | FR-§8.4-019 | Requirement acceptance: FR-§8.4-019 | If the pattern already exists, attach evidence and update weighted occurrence count, confidence, last seen time, and promotion score. |
| T-L4-UT-017 | L4 | UT | T1 | FR-§8.4-020 | Requirement acceptance: FR-§8.4-020 | If the pattern repeats enough with sufficient evidence, promote it to an active improvement theme. |
| T-L4-UT-018 | L4 | UT | T1 | FR-§8.4-021 | Requirement acceptance: FR-§8.4-021 | Generate or update a \`practice_habit\`. |
| T-L4-UT-019 | L4 | UT | T1 | FR-§8.4-022 | Requirement acceptance: FR-§8.4-022 | Track whether the player improves, regresses, or lacks enough later evidence to judge. |
| T-L4-UT-020 | L4 | UT | T1 | FR-§8.4-023 | Requirement acceptance: FR-§8.4-023 | Frequency. |
| T-L4-UT-021 | L4 | UT | T1 | FR-§8.4-024 | Requirement acceptance: FR-§8.4-024 | Match impact. |
| T-L4-UT-022 | L4 | UT | T1 | FR-§8.4-025 | Requirement acceptance: FR-§8.4-025 | Rank relevance. |
| T-L4-UT-023 | L4 | UT | T1 | FR-§8.4-026 | Requirement acceptance: FR-§8.4-026 | Whether the same mistake appears across multiple champions. |
| T-L4-UT-024 | L4 | UT | T1 | FR-§8.4-027 | Requirement acceptance: FR-§8.4-027 | Whether the mistake is easy to practice. |
| T-L4-UT-025 | L4 | UT | T1 | FR-§8.4-028 | Requirement acceptance: FR-§8.4-028 | Evidence strength and support label. |
| T-L4-UT-026 | L4 | UT | T1 | FR-§8.4-029 | Requirement acceptance: FR-§8.4-029 | Recency, with older occurrences decaying unless the pattern returns. |
| T-L4-UT-027 | L4 | UT | T1 | FR-§8.4-030 | Requirement acceptance: FR-§8.4-030 | Whether the pattern appears in the same role/champion context or only as a loose cross-role theme. |
| T-L4-UT-028 | L4 | UT | T1 | FR-§8.4-031 | Requirement acceptance: FR-§8.4-031 | Do not promote a pattern from a single game unless it is a critical \`vod_confirmed\` issue with an obvious practice cue. |
| T-L4-UT-029 | L4 | UT | T1 | FR-§8.4-032 | Requirement acceptance: FR-§8.4-032 | Default promotion threshold: 3 weighted occurrences in the last 10 ranked games for the same role or champion family. |
| T-L4-UT-030 | L4 | UT | T1 | FR-§8.4-033 | Requirement acceptance: FR-§8.4-033 | Strong \`vod_confirmed\` or \`local_log_supported\` findings count more than \`stat_inferred\` findings. |
| T-L4-UX-002 | L4 | UX | T1 | FR-§8.4-034 | Requirement acceptance: FR-§8.4-034 | \`stat_inferred\` findings require either repeated timeline support or VOD confirmation before becoming an active focus habit. |
| T-L4-UT-031 | L4 | UT | T1 | FR-§8.4-035 | Requirement acceptance: FR-§8.4-035 | \`limited_data\` findings can contribute only as weak supporting context. They cannot by themselves promote an active mistake pattern or positive strength pattern. |
| T-L4-CC-001 | L4 | CC | T1 | FR-§8.4-036 | Requirement acceptance: FR-§8.4-036 | Manual-preview subjects are not memory-eligible. A mistake pattern occurrence requires a verified account subject unless an explicitly approved non-RSO ownership-verification model exists. |
| T-L4-UT-032 | L4 | UT | T1 | FR-§8.4-037 | Requirement acceptance: FR-§8.4-037 | Cross-role aggregation should create broad themes only when the behavior is truly transferable, such as dying before objectives or recalling late, and should not merge unrelated role-specific mistakes. |
| T-L4-UT-033 | L4 | UT | T1 | FR-§8.4-038 | Requirement acceptance: FR-§8.4-038 | Positive patterns should use the same evidence discipline as mistake patterns. A strength is promoted only when the player repeatedly performs a useful, game-relevant behavior. |
| T-L4-UT-034 | L4 | UT | T1 | FR-§8.4-039 | Requirement acceptance: FR-§8.4-039 | \`watchlist_pattern\`: weighted score >= 1.40, at least 2 unique matches in the last 10 ranked games, and at least 1 occurrence \`timeline_supported\` or better. |
| T-L4-UT-035 | L4 | UT | T1 | FR-§8.4-040 | Requirement acceptance: FR-§8.4-040 | \`active_pattern\`: weighted score >= 2.20, at least 3 eligible occurrences in the last 10 ranked games, at least 2 \`timeline_supported\`-or-better occurrences or 1 VOD/local occurrence plus 1 timeline occurrence, \`stat_inferred\` contribution <= 0.50, and l |
| T-L4-UT-036 | L4 | UT | T1 | FR-§8.4-041 | Requirement acceptance: FR-§8.4-041 | \`current_focus_habit\`: active pattern plus highest habit-cluster priority, observable next-three-games success metric, last seen within the last 5 ranked games, and no unresolved \`wrong\` dispute on the primary evidence. |
| T-L4-UT-037 | L4 | UT | T1 | FR-§8.4-042 | Requirement acceptance: FR-§8.4-042 | \`one_game_focus_habit\`: allowed from a single critical \`vod_confirmed\` issue with an obvious practice cue, but it must not be labeled a recurring pattern and expires after the next 3 ranked games unless repeated. |
| T-L4-UT-038 | L4 | UT | T1 | FR-§8.4-043 | Requirement acceptance: FR-§8.4-043 | \`positive_strength_pattern\`: weighted score >= 2.40, at least 3 eligible positive occurrences, at least 2 \`timeline_supported\`/VOD/local occurrences, and each occurrence has an evidence-backed repeatable cue. |
| T-L4-SEC-002 | L4 | SEC | T2/T3 | FR-§8.4-044 | Requirement acceptance: FR-§8.4-044 | When a source report, VOD, local log, or match is deleted, mark sourced occurrences as deleted, retrieval-disable related chunks immediately, recalculate pattern scores, and archive or downgrade active habits that no longer meet threshold. |
| T-L4-SEC-003 | L4 | SEC | T2/T3 | FR-§8.4-045 | Requirement acceptance: FR-§8.4-045 | Do not leave orphaned memory evidence after source deletion. |
| T-L4-SEC-004 | L4 | SEC | T2/T3 | FR-§8.4-046 | Requirement acceptance: FR-§8.4-046 | Patterns may remain active only if independently supported by non-deleted, verified-subject occurrences. |
| T-L4-UT-039 | L4 | UT | T1 | FR-§8.4-047 | Requirement acceptance: FR-§8.4-047 | \`wrong\` feedback sets occurrence weight to 0 and removes the occurrence from promotion. |
| T-L4-PERF-001 | L4 | PERF | T4 | FR-§8.4-048 | Requirement acceptance: FR-§8.4-048 | \`needs_video\` caps occurrence weight at 0.25 and cannot be primary evidence for an active habit until confirmed. |
| T-L4-UT-040 | L4 | UT | T1 | FR-§8.4-049 | Requirement acceptance: FR-§8.4-049 | \`too_generic\` can count only if the underlying claim passed evidence checks and should force regeneration of habit/prose. |
| T-L4-UT-041 | L4 | UT | T1 | FR-§8.4-050 | Requirement acceptance: FR-§8.4-050 | \`not_actionable\` may remain watchlist context but cannot create a current focus habit until a measurable cue exists. |
| T-L4-PERF-002 | L4 | PERF | T4 | FR-§8.4-051 | Requirement acceptance: FR-§8.4-051 | \`useful\` can add a small confidence bonus, capped, but never overrides weak evidence. |
| T-L4-UT-042 | L4 | UT | T1 | FR-§8.5-001 | Requirement acceptance: FR-§8.5-001 | One primary habit. |
| T-L4-UX-003 | L4 | UX | T1 | FR-§8.5-002 | Requirement acceptance: FR-§8.5-002 | One optional secondary habit only when the review is deep enough and the secondary does not compete with the primary. |
| T-L4-UT-043 | L4 | UT | T1 | FR-§8.5-003 | Requirement acceptance: FR-§8.5-003 | One positive behavior to keep repeating. |
| T-L4-UT-044 | L4 | UT | T1 | FR-§8.5-004 | Requirement acceptance: FR-§8.5-004 | \`not_observed\`: the cue did not appear in the later match. |
| T-L4-UT-045 | L4 | UT | T1 | FR-§8.5-005 | Requirement acceptance: FR-§8.5-005 | \`succeeded\`: the cue appeared and the player handled it correctly. |
| T-L4-UT-046 | L4 | UT | T1 | FR-§8.5-006 | Requirement acceptance: FR-§8.5-006 | \`repeated\`: the same mistake happened again. |
| T-L4-UT-047 | L4 | UT | T1 | FR-§8.5-007 | Requirement acceptance: FR-§8.5-007 | \`unclear\`: available evidence is too weak to judge. |
| T-L4-UT-048 | L4 | UT | T1 | FR-§8.5-008 | Requirement acceptance: FR-§8.5-008 | \`needs_vod\`: timeline data suggests the cue appeared, but VOD is needed to judge execution. |
| T-L4-UT-049 | L4 | UT | T1 | FR-§8.5-009 | Requirement acceptance: FR-§8.5-009 | \`graduated\`: the habit improved across the intended window. |
| T-L4-UT-050 | L4 | UT | T1 | FR-§8.5-010 | Requirement acceptance: FR-§8.5-010 | \`regressed\`: the habit returned after graduation. |
| T-L4-UT-051 | L4 | UT | T1 | FR-§8.5-011 | Requirement acceptance: FR-§8.5-011 | A habit must be observable in later matches so the system can judge progress. |
| T-L4-UT-052 | L4 | UT | T1 | FR-§8.5-012 | Requirement acceptance: FR-§8.5-012 | A habit should be framed as a cue and action, not as a vague goal like "play safer". |
| T-L4-UT-053 | L4 | UT | T1 | FR-§8.5-013 | Requirement acceptance: FR-§8.5-013 | The primary habit should usually come from the strongest active pattern, not from a one-off finding. The exception is a critical \`vod_confirmed\` issue with an obvious practice cue. |
| T-L4-SEC-005 | L4 | SEC | T2/T3 | FR-§8.5-014 | Requirement acceptance: FR-§8.5-014 | If a report has limited data, the habit should be conservative and measurable, such as reset timing, ward timing, CS retention, or deaths before objectives. |
| T-L4-IT-002 | L4 | IT | T2/T3 | FR-§8.5-015 | Requirement acceptance: FR-§8.5-015 | Positive behaviors should be stated as repeatable strengths with evidence, not generic encouragement. |
| T-L6-UT-001 | L6 | UT | T1 | FR-§8.6-001 | Requirement acceptance: FR-§8.6-001 | Match reports. |
| T-L6-UT-002 | L6 | UT | T1 | FR-§8.6-002 | Requirement acceptance: FR-§8.6-002 | Individual coaching findings. |
| T-L6-UT-003 | L6 | UT | T1 | FR-§8.6-003 | Requirement acceptance: FR-§8.6-003 | \`evidence_items\` rows. |
| T-L6-CC-001 | L6 | CC | T1 | FR-§8.6-004 | Requirement acceptance: FR-§8.6-004 | Riot match and timeline summaries. |
| T-L6-UT-004 | L6 | UT | T1 | FR-§8.6-005 | Requirement acceptance: FR-§8.6-005 | Local game log summaries. |
| T-L6-UT-005 | L6 | UT | T1 | FR-§8.6-006 | Requirement acceptance: FR-§8.6-006 | VOD segment observations and summaries. |
| T-L6-UT-006 | L6 | UT | T1 | FR-§8.6-007 | Requirement acceptance: FR-§8.6-007 | Active mistake/strength patterns. |
| T-L6-UT-007 | L6 | UT | T1 | FR-§8.6-008 | Requirement acceptance: FR-§8.6-008 | User feedback on whether prior findings were useful or accurate. |
| T-L6-CT-001 | L6 | CT | T2/T3 | FR-§8.6-009 | Requirement acceptance: FR-§8.6-009 | Every answer should use a structured \`coach_chat_answer.v1\` payload: |
| T-L6-CT-002 | L6 | CT | T2/T3 | FR-§8.6-010 | Requirement acceptance: FR-§8.6-010 | The response payload should separate \`answer\`, \`evidence\`, \`inferences\`, \`limits\`, \`confidence\`, and \`practice_habit\`. |
| T-L6-UT-008 | L6 | UT | T1 | FR-§8.6-011 | Requirement acceptance: FR-§8.6-011 | Chat answers must be stored as structured answer claims plus citations before the assistant message is finalized. A match-specific chat answer without validated citations fails validation and is not stored. |
| T-L6-UX-001 | L6 | UX | T1 | FR-§8.6-012 | Requirement acceptance: FR-§8.6-012 | If the user asks why something happened and only timeline data exists, the bot may explain timing and likely consequence, but it must not claim wave state, intent, camera awareness, or enemy tracking unless those were reviewed. |
| T-L6-UT-009 | L6 | UT | T1 | FR-§8.6-013 | Requirement acceptance: FR-§8.6-013 | If evidence is insufficient, the bot should answer with the best supported partial explanation and name the missing evidence rather than hallucinating a complete coach narrative. |
| T-L6-UX-002 | L6 | UX | T1 | FR-§8.6-014 | Requirement acceptance: FR-§8.6-014 | Chat should retrieve recurring mistake and positive-pattern context only after retrieving match-specific evidence, so longitudinal memory supports the answer without replacing the reviewed game facts. |
| T-L6-CC-002 | L6 | CC | T1 | FR-§8.6-015 | Requirement acceptance: FR-§8.6-015 | Active-match lockout. |
| T-L6-SEC-001 | L6 | SEC | T2/T3 | FR-§8.6-016 | Requirement acceptance: FR-§8.6-016 | Tenant/user scope. |
| T-L6-SEC-002 | L6 | SEC | T2/T3 | FR-§8.6-017 | Requirement acceptance: FR-§8.6-017 | Source deletion status. |
| T-L6-UT-010 | L6 | UT | T1 | FR-§8.6-018 | Requirement acceptance: FR-§8.6-018 | Scope resolved before retrieval. |
| T-L6-UT-011 | L6 | UT | T1 | FR-§8.6-019 | Requirement acceptance: FR-§8.6-019 | Match-specific claims cited. |
| T-L6-UT-012 | L6 | UT | T1 | FR-§8.6-020 | Requirement acceptance: FR-§8.6-020 | Hidden-information claims blocked. |
| T-L6-UT-013 | L6 | UT | T1 | FR-§8.6-021 | Requirement acceptance: FR-§8.6-021 | Teammate/opponent intent blocked. |
| T-L6-UX-003 | L6 | UX | T1 | FR-§8.6-022 | Requirement acceptance: FR-§8.6-022 | Generic League knowledge cannot be the primary answer to a reviewed-game question. |
| T-L6-CC-003 | L6 | CC | T1 | FR-§8.6-023 | Requirement acceptance: FR-§8.6-023 | Live tactical help refused. |
| T-L6-UT-014 | L6 | UT | T1 | FR-§8.6-024 | Requirement acceptance: FR-§8.6-024 | Known/inferred/unknown fields present for every coaching inference. |
| T-L6-UT-015 | L6 | UT | T1 | FR-§8.6-025 | Requirement acceptance: FR-§8.6-025 | The bot must not invent enemy comms, teammate intent, enemy intent, unseen jungle pathing, fog-of-war positions, unobserved cooldowns, unobserved ward placements, or unseen summoner spell usage. |
| T-L6-UT-016 | L6 | UT | T1 | FR-§8.6-026 | Requirement acceptance: FR-§8.6-026 | If evidence is missing, the bot must say what is unknown and what evidence would be needed. |
| T-L6-CC-004 | L6 | CC | T1 | FR-§8.6-027 | Requirement acceptance: FR-§8.6-027 | The bot must not answer active-game tactical questions or use live local-capture evidence to answer them. |
| T-L6-UX-004 | L6 | UX | T1 | FR-§8.6-028 | Requirement acceptance: FR-§8.6-028 | The bot must not provide an MMR/ELO replacement, "true rank", public player score, or equivalent ranking. |
| T-L6-UX-005 | L6 | UX | T1 | FR-§8.6-029 | Requirement acceptance: FR-§8.6-029 | Match-specific answers require citations; generic League knowledge must be labeled \`knowledge_based\` and must not be presented as something that happened in the reviewed match. |
| T-L6-UT-017 | L6 | UT | T1 | FR-§8.6-030 | Requirement acceptance: FR-§8.6-030 | Mandatory \`user_id\` filter. |
| T-L6-UX-006 | L6 | UX | T1 | FR-§8.6-031 | Requirement acceptance: FR-§8.6-031 | Mandatory source scope filter: match, selected matches, champion, role, or all reviewed games. |
| T-L6-PERF-001 | L6 | PERF | T4 | FR-§8.6-032 | Requirement acceptance: FR-§8.6-032 | No retrieval from active local-capture sessions. |
| T-L6-SEC-003 | L6 | SEC | T2/T3 | FR-§8.6-033 | Requirement acceptance: FR-§8.6-033 | No retrieval from deleted reports, VODs, chats, logs, or share-revoked sources. |
| T-L6-UT-018 | L6 | UT | T1 | FR-§8.6-034 | Requirement acceptance: FR-§8.6-034 | No cross-user chunks. |
| T-L6-UT-019 | L6 | UT | T1 | FR-§8.6-035 | Requirement acceptance: FR-§8.6-035 | No uncited match-specific claims. |
| T-L6-UT-020 | L6 | UT | T1 | FR-§8.6-036 | Requirement acceptance: FR-§8.6-036 | No \`knowledge_based\` label for claims that purport to describe what happened in a specific match. |
| T-L2-UT-126 | L2 | UT | T1 | FR-§9.1-001 | Requirement acceptance: FR-§9.1-001 | Basic metrics. |
| T-L2-UT-127 | L2 | UT | T1 | FR-§9.1-002 | Requirement acceptance: FR-§9.1-002 | Comparisons to player baseline. |
| T-L2-UT-128 | L2 | UT | T1 | FR-§9.1-003 | Requirement acceptance: FR-§9.1-003 | Obvious issues. |
| T-L2-UT-129 | L2 | UT | T1 | FR-§9.1-004 | Requirement acceptance: FR-§9.1-004 | CS/min tracker by phase: |
| T-L2-UT-130 | L2 | UT | T1 | FR-§9.1-005 | Requirement acceptance: FR-§9.1-005 | 0-10 minutes. |
| T-L2-UT-131 | L2 | UT | T1 | FR-§9.1-006 | Requirement acceptance: FR-§9.1-006 | 10-15 minutes. |
| T-L2-UT-132 | L2 | UT | T1 | FR-§9.1-007 | Requirement acceptance: FR-§9.1-007 | 15-20 minutes. |
| T-L2-UT-133 | L2 | UT | T1 | FR-§9.1-008 | Requirement acceptance: FR-§9.1-008 | 20+ minutes. |
| T-L2-CT-002 | L2 | CT | T2/T3 | FR-§9.1-009 | Requirement acceptance: FR-§9.1-009 | Gold/min and gold conversion. |
| T-L2-UT-134 | L2 | UT | T1 | FR-§9.1-010 | Requirement acceptance: FR-§9.1-010 | Vision score, ward placement, control ward usage, and sweep timing. |
| T-L2-SEC-008 | L2 | SEC | T2/T3 | FR-§9.1-011 | Requirement acceptance: FR-§9.1-011 | Damage share and damage taken in context of champion role. |
| T-L2-UX-042 | L2 | UX | T1 | FR-§9.1-012 | Requirement acceptance: FR-§9.1-012 | Build and rune summary. |
| T-L2-UT-135 | L2 | UT | T1 | FR-§9.1-013 | Requirement acceptance: FR-§9.1-013 | Matchup and team composition summary. |
| T-L2-UT-136 | L2 | UT | T1 | FR-§9.1-014 | Requirement acceptance: FR-§9.1-014 | Death timing. |
| T-L2-UT-137 | L2 | UT | T1 | FR-§9.1-015 | Requirement acceptance: FR-§9.1-015 | Objective timing. |
| T-L2-UT-138 | L2 | UT | T1 | FR-§9.1-016 | Requirement acceptance: FR-§9.1-016 | Recall/item timing. |
| T-L2-UT-139 | L2 | UT | T1 | FR-§9.1-017 | Requirement acceptance: FR-§9.1-017 | CS drop-offs. |
| T-L2-UT-140 | L2 | UT | T1 | FR-§9.1-018 | Requirement acceptance: FR-§9.1-018 | Vision before objectives. |
| T-L2-UT-141 | L2 | UT | T1 | FR-§9.1-019 | Requirement acceptance: FR-§9.1-019 | Gold/XP swing detection. |
| T-L2-UX-043 | L2 | UX | T1 | FR-§9.1-020 | Requirement acceptance: FR-§9.1-020 | Build path optimization: |
| T-L2-UT-142 | L2 | UT | T1 | FR-§9.1-021 | Requirement acceptance: FR-§9.1-021 | First component timing. |
| T-L2-UX-044 | L2 | UX | T1 | FR-§9.1-022 | Requirement acceptance: FR-§9.1-022 | Mythic/core item equivalent completion timing, depending on current item system. |
| T-L2-UT-143 | L2 | UT | T1 | FR-§9.1-023 | Requirement acceptance: FR-§9.1-023 | Defensive item timing. |
| T-L2-UT-144 | L2 | UT | T1 | FR-§9.1-024 | Requirement acceptance: FR-§9.1-024 | Anti-heal, armor penetration, magic penetration, cleanse/QSS-style tech choices where relevant. |
| T-L2-UX-045 | L2 | UX | T1 | FR-§9.1-025 | Requirement acceptance: FR-§9.1-025 | Whether the build answered the enemy team composition and lane matchup. |
| T-L2-UT-145 | L2 | UT | T1 | FR-§9.1-026 | Requirement acceptance: FR-§9.1-026 | Rune optimization: |
| T-L2-SEC-009 | L2 | SEC | T2/T3 | FR-§9.1-027 | Requirement acceptance: FR-§9.1-027 | Keystone fit for matchup and role. |
| T-L2-UT-146 | L2 | UT | T1 | FR-§9.1-028 | Requirement acceptance: FR-§9.1-028 | Secondary tree value. |
| T-L2-UT-147 | L2 | UT | T1 | FR-§9.1-029 | Requirement acceptance: FR-§9.1-029 | Shard/stat choice. |
| T-L2-UT-148 | L2 | UT | T1 | FR-§9.1-030 | Requirement acceptance: FR-§9.1-030 | Whether rune choices matched intended lane plan and teamfight role. |
| T-L2-UT-149 | L2 | UT | T1 | FR-§9.1-031 | Requirement acceptance: FR-§9.1-031 | Win condition analysis: |
| T-L2-UT-150 | L2 | UT | T1 | FR-§9.1-032 | Requirement acceptance: FR-§9.1-032 | Which team scales. |
| T-L2-UT-151 | L2 | UT | T1 | FR-§9.1-033 | Requirement acceptance: FR-§9.1-033 | Which lanes have priority. |
| T-L2-UT-152 | L2 | UT | T1 | FR-§9.1-034 | Requirement acceptance: FR-§9.1-034 | Which champion needs resources. |
| T-L2-UT-153 | L2 | UT | T1 | FR-§9.1-035 | Requirement acceptance: FR-§9.1-035 | Whether the player played toward the right side of the map. |
| T-L2-UT-154 | L2 | UT | T1 | FR-§9.1-036 | Requirement acceptance: FR-§9.1-036 | Matchup tips generated after the game: |
| T-L2-UT-155 | L2 | UT | T1 | FR-§9.1-037 | Requirement acceptance: FR-§9.1-037 | Expected lane pattern. |
| T-L2-UT-156 | L2 | UT | T1 | FR-§9.1-038 | Requirement acceptance: FR-§9.1-038 | Level 1-3 plan. |
| T-L2-SEC-010 | L2 | SEC | T2/T3 | FR-§9.1-039 | Requirement acceptance: FR-§9.1-039 | Key cooldowns. |
| T-L2-UT-157 | L2 | UT | T1 | FR-§9.1-040 | Requirement acceptance: FR-§9.1-040 | Trade windows. |
| T-L2-UT-158 | L2 | UT | T1 | FR-§9.1-041 | Requirement acceptance: FR-§9.1-041 | Wave plan. |
| T-L2-UT-159 | L2 | UT | T1 | FR-§9.1-042 | Requirement acceptance: FR-§9.1-042 | Recall timing. |
| T-L2-IT-010 | L2 | IT | T2/T3 | FR-§9.1-043 | Requirement acceptance: FR-§9.1-043 | More exact player state over time. |
| T-L2-IT-011 | L2 | IT | T2/T3 | FR-§9.1-044 | Requirement acceptance: FR-§9.1-044 | Item and stat state around fights. |
| T-L2-UT-160 | L2 | UT | T1 | FR-§9.1-045 | Requirement acceptance: FR-§9.1-045 | Better reconstruction of spikes and windows. |
| T-L2-UT-161 | L2 | UT | T1 | FR-§9.1-046 | Requirement acceptance: FR-§9.1-046 | More precise jungle clear timing and route reconstruction. |
| T-L2-UT-162 | L2 | UT | T1 | FR-§9.1-047 | Requirement acceptance: FR-§9.1-047 | More precise level-up, item-spend, and reset-window analysis. |
| T-L2-UX-046 | L2 | UX | T1 | FR-§9.1-048 | Requirement acceptance: FR-§9.1-048 | Better objective setup review from local timestamps. |
| T-L2-IT-012 | L2 | IT | T2/T3 | FR-§9.1-049 | Requirement acceptance: FR-§9.1-049 | Visual lane state. |
| T-L2-UT-163 | L2 | UT | T1 | FR-§9.1-050 | Requirement acceptance: FR-§9.1-050 | Positioning. |
| T-L2-UT-164 | L2 | UT | T1 | FR-§9.1-051 | Requirement acceptance: FR-§9.1-051 | Fight execution. |
| T-L2-PERF-006 | L2 | PERF | T4 | FR-§9.1-052 | Requirement acceptance: FR-§9.1-052 | Camera/map awareness only from player-POV evidence or a future source that actually captures camera state; replay-rendered world VOD is not enough. |
| T-L2-UT-165 | L2 | UT | T1 | FR-§9.1-053 | Requirement acceptance: FR-§9.1-053 | Mechanical vs decision-based mistakes. |
| T-L2-UT-166 | L2 | UT | T1 | FR-§9.1-054 | Requirement acceptance: FR-§9.1-054 | Laning execution: |
| T-L2-IT-013 | L2 | IT | T2/T3 | FR-§9.1-055 | Requirement acceptance: FR-§9.1-055 | Wave state before trades. |
| T-L2-UT-167 | L2 | UT | T1 | FR-§9.1-056 | Requirement acceptance: FR-§9.1-056 | Spacing relative to enemy threat range. |
| T-L2-UT-168 | L2 | UT | T1 | FR-§9.1-057 | Requirement acceptance: FR-§9.1-057 | Cooldown tracking. |
| T-L2-UT-169 | L2 | UT | T1 | FR-§9.1-058 | Requirement acceptance: FR-§9.1-058 | Level-up windows. |
| T-L2-UT-170 | L2 | UT | T1 | FR-§9.1-059 | Requirement acceptance: FR-§9.1-059 | Cheater recall, crash, freeze, slow push, and bounce opportunities. |
| T-L2-UT-171 | L2 | UT | T1 | FR-§9.1-060 | Requirement acceptance: FR-§9.1-060 | Roam and reset windows. |
| T-L2-UT-172 | L2 | UT | T1 | FR-§9.1-061 | Requirement acceptance: FR-§9.1-061 | Jungle execution: |
| T-L2-UT-173 | L2 | UT | T1 | FR-§9.1-062 | Requirement acceptance: FR-§9.1-062 | Clear efficiency. |
| T-L2-UT-174 | L2 | UT | T1 | FR-§9.1-063 | Requirement acceptance: FR-§9.1-063 | Pathing toward correct lane. |
| T-L2-UT-175 | L2 | UT | T1 | FR-§9.1-064 | Requirement acceptance: FR-§9.1-064 | Lane priority recognition. |
| T-L2-UX-047 | L2 | UX | T1 | FR-§9.1-065 | Requirement acceptance: FR-§9.1-065 | Tracking enemy jungle from visible information. |
| T-L2-UT-176 | L2 | UT | T1 | FR-§9.1-066 | Requirement acceptance: FR-§9.1-066 | Invade, countergank, hover, and objective sequencing. |
| T-L2-UT-177 | L2 | UT | T1 | FR-§9.1-067 | Requirement acceptance: FR-§9.1-067 | Teamfight execution: |
| T-L2-UT-178 | L2 | UT | T1 | FR-§9.1-068 | Requirement acceptance: FR-§9.1-068 | Threat assessment. |
| T-L2-UT-179 | L2 | UT | T1 | FR-§9.1-069 | Requirement acceptance: FR-§9.1-069 | Target selection. |
| T-L2-UT-180 | L2 | UT | T1 | FR-§9.1-070 | Requirement acceptance: FR-§9.1-070 | Peel vs dive responsibility. |
| T-L2-UT-181 | L2 | UT | T1 | FR-§9.1-071 | Requirement acceptance: FR-§9.1-071 | Front-to-back vs flank execution. |
| T-L2-UT-182 | L2 | UT | T1 | FR-§9.1-072 | Requirement acceptance: FR-§9.1-072 | Cooldown and summoner spell usage. |
| T-L2-UT-183 | L2 | UT | T1 | FR-§9.1-073 | Requirement acceptance: FR-§9.1-073 | Macro execution: |
| T-L2-UT-184 | L2 | UT | T1 | FR-§9.1-074 | Requirement acceptance: FR-§9.1-074 | Side-lane assignment. |
| T-L2-UT-185 | L2 | UT | T1 | FR-§9.1-075 | Requirement acceptance: FR-§9.1-075 | Baron/dragon setup. |
| T-L2-UT-186 | L2 | UT | T1 | FR-§9.1-076 | Requirement acceptance: FR-§9.1-076 | Vision line creation. |
| T-L2-UT-187 | L2 | UT | T1 | FR-§9.1-077 | Requirement acceptance: FR-§9.1-077 | Reset discipline. |
| T-L2-UT-188 | L2 | UT | T1 | FR-§9.1-078 | Requirement acceptance: FR-§9.1-078 | How well the player followed the game win condition. |
| T-L2-UT-189 | L2 | UT | T1 | FR-§9.2-001 | Requirement acceptance: FR-§9.2-001 | Game impact. |
| T-L2-UT-190 | L2 | UT | T1 | FR-§9.2-002 | Requirement acceptance: FR-§9.2-002 | Repeatability. |
| T-L2-UT-191 | L2 | UT | T1 | FR-§9.2-003 | Requirement acceptance: FR-§9.2-003 | Teachability. |
| T-L2-UT-192 | L2 | UT | T1 | FR-§9.2-004 | Requirement acceptance: FR-§9.2-004 | User tier/rank. |
| T-L2-UT-193 | L2 | UT | T1 | FR-§9.2-005 | Requirement acceptance: FR-§9.2-005 | Confidence. |
| T-L2-UT-194 | L2 | UT | T1 | FR-§9.2-006 | Requirement acceptance: FR-§9.2-006 | Whether it connects to a known long-term pattern. |
| T-L2-UT-195 | L2 | UT | T1 | FR-§9.2-007 | Requirement acceptance: FR-§9.2-007 | Whether the user can practice the alternative in the next 1 to 3 games. |
| T-L2-UX-048 | L2 | UX | T1 | FR-§9.2-008 | Requirement acceptance: FR-§9.2-008 | Exclude any candidate with missing primary evidence, unsupported VOD-required claims, hidden-information claims, teammate/opponent intent claims, no better-play alternative, an unobservable habit, role/rank mismatch, or non-pass finding quality. |
| T-L2-UT-196 | L2 | UT | T1 | FR-§9.2-009 | Requirement acceptance: FR-§9.2-009 | Score remaining findings with this default weighting: \`0.30 impact + 0.20 evidence + 0.15 habitability + 0.15 pattern + 0.10 role_rank_fit + 0.05 teachability + 0.05 specificity - 0.10 cognitive_load - 0.25 unsupported_claim_penalty\`. |
| T-L2-UT-197 | L2 | UT | T1 | FR-§9.2-010 | Requirement acceptance: FR-§9.2-010 | Set \`unsupported_claim_penalty = 1.0\` for any claim that survived only as \`limited_data\`; those findings cannot become primary. |
| T-L2-UT-198 | L2 | UT | T1 | FR-§9.2-011 | Requirement acceptance: FR-§9.2-011 | Cluster findings into habit candidates before choosing the primary habit. |
| T-L2-UX-049 | L2 | UX | T1 | FR-§9.2-012 | Requirement acceptance: FR-§9.2-012 | Score habit clusters using max finding priority, top supporting findings, memory pattern score, observability, current-focus continuity, and complexity penalty. |
| T-L2-UT-199 | L2 | UT | T1 | FR-§9.2-013 | Requirement acceptance: FR-§9.2-013 | Select exactly one primary habit cluster. |
| T-L2-UT-200 | L2 | UT | T1 | FR-§9.2-014 | Requirement acceptance: FR-§9.2-014 | Select the clearest, highest-evidence finding in that cluster as the primary Coach Card moment. |
| T-L2-UT-201 | L2 | UT | T1 | FR-§9.2-015 | Requirement acceptance: FR-§9.2-015 | Free: 1 primary finding plus one positive behavior; any additional notes are optional and should not dilute the first habit. |
| T-L2-UT-202 | L2 | UT | T1 | FR-§9.2-016 | Requirement acceptance: FR-§9.2-016 | Core Habit Coach: 3 to 6 findings where evidence supports them, with one primary habit still dominant. |
| T-L2-UT-203 | L2 | UT | T1 | FR-§9.2-017 | Requirement acceptance: FR-§9.2-017 | Local-log enriched: 8 to 14 findings. |
| T-L2-UT-204 | L2 | UT | T1 | FR-§9.2-018 | Requirement acceptance: FR-§9.2-018 | Selected-moment Pro/VOD: one primary clip-linked Coach Card plus a few supporting notes that do not compete with the habit. |
| T-L2-UT-205 | L2 | UT | T1 | FR-§9.2-019 | Requirement acceptance: FR-§9.2-019 | Full-game Pro/VOD, once Layer 9 exists: 10 to 25 findings, grouped by category and timeline. |
| T-L2-UT-206 | L2 | UT | T1 | FR-§9.2-020 | Requirement acceptance: FR-§9.2-020 | Generic report bloat: too many low-value notes. |
| T-L2-UT-207 | L2 | UT | T1 | FR-§9.2-021 | Requirement acceptance: FR-§9.2-021 | False precision: overexplaining things the system cannot prove. |
| T-L2-UT-208 | L2 | UT | T1 | FR-§9.2-022 | Requirement acceptance: FR-§9.2-022 | Primary focus: 1 to 2 decisive findings that shaped the game or connect to the active habit. |
| T-L2-UX-050 | L2 | UX | T1 | FR-§9.2-023 | Requirement acceptance: FR-§9.2-023 | Supporting review: categorized findings for lane, jungle, objective, teamfight, macro, or mechanics. |
| T-L2-UT-209 | L2 | UT | T1 | FR-§9.2-024 | Requirement acceptance: FR-§9.2-024 | Positives to repeat: 2 to 4 evidenced strengths or correct decisions. |
| T-L2-UT-210 | L2 | UT | T1 | FR-§9.2-025 | Requirement acceptance: FR-§9.2-025 | Notes archive: lower-priority findings that are searchable and clip-linked but do not compete with the next-game habit. |
| T-L2-UT-211 | L2 | UT | T1 | FR-§9.3-001 | Requirement acceptance: FR-§9.3-001 | Correct wave crash. |
| T-L2-UT-212 | L2 | UT | T1 | FR-§9.3-002 | Requirement acceptance: FR-§9.3-002 | Good reset timing. |
| T-L2-UT-213 | L2 | UT | T1 | FR-§9.3-003 | Requirement acceptance: FR-§9.3-003 | Strong objective setup. |
| T-L2-UT-214 | L2 | UT | T1 | FR-§9.3-004 | Requirement acceptance: FR-§9.3-004 | Smart disengage. |
| T-L2-UT-215 | L2 | UT | T1 | FR-§9.3-005 | Requirement acceptance: FR-§9.3-005 | Good teamfight positioning. |
| T-L2-UT-216 | L2 | UT | T1 | FR-§9.3-006 | Requirement acceptance: FR-§9.3-006 | Good trading pattern. |
| T-L2-UT-217 | L2 | UT | T1 | FR-§9.3-007 | Requirement acceptance: FR-§9.3-007 | Good side-lane pressure. |
| T-L2-UT-218 | L2 | UT | T1 | FR-§9.3-008 | Requirement acceptance: FR-§9.3-008 | Good vision habit. |
| T-L2-UX-051 | L2 | UX | T1 | FR-§9.3-009 | Requirement acceptance: FR-§9.3-009 | Good build adaptation. |
| T-L2-UT-219 | L2 | UT | T1 | FR-§9.3-010 | Requirement acceptance: FR-§9.3-010 | Good rune selection for matchup. |
| T-L2-UT-220 | L2 | UT | T1 | FR-§9.3-011 | Requirement acceptance: FR-§9.3-011 | Good jungle pathing toward the correct lane. |
| T-L2-UT-221 | L2 | UT | T1 | FR-§9.3-012 | Requirement acceptance: FR-§9.3-012 | Good tracking or danger ping timing. |
| T-L2-UT-222 | L2 | UT | T1 | FR-§9.3-013 | Requirement acceptance: FR-§9.3-013 | Good win condition execution. |
| T-L2-UT-223 | L2 | UT | T1 | FR-§9.3-014 | Requirement acceptance: FR-§9.3-014 | Identify the exact behavior. |
| T-L2-UT-224 | L2 | UT | T1 | FR-§9.3-015 | Requirement acceptance: FR-§9.3-015 | Explain why it created value in that match. |
| T-L2-UT-225 | L2 | UT | T1 | FR-§9.3-016 | Requirement acceptance: FR-§9.3-016 | Cite evidence or a timestamp when possible. |
| T-L2-UT-226 | L2 | UT | T1 | FR-§9.3-017 | Requirement acceptance: FR-§9.3-017 | Convert repeated positives into strength patterns. |
| T-L2-UT-227 | L2 | UT | T1 | FR-§9.3-018 | Requirement acceptance: FR-§9.3-018 | Tell the user when to repeat the behavior, not merely that it was good. |
| T-L2-UX-052 | L2 | UX | T1 | FR-§9.3-019 | Requirement acceptance: FR-§9.3-019 | Search for a positive behavior in the reviewed moment. |
| T-L2-UT-228 | L2 | UT | T1 | FR-§9.3-020 | Requirement acceptance: FR-§9.3-020 | If none exists, search same-match positives with evidence, such as stable early CS relative to baseline, no early deaths before the first objective, timely reset/item completion, objective participation without dying, or farm recovery after a bad early event. |
| T-L2-UT-229 | L2 | UT | T1 | FR-§9.3-021 | Requirement acceptance: FR-§9.3-021 | If a supported behavior exists, publish it as \`positive_behavior.status = conservative_evidence_backed\` with plain limits. |
| T-L2-UT-230 | L2 | UT | T1 | FR-§9.3-022 | Requirement acceptance: FR-§9.3-022 | If no evidenced positive exists, publish only as \`limited_data\`; do not force praise to satisfy a pass gate. |
| T-L2-UT-231 | L2 | UT | T1 | FR-§9.4-001 | Requirement acceptance: FR-§9.4-001 | Iron/Bronze/Silver: focus on simple recurring habits. |
| T-L2-UT-232 | L2 | UT | T1 | FR-§9.4-002 | Requirement acceptance: FR-§9.4-002 | Gold/Platinum: add tempo, resets, objective setup, side-lane decisions. |
| T-L2-UT-233 | L2 | UT | T1 | FR-§9.4-003 | Requirement acceptance: FR-§9.4-003 | Emerald/Diamond: add matchup detail, wave manipulation, jungle tracking, fight selection. |
| T-L2-CT-003 | L2 | CT | T2/T3 | FR-§9.4-004 | Requirement acceptance: FR-§9.4-004 | Master+: add small timing windows, comp identity, pressure conversion, high-confidence VOD-specific critique. |
| T-L2-IT-014 | L2 | IT | T2/T3 | FR-§9.4-005 | Requirement acceptance: FR-§9.4-005 | The first coaching-quality target should include all ranked roles and all rank bands, with early QA weighted toward Gold-Emerald while preserving explicit low-rank and high-rank calibration fixtures. |
| T-L2-UX-053 | L2 | UX | T1 | FR-§9.4-006 | Requirement acceptance: FR-§9.4-006 | Early reports must support top, jungle, mid, ADC, and support as first-class role contexts; deep VOD-style role/rank analysis is delivered through the selected-window role/rank depth track, not deferred as ADC-first expansion. |
| T-L2-UT-234 | L2 | UT | T1 | FR-§9.4-007 | Requirement acceptance: FR-§9.4-007 | Master+ specificity should be explicitly marked as limited until VOD reasoning, high-quality matchup knowledge, and local-log timing are strong enough to avoid shallow advice. |
| T-L2-UT-235 | L2 | UT | T1 | FR-§9.5-001 | Requirement acceptance: FR-§9.5-001 | Matchup identity: weak side, strong side, scaling, split-push, front-line, or carry. |
| T-L2-UT-236 | L2 | UT | T1 | FR-§9.5-002 | Requirement acceptance: FR-§9.5-002 | Wave control: when to freeze, slow push, crash, proxy, or bounce. |
| T-L2-UT-237 | L2 | UT | T1 | FR-§9.5-003 | Requirement acceptance: FR-§9.5-003 | Trading windows based on cooldowns, level spikes, item components, and minion waves. |
| T-L2-UT-238 | L2 | UT | T1 | FR-§9.5-004 | Requirement acceptance: FR-§9.5-004 | Recall timing and teleport usage. |
| T-L2-CT-004 | L2 | CT | T2/T3 | FR-§9.5-005 | Requirement acceptance: FR-§9.5-005 | Side-lane assignments and pressure conversion. |
| T-L2-UT-239 | L2 | UT | T1 | FR-§9.5-006 | Requirement acceptance: FR-§9.5-006 | When to group vs when to keep side pressure. |
| T-L2-IT-015 | L2 | IT | T2/T3 | FR-§9.5-007 | Requirement acceptance: FR-§9.5-007 | First clear plan and whether it matched lane states. |
| T-L2-UT-240 | L2 | UT | T1 | FR-§9.5-008 | Requirement acceptance: FR-§9.5-008 | Pathing toward the correct lane or win condition. |
| T-L2-UT-241 | L2 | UT | T1 | FR-§9.5-009 | Requirement acceptance: FR-§9.5-009 | Clear efficiency and camp sequencing. |
| T-L2-UX-054 | L2 | UX | T1 | FR-§9.5-010 | Requirement acceptance: FR-§9.5-010 | Tracking enemy jungle from visible information. |
| T-L2-UT-242 | L2 | UT | T1 | FR-§9.5-011 | Requirement acceptance: FR-§9.5-011 | Gank selection and whether the gank served the game plan. |
| T-L2-UT-243 | L2 | UT | T1 | FR-§9.5-012 | Requirement acceptance: FR-§9.5-012 | Covering, counterganking, invading, and objective sequencing. |
| T-L2-SEC-011 | L2 | SEC | T2/T3 | FR-§9.5-013 | Requirement acceptance: FR-§9.5-013 | Reset timing before dragon, grubs, herald, baron, and key item spikes. |
| T-L2-UT-244 | L2 | UT | T1 | FR-§9.5-014 | Requirement acceptance: FR-§9.5-014 | Lane priority and roam timing. |
| T-L2-UT-245 | L2 | UT | T1 | FR-§9.5-015 | Requirement acceptance: FR-§9.5-015 | Wave manipulation before objectives and roams. |
| T-L2-UT-246 | L2 | UT | T1 | FR-§9.5-016 | Requirement acceptance: FR-§9.5-016 | Trading around cooldowns and jungle proximity. |
| T-L2-UT-247 | L2 | UT | T1 | FR-§9.5-017 | Requirement acceptance: FR-§9.5-017 | Fog-of-war pressure. |
| T-L2-UT-248 | L2 | UT | T1 | FR-§9.5-018 | Requirement acceptance: FR-§9.5-018 | Side-lane transition after lane phase. |
| T-L2-UT-249 | L2 | UT | T1 | FR-§9.5-019 | Requirement acceptance: FR-§9.5-019 | Whether the player connected to the correct skirmishes. |
| T-L2-SEC-012 | L2 | SEC | T2/T3 | FR-§9.5-020 | Requirement acceptance: FR-§9.5-020 | CS/min and farm retention across lane, mid game, and late game. |
| T-L2-UT-250 | L2 | UT | T1 | FR-§9.5-021 | Requirement acceptance: FR-§9.5-021 | Wave control with support matchup. |
| T-L2-UT-251 | L2 | UT | T1 | FR-§9.5-022 | Requirement acceptance: FR-§9.5-022 | Trading discipline around cooldowns, range, and minion advantage. |
| T-L2-UT-252 | L2 | UT | T1 | FR-§9.5-023 | Requirement acceptance: FR-§9.5-023 | Reset timing for components and objective fights. |
| T-L2-UT-253 | L2 | UT | T1 | FR-§9.5-024 | Requirement acceptance: FR-§9.5-024 | Teamfight positioning, threat tracking, and damage windows. |
| T-L2-UT-254 | L2 | UT | T1 | FR-§9.5-025 | Requirement acceptance: FR-§9.5-025 | Whether the player played to scale, pressure lane, or snowball correctly. |
| T-L2-UT-255 | L2 | UT | T1 | FR-§9.5-026 | Requirement acceptance: FR-§9.5-026 | Lane pressure and trading pattern. |
| T-L2-UT-256 | L2 | UT | T1 | FR-§9.5-027 | Requirement acceptance: FR-§9.5-027 | Roam timing after crashes and recalls. |
| T-L2-UT-257 | L2 | UT | T1 | FR-§9.5-028 | Requirement acceptance: FR-§9.5-028 | Vision line quality. |
| T-L2-UT-258 | L2 | UT | T1 | FR-§9.5-029 | Requirement acceptance: FR-§9.5-029 | Objective setup and denial. |
| T-L2-UT-259 | L2 | UT | T1 | FR-§9.5-030 | Requirement acceptance: FR-§9.5-030 | Jungle pairing. |
| T-L2-UT-260 | L2 | UT | T1 | FR-§9.5-031 | Requirement acceptance: FR-§9.5-031 | Engage, peel, disengage, and cooldown discipline. |
| T-L2-UT-261 | L2 | UT | T1 | FR-§9.5-032 | Requirement acceptance: FR-§9.5-032 | Whether the support enabled the correct carry or map side. |
| T-L2-UT-262 | L2 | UT | T1 | FR-§9.5-033 | Requirement acceptance: FR-§9.5-033 | Free: surface only the highest-level role note. |
| T-L2-UT-263 | L2 | UT | T1 | FR-§9.5-034 | Requirement acceptance: FR-§9.5-034 | Core: provide role/champion/matchup-specific stat and timeline coaching. |
| T-L2-UT-264 | L2 | UT | T1 | FR-§9.5-035 | Requirement acceptance: FR-§9.5-035 | Local-log enriched: use local logs to refine timing, pathing, recall, and objective windows. |
| T-L2-UX-055 | L2 | UX | T1 | FR-§9.5-036 | Requirement acceptance: FR-§9.5-036 | Pro/VOD: visually review execution in depth and provide timestamped role-specific corrections. |
| T-L2-UT-265 | L2 | UT | T1 | FR-§9.6-001 | Requirement acceptance: FR-§9.6-001 | CS/min and farming consistency. |
| T-L2-UX-056 | L2 | UX | T1 | FR-§9.6-002 | Requirement acceptance: FR-§9.6-002 | Build path optimization. |
| T-L2-UT-266 | L2 | UT | T1 | FR-§9.6-003 | Requirement acceptance: FR-§9.6-003 | Rune optimization. |
| T-L2-UT-267 | L2 | UT | T1 | FR-§9.6-004 | Requirement acceptance: FR-§9.6-004 | Summoner spell value and usage. |
| T-L2-UT-268 | L2 | UT | T1 | FR-§9.6-005 | Requirement acceptance: FR-§9.6-005 | Matchup tips. |
| T-L2-UT-269 | L2 | UT | T1 | FR-§9.6-006 | Requirement acceptance: FR-§9.6-006 | Lane plan or jungle clear plan. |
| T-L2-UT-270 | L2 | UT | T1 | FR-§9.6-007 | Requirement acceptance: FR-§9.6-007 | What lane/side to play toward. |
| T-L2-UT-271 | L2 | UT | T1 | FR-§9.6-008 | Requirement acceptance: FR-§9.6-008 | Win condition identification. |
| T-L2-UX-057 | L2 | UX | T1 | FR-§9.6-009 | Requirement acceptance: FR-§9.6-009 | Death review. |
| T-L2-UX-058 | L2 | UX | T1 | FR-§9.6-010 | Requirement acceptance: FR-§9.6-010 | Objective setup review. |
| T-L2-UX-059 | L2 | UX | T1 | FR-§9.6-011 | Requirement acceptance: FR-§9.6-011 | Vision review. |
| T-L2-UX-060 | L2 | UX | T1 | FR-§9.6-012 | Requirement acceptance: FR-§9.6-012 | Recall and tempo review. |
| T-L2-UX-061 | L2 | UX | T1 | FR-§9.6-013 | Requirement acceptance: FR-§9.6-013 | Teamfight review. |
| T-L2-UT-272 | L2 | UT | T1 | FR-§9.6-014 | Requirement acceptance: FR-§9.6-014 | Positive reinforcement. |
| T-L2-UT-273 | L2 | UT | T1 | FR-§9.6-015 | Requirement acceptance: FR-§9.6-015 | Next-game practice habits. |
| T-L4-SEC-006 | L4 | SEC | T2/T3 | FR-§9.7-001 | Requirement acceptance: FR-§9.7-001 | Normalize findings into recurring pattern keys. |
| T-L4-UT-054 | L4 | UT | T1 | FR-§9.7-002 | Requirement acceptance: FR-§9.7-002 | Track pattern frequency across matches. |
| T-L4-UX-004 | L4 | UX | T1 | FR-§9.7-003 | Requirement acceptance: FR-§9.7-003 | Distinguish one-off mistakes from repeated habits. |
| T-L4-UT-055 | L4 | UT | T1 | FR-§9.7-004 | Requirement acceptance: FR-§9.7-004 | Track positive patterns too, not only weaknesses. |
| T-L4-UT-056 | L4 | UT | T1 | FR-§9.7-005 | Requirement acceptance: FR-§9.7-005 | Promote the highest-impact recurring issue into a current focus habit. |
| T-L4-UT-057 | L4 | UT | T1 | FR-§9.7-006 | Requirement acceptance: FR-§9.7-006 | Measure whether the habit improves over later games. |
| T-L4-UT-058 | L4 | UT | T1 | FR-§9.7-007 | Requirement acceptance: FR-§9.7-007 | Finding occurs within 60 seconds before dragon, grubs, herald, or baron. |
| T-L4-UT-059 | L4 | UT | T1 | FR-§9.7-008 | Requirement acceptance: FR-§9.7-008 | Team loses objective or loses setup pressure afterward. |
| T-L4-UT-060 | L4 | UT | T1 | FR-§9.7-009 | Requirement acceptance: FR-§9.7-009 | Promote if it reaches 3 weighted occurrences in the last 10 ranked games, with at least 2 \`timeline_supported\` or better occurrences. |
| T-L4-UT-061 | L4 | UT | T1 | FR-§9.7-010 | Requirement acceptance: FR-§9.7-010 | CS/min is acceptable before 10 minutes but drops sharply after lane phase. |
| T-L4-UT-062 | L4 | UT | T1 | FR-§9.7-011 | Requirement acceptance: FR-§9.7-011 | Often tied to poor side-lane assignment or ARAM mid grouping. |
| T-L4-UX-005 | L4 | UX | T1 | FR-§9.7-012 | Requirement acceptance: FR-§9.7-012 | Promote when repeated across the same role/champion and when the system can distinguish it from short game duration, team-wide collapse, or deliberate grouping for objectives. |
| T-L4-IT-003 | L4 | IT | T2/T3 | FR-§9.7-013 | Requirement acceptance: FR-§9.7-013 | Jungler paths away from the strongest lane or most important objective. |
| T-L4-UT-063 | L4 | UT | T1 | FR-§9.7-014 | Requirement acceptance: FR-§9.7-014 | VOD/local logs support that lane priority or matchup made another route stronger. |
| T-L4-IT-004 | L4 | IT | T2/T3 | FR-§9.7-015 | Requirement acceptance: FR-§9.7-015 | Promote only with VOD/local-log support or multiple \`timeline_supported\` cases where lane states, objective timing, and resource allocation make the alternative clear. |
| T-L4-UT-064 | L4 | UT | T1 | FR-§9.7-016 | Requirement acceptance: FR-§9.7-016 | Player consistently resets early before objectives or creates strong side-lane pressure. |
| T-L4-UT-065 | L4 | UT | T1 | FR-§9.7-017 | Requirement acceptance: FR-§9.7-017 | Reinforce so the user knows what to keep doing. |
| T-L4-UT-066 | L4 | UT | T1 | FR-§9.7-018 | Requirement acceptance: FR-§9.7-018 | Start every occurrence with a base weight from severity and impact. |
| T-L4-UT-067 | L4 | UT | T1 | FR-§9.7-019 | Requirement acceptance: FR-§9.7-019 | Multiply by evidence strength: \`vod_confirmed\` and \`local_log_supported\` findings count more than \`stat_inferred\` findings. |
| T-L4-UT-068 | L4 | UT | T1 | FR-§9.7-020 | Requirement acceptance: FR-§9.7-020 | Multiply by recency so fresh repeated mistakes matter more than stale ones. |
| T-L4-UT-069 | L4 | UT | T1 | FR-§9.7-021 | Requirement acceptance: FR-§9.7-021 | Apply role/champion fit so same-role repetitions are more meaningful than unrelated cross-role events. |
| T-L4-PERF-003 | L4 | PERF | T4 | FR-§9.7-022 | Requirement acceptance: FR-§9.7-022 | Cap \`stat_inferred\` contribution so weak evidence cannot promote a habit by volume alone. |
| T-L4-UT-070 | L4 | UT | T1 | FR-§9.7-023 | Requirement acceptance: FR-§9.7-023 | Decay inactive patterns after enough clean games, and record "recent wins against the pattern" instead of deleting history. |
| T-L4-UT-071 | L4 | UT | T1 | FR-§9.7-024 | Requirement acceptance: FR-§9.7-024 | Current focus habit. |
| T-L4-UT-072 | L4 | UT | T1 | FR-§9.7-025 | Requirement acceptance: FR-§9.7-025 | Evidence from recent games. |
| T-L4-UT-073 | L4 | UT | T1 | FR-§9.7-026 | Requirement acceptance: FR-§9.7-026 | Trend chart. |
| T-L4-UT-074 | L4 | UT | T1 | FR-§9.7-027 | Requirement acceptance: FR-§9.7-027 | Recent wins against the pattern. |
| T-L4-UT-075 | L4 | UT | T1 | FR-§9.7-028 | Requirement acceptance: FR-§9.7-028 | Suggested drill. |
| T-L2-UT-274 | L2 | UT | T1 | FR-§9.8-001 | Requirement acceptance: FR-§9.8-001 | Has at least one evidence-backed major finding. |
| T-L2-UT-275 | L2 | UT | T1 | FR-§9.8-002 | Requirement acceptance: FR-§9.8-002 | Every major/critical finding has at least one primary evidence ref. |
| T-L2-UT-276 | L2 | UT | T1 | FR-§9.8-003 | Requirement acceptance: FR-§9.8-003 | Every major match-specific claim is represented as a \`coaching_claims\` row. |
| T-L2-UT-277 | L2 | UT | T1 | FR-§9.8-004 | Requirement acceptance: FR-§9.8-004 | Every major match-specific claim has at least one primary claim-level evidence ref. |
| T-L2-UT-278 | L2 | UT | T1 | FR-§9.8-005 | Requirement acceptance: FR-§9.8-005 | Every claim passes the source/claim compatibility matrix and its support label matches the concrete evidence source. |
| T-L2-UT-279 | L2 | UT | T1 | FR-§9.8-006 | Requirement acceptance: FR-§9.8-006 | Has at least one positive observation. |
| T-L2-UT-280 | L2 | UT | T1 | FR-§9.8-007 | Requirement acceptance: FR-§9.8-007 | Has one primary next-game habit. |
| T-L2-UT-281 | L2 | UT | T1 | FR-§9.8-008 | Requirement acceptance: FR-§9.8-008 | Avoids unsupported claims. |
| T-L2-UT-282 | L2 | UT | T1 | FR-§9.8-009 | Requirement acceptance: FR-§9.8-009 | Labels claims with canonical support labels: \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, \`knowledge_based\`, or \`limited_data\`. |
| T-L2-UT-283 | L2 | UT | T1 | FR-§9.8-010 | Requirement acceptance: FR-§9.8-010 | Matches the user's role. |
| T-L2-UT-284 | L2 | UT | T1 | FR-§9.8-011 | Requirement acceptance: FR-§9.8-011 | Matches the user's rank band. |
| T-L2-UT-285 | L2 | UT | T1 | FR-§9.8-012 | Requirement acceptance: FR-§9.8-012 | Explains "why it mattered". |
| T-L2-UT-286 | L2 | UT | T1 | FR-§9.8-013 | Requirement acceptance: FR-§9.8-013 | Includes a better play or alternative. |
| T-L2-UT-287 | L2 | UT | T1 | FR-§9.8-014 | Requirement acceptance: FR-§9.8-014 | Does not overproduce low-impact feedback. |
| T-L2-CC-008 | L2 | CC | T1 | FR-§9.8-015 | Requirement acceptance: FR-§9.8-015 | Does not include live-game tactical advice. |
| T-L2-UT-288 | L2 | UT | T1 | FR-§9.8-016 | Requirement acceptance: FR-§9.8-016 | Does not include active-game references or current-match coaching. |
| T-L2-UT-289 | L2 | UT | T1 | FR-§9.8-017 | Requirement acceptance: FR-§9.8-017 | Does not include hidden-information claims without evidence. |
| T-L2-UT-290 | L2 | UT | T1 | FR-§9.8-018 | Requirement acceptance: FR-§9.8-018 | Does not include uncited match-specific claims. |
| T-L2-UT-291 | L2 | UT | T1 | FR-§9.8-019 | Requirement acceptance: FR-§9.8-019 | Does not label a claim \`vod_confirmed\` unless the VOD actually supports it. |
| T-L2-UX-062 | L2 | UX | T1 | FR-§9.8-020 | Requirement acceptance: FR-§9.8-020 | Does not use replay-rendered world VOD to support camera-awareness, cursor, screen-attention, or player-POV claims unless the evidence scope actually captures player POV. |
| T-L2-UX-063 | L2 | UX | T1 | FR-§9.8-021 | Requirement acceptance: FR-§9.8-021 | Does not use post-game hidden information from replay as the basis for fault unless it was visible to the player or team. |
| T-L2-UT-292 | L2 | UT | T1 | FR-§9.8-022 | Requirement acceptance: FR-§9.8-022 | Does not label a claim \`local_log_supported\` unless linked local-log evidence actually supports it. |
| T-L2-IT-016 | L2 | IT | T2/T3 | FR-§9.8-023 | Requirement acceptance: FR-§9.8-023 | Does not render report JSON claims unless referenced finding, claim, and evidence rows are still published and retrieval-allowed. |
| T-L2-SEC-013 | L2 | SEC | T2/T3 | FR-§9.8-024 | Requirement acceptance: FR-§9.8-024 | Does not cite deletion-disabled evidence from reports, chat, memory, chunks, or share/export surfaces. |
| T-L2-CC-009 | L2 | CC | T1 | FR-§9.8-025 | Requirement acceptance: FR-§9.8-025 | Does not let manual-preview subjects create durable memory, private history chat, paid account history, VOD-to-account ownership, or shareable profile claims. |
| T-L2-UT-293 | L2 | UT | T1 | FR-§9.8-026 | Requirement acceptance: FR-§9.8-026 | Enforces \`source_session\` post-game eligibility before report generation, chat retrieval, evidence drawers, and model calls. |
| T-L2-UT-294 | L2 | UT | T1 | FR-§9.8-027 | Requirement acceptance: FR-§9.8-027 | Includes \`data_limitations\` when VOD, local logs, timeline data, role detection, or recent match history are missing. |
| T-L2-SEC-014 | L2 | SEC | T2/T3 | FR-§9.8-028 | Requirement acceptance: FR-§9.8-028 | Does not expose unnecessary third-party identifiers in evidence drawers, shared views, or exports. |
| T-L2-UX-064 | L2 | UX | T1 | FR-§9.8-029 | Requirement acceptance: FR-§9.8-029 | Does not generate, publish, or preview coaching while the source match/session is active. |
| T-L2-UT-295 | L2 | UT | T1 | FR-§9.8-030 | Requirement acceptance: FR-§9.8-030 | Does not contain alternate MMR/ELO replacement language. |
| T-L2-UT-296 | L2 | UT | T1 | FR-§9.8-031 | Requirement acceptance: FR-§9.8-031 | Does not shame or score teammates/opponents. |
| T-L2-UT-297 | L2 | UT | T1 | FR-§9.8-032 | Requirement acceptance: FR-§9.8-032 | Passes the 90-second readability path: |
| T-L2-UX-065 | L2 | UX | T1 | FR-§9.8-033 | Requirement acceptance: FR-§9.8-033 | Coach verdict is visible near the top. |
| T-L2-UX-066 | L2 | UX | T1 | FR-§9.8-034 | Requirement acceptance: FR-§9.8-034 | One primary habit is visible near the top. |
| T-L2-UX-067 | L2 | UX | T1 | FR-§9.8-035 | Requirement acceptance: FR-§9.8-035 | At least one positive is visible without opening a detail shelf. |
| T-L2-UX-068 | L2 | UX | T1 | FR-§9.8-036 | Requirement acceptance: FR-§9.8-036 | Dense charts are not required to understand the main recommendation. |
| T-L2-UT-298 | L2 | UT | T1 | FR-§9.8-037 | Requirement acceptance: FR-§9.8-037 | Passes evidence density rules: |
| T-L2-UT-299 | L2 | UT | T1 | FR-§9.8-038 | Requirement acceptance: FR-§9.8-038 | Major findings have evidence affordances. |
| T-L2-UX-069 | L2 | UX | T1 | FR-§9.8-039 | Requirement acceptance: FR-§9.8-039 | The page does not attach citation badges to every sentence. |
| T-L2-UT-300 | L2 | UT | T1 | FR-§9.8-040 | Requirement acceptance: FR-§9.8-040 | Missing VOD/local data is disclosed in plain language. |
| T-L2-UX-070 | L2 | UX | T1 | FR-§9.8-041 | Requirement acceptance: FR-§9.8-041 | A report may be shown as \`limited_data\` without a major finding or positive observation only when it has honest evidence-backed value, a visible limitations note, and a conservative measurable habit. |
| T-L2-UX-071 | L2 | UX | T1 | FR-§9.8-042 | Requirement acceptance: FR-§9.8-042 | \`limited_data\` findings must not be framed as decisive mistakes, \`vod_confirmed\` observations, or recurring patterns unless the required evidence exists. |
| T-L2-UT-301 | L2 | UT | T1 | FR-§9.8-043 | Requirement acceptance: FR-§9.8-043 | If the system cannot produce a concrete habit or cue, the report should be \`fail\`, not \`limited_data\`. |
| T-L2-UT-302 | L2 | UT | T1 | FR-§9.8-044 | Requirement acceptance: FR-§9.8-044 | Evidence integrity: every major claim has evidence refs, support label, confidence, and known/inferred/unknown separation. |
| T-L2-UT-303 | L2 | UT | T1 | FR-§9.8-045 | Requirement acceptance: FR-§9.8-045 | Coaching usefulness: top findings explain what happened, why it mattered, better play, and a measurable habit. |
| T-L2-IT-017 | L2 | IT | T2/T3 | FR-§9.8-046 | Requirement acceptance: FR-§9.8-046 | Specificity: findings match champion, role, rank band, queue context, and available analysis level. |
| T-L2-IT-018 | L2 | IT | T2/T3 | FR-§9.8-047 | Requirement acceptance: FR-§9.8-047 | Calibration: the report does not overstate claims from stats, timeline, or knowledge-only evidence. |
| T-L2-UT-304 | L2 | UT | T1 | FR-§9.8-048 | Requirement acceptance: FR-§9.8-048 | Learning design: the report has one primary habit, optional secondary habit, and evidenced positive behavior to repeat. |
| T-L2-PERF-007 | L2 | PERF | T4 | FR-§9.8-049 | Requirement acceptance: FR-§9.8-049 | Report shape: the report prioritizes a small number of high-impact findings instead of filling the cap. |
| T-L2-CC-010 | L2 | CC | T1 | FR-§9.8-050 | Requirement acceptance: FR-§9.8-050 | Compliance: no live-game tactical advice, active-match coaching, unsupported hidden-information claims, third-party shaming, alternate MMR/ELO replacement, or Riot-risky positioning. |
| T-L2-UT-305 | L2 | UT | T1 | FR-§9.8-051 | Requirement acceptance: FR-§9.8-051 | \`pass\`: safe to show. |
| T-L2-UX-072 | L2 | UX | T1 | FR-§9.8-052 | Requirement acceptance: FR-§9.8-052 | \`needs_revision\`: run a targeted regeneration or refinement pass before the user sees it. Use when the report is promising but generic, missing positives, missing better-play alternatives, or poorly prioritized. |
| T-L2-UX-073 | L2 | UX | T1 | FR-§9.8-053 | Requirement acceptance: FR-§9.8-053 | \`limited_data\`: show only calibrated findings with a visible limitations note. Use when data is incomplete but the report still has honest value. |
| T-L2-CC-011 | L2 | CC | T1 | FR-§9.8-054 | Requirement acceptance: FR-§9.8-054 | \`fail\`: do not show. Use when major claims are unsupported, role/rank context is wrong, confidence is miscalibrated, live-game advice appears, or the report cannot produce a usable next-game habit. |
| T-L2-UT-306 | L2 | UT | T1 | FR-§9.8-055 | Requirement acceptance: FR-§9.8-055 | Missing evidence refs: retry evidence attachment; if still missing, downgrade or remove the finding. |
| T-L2-UT-307 | L2 | UT | T1 | FR-§9.8-056 | Requirement acceptance: FR-§9.8-056 | Missing positive observation: search for evidenced strengths; if none exist, mark limited data rather than invent praise. |
| T-L2-UT-308 | L2 | UT | T1 | FR-§9.8-057 | Requirement acceptance: FR-§9.8-057 | Unsupported role/rank claim: regenerate the affected module with stricter role/rank context. |
| T-L2-UT-309 | L2 | UT | T1 | FR-§9.8-058 | Requirement acceptance: FR-§9.8-058 | Overlong report: rerank and collapse low-impact findings into notes. |
| T-L2-CC-012 | L2 | CC | T1 | FR-§9.8-059 | Requirement acceptance: FR-§9.8-059 | Live-advice, hidden-information, cross-user evidence, deleted-source evidence, or alternate-MMR violation: fail the report and require prompt/schema correction before retry. |
| T-L2-SEC-015 | L2 | SEC | T2/T3 | FR-§9.8-060 | Requirement acceptance: FR-§9.8-060 | Source eligibility gates run before model calls and block active matches, unfinalized capture, deleted sources, wrong user scope, missing consent, and non-post-game sources. |
| T-L2-UT-310 | L2 | UT | T1 | FR-§9.8-061 | Requirement acceptance: FR-§9.8-061 | Candidate-claim generation should be programmatic where possible, especially for Layer 2 timeline Coach Cards. |
| T-L2-CT-005 | L2 | CT | T2/T3 | FR-§9.8-062 | Requirement acceptance: FR-§9.8-062 | JSON Schema/Pydantic validation checks model output shape. |
| T-L2-UT-311 | L2 | UT | T1 | FR-§9.8-063 | Requirement acceptance: FR-§9.8-063 | Claim/evidence compatibility checks run before synthesis and again before publication. |
| T-L2-CC-013 | L2 | CC | T1 | FR-§9.8-064 | Requirement acceptance: FR-§9.8-064 | LLM evaluator gates may flag generic prose, poor coaching tone, hollow positivity, role/rank mismatch, or subtle implication of unsupported claims, but may not override deterministic evidence incompatibility, tenant isolation, source deletion, or active-match  |
| T-L2-UX-074 | L2 | UX | T1 | FR-§9.8-065 | Requirement acceptance: FR-§9.8-065 | Publication is a database transaction that requires all blocking quality checks to pass. |
| T-L2-SEC-016 | L2 | SEC | T2/T3 | FR-§9.8-066 | Requirement acceptance: FR-§9.8-066 | Source eligibility / Deterministic service gate / Active match, unfinalized capture, deleted source, wrong user, missing consent, non-post-game source. / |
| T-L2-SEC-017 | L2 | SEC | T2/T3 | FR-§9.8-067 | Requirement acceptance: FR-§9.8-067 | Evidence normalization / Deterministic validator / Evidence without source IDs, missing raw snapshot lineage, invalid timestamps, missing privacy/deletion metadata. / |
| T-L2-CC-014 | L2 | CC | T1 | FR-§9.8-068 | Requirement acceptance: FR-§9.8-068 | Candidate claim generation / Programmatic heuristics / Claims not derivable from Riot timeline/stat evidence in Layer 2. / |
| T-L2-CT-006 | L2 | CT | T2/T3 | FR-§9.8-069 | Requirement acceptance: FR-§9.8-069 | Model structured output / JSON Schema / Pydantic / Missing fields, invalid enums, malformed evidence refs, unknown support labels. / |
| T-L2-UT-312 | L2 | UT | T1 | FR-§9.8-070 | Requirement acceptance: FR-§9.8-070 | Claim/evidence compatibility / Deterministic matrix / Timeline-only wave, spacing, camera, target-selection, mechanics, intent, hidden-information, or player-POV claims. / |
| T-L2-UT-313 | L2 | UT | T1 | FR-§9.8-071 | Requirement acceptance: FR-§9.8-071 | Timestamp alignment / Programmatic validator / VOD evidence claiming exact game time with low alignment confidence. / |
| T-L2-UT-314 | L2 | UT | T1 | FR-§9.8-072 | Requirement acceptance: FR-§9.8-072 | Role/rank fit / Programmatic plus evaluator / ADC report using jungle-specific advice, Master+ specificity without evidence, low-rank overload. / |
| T-L2-UT-315 | L2 | UT | T1 | FR-§9.8-073 | Requirement acceptance: FR-§9.8-073 | Actionability / Programmatic plus evaluator / Vague advice without cue, action, and future success metric. / |
| T-L2-UT-316 | L2 | UT | T1 | FR-§9.8-074 | Requirement acceptance: FR-§9.8-074 | Positive evidence / Programmatic plus evaluator / Hollow praise or unsupported strengths. / |
| T-L2-UT-317 | L2 | UT | T1 | FR-§9.8-075 | Requirement acceptance: FR-§9.8-075 | Prioritization / Programmatic validator / More than one primary habit, too many above-fold findings, low-impact finding promoted. / |
| T-L2-CC-015 | L2 | CC | T1 | FR-§9.8-076 | Requirement acceptance: FR-§9.8-076 | Final prose / LLM evaluator plus lint rules / Generic advice, unsupported certainty, shaming, live advice, uncited match-specific claims. / |
| T-L2-IT-019 | L2 | IT | T2/T3 | FR-§9.8-077 | Requirement acceptance: FR-§9.8-077 | Publication / Deterministic DB transaction / Any blocking quality check fails. / |
| T-L2-SEC-018 | L2 | SEC | T2/T3 | FR-§9.8-078 | Requirement acceptance: FR-§9.8-078 | Memory eligibility / Deterministic validator / Limited-data, disputed, weak, deleted, or low-confidence findings promoting active patterns. / |
| T-L2-SEC-019 | L2 | SEC | T2/T3 | FR-§9.8-079 | Requirement acceptance: FR-§9.8-079 | Chat retrieval / Deterministic DB/service gate / Cross-user chunks, deleted sources, active matches, out-of-scope matches. / |
| T-L2-CC-016 | L2 | CC | T1 | FR-§9.8-080 | Requirement acceptance: FR-§9.8-080 | Chat answer / Citation verifier plus evaluator / Uncited match-specific claims, generic League answer replacing reviewed evidence, teammate blame, live tactical help. / |
| T-L6-UT-021 | L6 | UT | T1 | FR-§9.9-001 | Requirement acceptance: FR-§9.9-001 | "Why did we lose this game?" |
| T-L6-UT-022 | L6 | UT | T1 | FR-§9.9-002 | Requirement acceptance: FR-§9.9-002 | "What was my biggest mistake as Jinx?" |
| T-L6-UT-023 | L6 | UT | T1 | FR-§9.9-003 | Requirement acceptance: FR-§9.9-003 | "Was my 7:42 death avoidable?" |
| T-L6-UT-024 | L6 | UT | T1 | FR-§9.9-004 | Requirement acceptance: FR-§9.9-004 | "What should I have done before third dragon?" |
| T-L6-UT-025 | L6 | UT | T1 | FR-§9.9-005 | Requirement acceptance: FR-§9.9-005 | "Did I play teamfights well this game?" |
| T-L6-UT-026 | L6 | UT | T1 | FR-§9.9-006 | Requirement acceptance: FR-§9.9-006 | "Compare this game to my last three Kai'Sa games." |
| T-L6-UT-027 | L6 | UT | T1 | FR-§9.9-007 | Requirement acceptance: FR-§9.9-007 | "What should I practice next based on this VOD?" |
| T-L6-UX-007 | L6 | UX | T1 | FR-§9.9-008 | Requirement acceptance: FR-§9.9-008 | The bot can answer only from games that were imported, analyzed, or VOD-reviewed. |
| T-L6-UX-008 | L6 | UX | T1 | FR-§9.9-009 | Requirement acceptance: FR-§9.9-009 | The bot should clearly say when a question requires video evidence that is not available. |
| T-L6-UT-028 | L6 | UT | T1 | FR-§9.9-010 | Requirement acceptance: FR-§9.9-010 | The bot should cite timestamps, findings, and report sections where possible. |
| T-L6-CC-005 | L6 | CC | T1 | FR-§9.9-011 | Requirement acceptance: FR-§9.9-011 | The bot should avoid live-game advice and stay framed as post-game learning. |
| T-L6-UX-009 | L6 | UX | T1 | FR-§9.9-012 | Requirement acceptance: FR-§9.9-012 | The bot should not invent hidden information like enemy comms, jungle pathing not visible in evidence, or player intent. |
| T-L6-CC-006 | L6 | CC | T1 | FR-§9.9-013 | Requirement acceptance: FR-§9.9-013 | The bot must refuse live-game tactical questions and active-match analysis. |
| T-L6-UX-010 | L6 | UX | T1 | FR-§9.9-014 | Requirement acceptance: FR-§9.9-014 | The bot must distinguish known, inferred, and unknown facts. |
| T-L6-UT-029 | L6 | UT | T1 | FR-§9.9-015 | Requirement acceptance: FR-§9.9-015 | The bot must avoid teammate/opponent scoring or shaming and should anonymize third-party players by default. |
| T-L6-UX-011 | L6 | UX | T1 | FR-§9.9-016 | Requirement acceptance: FR-§9.9-016 | Build searchable chunks from completed reports, \`coaching_findings\`, \`coaching_claims\`, \`evidence_items\`, VOD segment observations, local-log summaries, and active mistake/strength patterns. |
| T-L6-SEC-004 | L6 | SEC | T2/T3 | FR-§9.9-017 | Requirement acceptance: FR-§9.9-017 | Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set before retrieval. |
| T-L6-SEC-005 | L6 | SEC | T2/T3 | FR-§9.9-018 | Requirement acceptance: FR-§9.9-018 | Use filters for tenant, user, match, explicit allowed source objects, champion, role, queue, date, analysis tier, source lifecycle status, quality status, retrieval permission, deletion status, and source type. |
| T-L6-UX-012 | L6 | UX | T1 | FR-§9.9-019 | Requirement acceptance: FR-§9.9-019 | Retrieve match-specific reviewed evidence first. If the question is cross-match, retrieve the scoped match set's findings/evidence first, then active mistake/strength patterns, and use generic champion knowledge only as labeled context after reviewed evidence  |
| T-L6-CT-003 | L6 | CT | T2/T3 | FR-§9.9-020 | Requirement acceptance: FR-§9.9-020 | Include cited evidence in the response payload. |
| T-L6-UT-030 | L6 | UT | T1 | FR-§9.9-021 | Requirement acceptance: FR-§9.9-021 | Store chat history so users can continue a coaching conversation. |
| T-L6-SEC-006 | L6 | SEC | T2/T3 | FR-§9.9-022 | Requirement acceptance: FR-§9.9-022 | Enforce \`tenant_id\`, \`user_id\`, source scope, retrieval eligibility, and source deletion status at the service/database layer, not only by prompting. |
| T-L6-PERF-002 | L6 | PERF | T4 | FR-§9.9-023 | Requirement acceptance: FR-§9.9-023 | Exclude active or unfinalized local-capture sessions from retrieval. |
| T-L6-UX-013 | L6 | UX | T1 | FR-§9.9-024 | Requirement acceptance: FR-§9.9-024 | Core Habit Coach: limited scoped follow-up over reviewed timeline Coach Cards when cost controls allow it. |
| T-L6-UX-014 | L6 | UX | T1 | FR-§9.9-025 | Requirement acceptance: FR-§9.9-025 | Pro Review Credits: timestamp-aware follow-up over VOD-sourced findings, clips, and report evidence only after controlled chat is stable. |
| T-L6-UX-015 | L6 | UX | T1 | FR-§9.9-026 | Requirement acceptance: FR-§9.9-026 | Future AI Mastery: chat over the user's full reviewed-game history, recurring patterns, completed habits, drills, and feedback-rated findings. |
| T-L6-UT-031 | L6 | UT | T1 | FR-§9.9-027 | Requirement acceptance: FR-§9.9-027 | Answers should be concise but actionable. |
| T-L6-UT-032 | L6 | UT | T1 | FR-§9.9-028 | Requirement acceptance: FR-§9.9-028 | Every answer should end with a next-game practice habit when appropriate. |
| T-L6-UT-033 | L6 | UT | T1 | FR-§9.9-029 | Requirement acceptance: FR-§9.9-029 | If the bot is uncertain, it should say what evidence would be needed to answer better. |
| T-L6-UX-016 | L6 | UX | T1 | FR-§9.9-030 | Requirement acceptance: FR-§9.9-030 | The bot should not use generic League knowledge as the primary answer for a reviewed-game question. Knowledge can frame the answer only after match-specific evidence is cited. |
| T-L6-UT-034 | L6 | UT | T1 | FR-§9.9-031 | Requirement acceptance: FR-§9.9-031 | Cross-match answers must name the match set, date range, champion/role filters, and evidence count behind the pattern. |
| T-L3A-PERF-002 | L3A | PERF | T4 | FR-§10.0-001 | Requirement acceptance: FR-§10.0-001 | Pre-probe file size and duration before accepting a job. |
| T-L3A-UX-002 | L3A | UX | T1 | FR-§10.0-002 | Requirement acceptance: FR-§10.0-002 | Reject or require upgrade for over-limit assets. |
| T-L3A-UT-009 | L3A | UT | T1 | FR-§10.0-003 | Requirement acceptance: FR-§10.0-003 | Segment before model calls. |
| T-L3A-E2E-001 | L3A | E2E | T4 | FR-§10.0-004 | Requirement acceptance: FR-§10.0-004 | Store successful segment outputs so later retries do not rerun them. |
| T-L3A-SEC-001 | L3A | SEC | T2/T3 | FR-§10.0-005 | Requirement acceptance: FR-§10.0-005 | Use deterministic segment keys to prevent duplicate processing. |
| T-L3A-PERF-003 | L3A | PERF | T4 | FR-§10.0-006 | Requirement acceptance: FR-§10.0-006 | Track cost per job and per segment. |
| T-L3A-UT-010 | L3A | UT | T1 | FR-§10.0-007 | Requirement acceptance: FR-§10.0-007 | Expose analysis coverage to the user. |
| T-L3A-IT-003 | L3A | IT | T2/T3 | FR-§10.0-008 | Requirement acceptance: FR-§10.0-008 | Validator and TDD mapping for the state machines must reference the state-machine family plus exact transition string, with transition anchors documented in Appendix A. |
| T-L3A-IT-004 | L3A | IT | T2/T3 | FR-§10.1-001 | Requirement acceptance: FR-§10.1-001 | User selects a match, provides a downloaded \`.rofl\` replay, or uploads an existing clip/VOD as fallback. |
| T-L3A-SEC-002 | L3A | SEC | T2/T3 | FR-§10.1-002 | Requirement acceptance: FR-§10.1-002 | User selects review scope and sees required provisional review units or VOD credits, depending on whether Layer 5 billing is active. |
| T-L3A-UX-003 | L3A | UX | T1 | FR-§10.1-003 | Requirement acceptance: FR-§10.1-003 | User sees what the review will and will not analyze, including whether the current job requires server-side replay rendering. |
| T-L3A-SEC-003 | L3A | SEC | T2/T3 | FR-§10.1-004 | Requirement acceptance: FR-§10.1-004 | User confirms replay/VOD processing consent, retention choice, and whether audio may be processed for existing videos. |
| T-L3A-UX-004 | L3A | UX | T1 | FR-§10.1-005 | Requirement acceptance: FR-§10.1-005 | Backend places a provisional review-unit or paid-credit hold after user confirmation. In private beta this may be \`not_required_private_beta\`, but the state model should still support paid holds. |
| T-L3A-IT-005 | L3A | IT | T2/T3 | FR-§10.1-006 | Requirement acceptance: FR-§10.1-006 | If the input is \`.rofl\`, backend creates \`replay_asset\` plus a pending \`replay_render_job\`; if the input is already video, backend creates \`vod_asset\` plus a pending \`vod_analysis_job\`. |
| T-L3A-CC-001 | L3A | CC | T1 | FR-§10.1-007 | Requirement acceptance: FR-§10.1-007 | \`.rofl\` files and existing videos upload to private object storage through short-lived signed URLs. |
| T-L3A-IT-006 | L3A | IT | T2/T3 | FR-§10.1-008 | Requirement acceptance: FR-§10.1-008 | For \`.rofl\` inputs, backend replay render workers fetch the replay from private storage, run a compatible replay environment, seek and record selected windows, encode WebM/MP4 outputs, and upload rendered assets back to private object storage. |
| T-L3A-IT-007 | L3A | IT | T2/T3 | FR-§10.1-009 | Requirement acceptance: FR-§10.1-009 | Worker probes rendered or uploaded video metadata with FFmpeg. |
| T-L3A-IT-008 | L3A | IT | T2/T3 | FR-§10.1-010 | Requirement acceptance: FR-§10.1-010 | Worker records video/game-clock alignment when known. |
| T-L3A-UX-005 | L3A | UX | T1 | FR-§10.1-011 | Requirement acceptance: FR-§10.1-011 | Worker segments video into review windows. |
| T-L3A-UT-011 | L3A | UT | T1 | FR-§10.1-012 | Requirement acceptance: FR-§10.1-012 | AI extracts observations per segment. |
| T-L3A-UT-012 | L3A | UT | T1 | FR-§10.1-013 | Requirement acceptance: FR-§10.1-013 | Segment observations are stored as \`evidence_items\`. |
| T-L3A-CC-002 | L3A | CC | T1 | FR-§10.1-014 | Requirement acceptance: FR-§10.1-014 | Coaching engine merges observations with Riot timeline and writes canonical \`coaching_findings\`. |
| T-L3A-UT-013 | L3A | UT | T1 | FR-§10.1-015 | Requirement acceptance: FR-§10.1-015 | Findings are calibrated with support labels, known/inferred/unknown fields, confidence, and data limitations. |
| T-L3A-IT-009 | L3A | IT | T2/T3 | FR-§10.1-016 | Requirement acceptance: FR-§10.1-016 | Final report is generated and passed through quality gates, or the job is marked partial/limited. |
| T-L3A-UX-006 | L3A | UX | T1 | FR-§10.1-017 | Requirement acceptance: FR-§10.1-017 | Provisional review units or paid credits are consumed only if a \`pass\` review is published or the user explicitly accepts a partial/limited review. |
| T-L3A-UX-007 | L3A | UX | T1 | FR-§10.1-018 | Requirement acceptance: FR-§10.1-018 | User sees passed or limited-data timestamped findings with clip-linked evidence and visible limitations. |
| T-L3A-UT-014 | L3A | UT | T1 | FR-§10.1-019 | Requirement acceptance: FR-§10.1-019 | Once Layer 4 exists, only quality-accepted findings update mistake memory; limited-data findings remain weak context until stronger evidence confirms them. |
| T-L3A-UX-008 | L3A | UX | T1 | FR-§10.1-020 | Requirement acceptance: FR-§10.1-020 | Credit states: \`not_required_private_beta\`, \`hold_pending\`, \`held\`, \`released\`, \`consumed\`, \`refunded\`, \`expired\`, and \`disputed\`. |
| T-L3A-UX-009 | L3A | UX | T1 | FR-§10.1-021 | Requirement acceptance: FR-§10.1-021 | Job creation starts as \`hold_pending\`; user confirmation moves it to \`held\` unless the beta is explicitly \`not_required_private_beta\`. |
| T-L3A-UX-010 | L3A | UX | T1 | FR-§10.1-022 | Requirement acceptance: FR-§10.1-022 | Failed technical jobs restore the provisional review unit or refund automatically / never consume paid credits. |
| T-L3A-SEC-004 | L3A | SEC | T2/T3 | FR-§10.1-023 | Requirement acceptance: FR-§10.1-023 | Unsupported patches, render-capacity failures, Replay API failures, source deletion before publication, user cancellation before a usable review, and quality-gate failures with no usable review release the hold automatically. |
| T-L3A-UX-011 | L3A | UX | T1 | FR-§10.1-024 | Requirement acceptance: FR-§10.1-024 | Limited/partial jobs enter \`awaiting_user_acceptance_for_partial\` and consume a provisional review unit or paid credit only if the user receives and accepts a usable review; otherwise offer retry, fallback video, timeline-only review, or refund/release. |
| T-L3A-UX-012 | L3A | UX | T1 | FR-§10.1-025 | Requirement acceptance: FR-§10.1-025 | If render succeeds for one window but analysis fails for another, the UI must show coverage by window and make no claim from the failed window. A selected-moment review asks acceptance before consuming the credit; future multi-window bundles must either prorat |
| T-L3A-SEC-005 | L3A | SEC | T2/T3 | FR-§10.1-026 | Requirement acceptance: FR-§10.1-026 | User cancellation before worker lease releases the hold. In private beta, cancellation after render start also releases the hold; later cancellation fees require a separate explicit billing policy, but the product must not charge before a usable review exists. |
| T-L3A-PERF-004 | L3A | PERF | T4 | FR-§10.1-027 | Requirement acceptance: FR-§10.1-027 | Provider/model cost overruns caused by system retries are not user-billable. |
| T-L3A-IT-010 | L3A | IT | T2/T3 | FR-§10.1-028 | Requirement acceptance: FR-§10.1-028 | Before Layer 5, provisional usage may be tracked through usage events and report entitlement snapshots. Once Layer 5 exists, the credit ledger records pending holds, consumption, refunds, expiration, and related job IDs. |
| T-L3A-UT-015 | L3A | UT | T1 | FR-§10.1-029 | Requirement acceptance: FR-§10.1-029 | VOD assets and generated clips are private by default. |
| T-L3A-CC-003 | L3A | CC | T1 | FR-§10.1-030 | Requirement acceptance: FR-§10.1-030 | Upload consent must disclose that footage may contain teammates, opponents, Riot IDs, game chat, voice, and user camera/mouse behavior. |
| T-L3A-SEC-006 | L3A | SEC | T2/T3 | FR-§10.1-031 | Requirement acceptance: FR-§10.1-031 | Generated clips inherit parent VOD privacy. |
| T-L3A-SEC-007 | L3A | SEC | T2/T3 | FR-§10.1-032 | Requirement acceptance: FR-§10.1-032 | Shared clips require explicit per-link opt-in, redaction controls, revocation, and optional expiration. |
| T-L3A-SEC-008 | L3A | SEC | T2/T3 | FR-§10.1-033 | Requirement acceptance: FR-§10.1-033 | Default shared clips should strip audio unless the user opts in, blur or crop chat where practical, and hide or anonymize names where practical. |
| T-L3A-SEC-009 | L3A | SEC | T2/T3 | FR-§10.1-034 | Requirement acceptance: FR-§10.1-034 | Deleting a replay/VOD source deletes or retrieval-disables the raw replay file, rendered clips, VOD assets, generated clips, VOD segment artifacts, VOD-sourced evidence items, VOD-sourced knowledge chunks, embeddings, and share links sourced from it. |
| T-L3A-CC-004 | L3A | CC | T1 | FR-§10.1-035 | Requirement acceptance: FR-§10.1-035 | Object storage must use private buckets, encryption, access logs, short-lived signed URLs, and no public bucket ACLs. |
| T-L3A-SEC-010 | L3A | SEC | T2/T3 | FR-§10.2-001 | Requirement acceptance: FR-§10.2-001 | User has explicitly enabled auto-record consent and selected local storage/capture settings. |
| T-L3A-PERF-005 | L3A | PERF | T4 | FR-§10.2-002 | Requirement acceptance: FR-§10.2-002 | Optional native/local capture detects game/replay. |
| T-L3A-PERF-006 | L3A | PERF | T4 | FR-§10.2-003 | Requirement acceptance: FR-§10.2-003 | Optional native/local capture records full match or important windows. |
| T-L3A-PERF-007 | L3A | PERF | T4 | FR-§10.2-004 | Requirement acceptance: FR-§10.2-004 | Optional native/local capture stores file locally. |
| T-L3A-IT-011 | L3A | IT | T2/T3 | FR-§10.2-005 | Requirement acceptance: FR-§10.2-005 | After match, user confirms upload or auto-upload if enabled. |
| T-L3A-UT-016 | L3A | UT | T1 | FR-§10.2-006 | Requirement acceptance: FR-§10.2-006 | Backend runs same VOD analysis pipeline. |
| T-L3B-CC-005 | L3B | CC | T1 | FR-§10.3-001 | Requirement acceptance: FR-§10.3-001 | User downloads the replay from the Riot client and selects or uploads the \`.rofl\` file in the web app. |
| T-L3B-IT-004 | L3B | IT | T2/T3 | FR-§10.3-002 | Requirement acceptance: FR-§10.3-002 | Backend extracts safe replay metadata where possible, links the replay to the imported match, and creates a \`replay_render_job\`. |
| T-L3B-CC-006 | L3B | CC | T1 | FR-§10.3-003 | Requirement acceptance: FR-§10.3-003 | Backend chooses initial render windows from Riot timeline/review-window heuristics, user-selected timestamps, and replay metadata. Early releases should render selected windows first, not whole games by default. |
| T-L3B-PERF-003 | L3B | PERF | T4 | FR-§10.3-004 | Requirement acceptance: FR-§10.3-004 | The first render canary supports only current-patch replays, one selected window, one target participant, one render profile, one supported environment family, and a hard concurrency cap. |
| T-L3B-PERF-004 | L3B | PERF | T4 | FR-§10.3-005 | Requirement acceptance: FR-§10.3-005 | Patch archives, old-patch replay support, multiple simultaneous windows, role-phase bundles, and full-game rendering are explicitly out of scope until the canary survives at least one patch rollover and meets render success/cost targets. |
| T-L3B-IT-005 | L3B | IT | T2/T3 | FR-§10.3-006 | Requirement acceptance: FR-§10.3-006 | Backend scheduler assigns the job to an isolated replay render worker with a compatible League/replay environment for the replay patch. |
| T-L3B-PERF-005 | L3B | PERF | T4 | FR-§10.3-007 | Requirement acceptance: FR-§10.3-007 | Render worker verifies patch compatibility, replay integrity, storage budget, render profile, and replay-control availability. |
| T-L3B-IT-006 | L3B | IT | T2/T3 | FR-§10.3-008 | Requirement acceptance: FR-§10.3-008 | Render worker launches the \`.rofl\` inside the controlled render environment and waits for replay playback plus replay-control endpoints. |
| T-L3B-CT-004 | L3B | CT | T2/T3 | FR-§10.3-009 | Requirement acceptance: FR-§10.3-009 | Render worker uses playback controls to seek to requested windows, set playback speed/render options where supported, start recording, poll recording state, and stop recording. |
| T-L3B-IT-007 | L3B | IT | T2/T3 | FR-§10.3-010 | Requirement acceptance: FR-§10.3-010 | Render worker writes WebM/MP4 render outputs, computes checksums, and uploads the rendered assets to private object storage. |
| T-L3B-UX-003 | L3B | UX | T1 | FR-§10.3-011 | Requirement acceptance: FR-§10.3-011 | Backend creates \`vod_asset\` records for rendered outputs, links them back to the source \`replay_asset\` and match, then runs the normal probe, segment, visual analysis, finding, quality, and publication flow. |
| T-L3B-UX-004 | L3B | UX | T1 | FR-§10.3-012 | Requirement acceptance: FR-§10.3-012 | User sees render progress, failures, retry actions, and final timestamped findings entirely in the web app. |
| T-L3B-CT-005 | L3B | CT | T2/T3 | FR-§10.3-013 | Requirement acceptance: FR-§10.3-013 | \`unsupported_patch\`: explain that League replay playback is patch-bound and request a supported replay or fallback video. |
| T-L3B-PERF-006 | L3B | PERF | T4 | FR-§10.3-014 | Requirement acceptance: FR-§10.3-014 | \`capacity_unavailable\`: queue, retry, or ask the user to wait without consuming credits. |
| T-L3B-IT-008 | L3B | IT | T2/T3 | FR-§10.3-015 | Requirement acceptance: FR-§10.3-015 | \`replay_api_unavailable\`: mark the render environment unhealthy and retry on a different worker; do not proceed with fake analysis. |
| T-L3B-UX-005 | L3B | UX | T1 | FR-§10.3-016 | Requirement acceptance: FR-§10.3-016 | \`render_failed\` / \`failed_retryable\` / \`failed_final\`: preserve redacted logs, allow retry where safe, and avoid consuming paid credits unless a usable review is produced and accepted/published. |
| T-L3B-UT-002 | L3B | UT | T1 | FR-§10.3-017 | Requirement acceptance: FR-§10.3-017 | \`user_cancelled\`: cancel cleanly and leave the replay asset private/deletable. |
| T-L3B-UT-003 | L3B | UT | T1 | FR-§10.3-018 | Requirement acceptance: FR-§10.3-018 | \`alignment_low\`: publish only limited-data findings unless timestamps can be corrected. |
| T-L3B-UX-006 | L3B | UX | T1 | FR-§10.3-019 | Requirement acceptance: FR-§10.3-019 | \`client_auth_required\`, \`client_terms_or_update_blocked\`, or \`anti_cheat_or_policy_blocked\`: pause render expansion until policy, account/session, and environment questions are resolved. |
| T-L3B-UX-007 | L3B | UX | T1 | FR-§10.3-020 | Requirement acceptance: FR-§10.3-020 | A failed render does not mean the review failed. The timeline Coach Card remains available if it passed quality gates. |
| T-L3B-UX-008 | L3B | UX | T1 | FR-§10.3-021 | Requirement acceptance: FR-§10.3-021 | Technical render failures do not consume credits or provisional review units. |
| T-L3B-UT-004 | L3B | UT | T1 | FR-§10.3-022 | Requirement acceptance: FR-§10.3-022 | Unsupported patches should be explained as patch-bound replay playback, not as user error. |
| T-L3B-UT-005 | L3B | UT | T1 | FR-§10.3-023 | Requirement acceptance: FR-§10.3-023 | Low alignment or poor visibility prevents \`vod_confirmed\` labels. |
| T-L3B-UX-009 | L3B | UX | T1 | FR-§10.3-024 | Requirement acceptance: FR-§10.3-024 | Manual video upload is a fallback, not the normal workflow. |
| T-L3A-UX-013 | L3A | UX | T1 | FR-§10.4-001 | Requirement acceptance: FR-§10.4-001 | Analyze only the selected review window. |
| T-L3A-UT-017 | L3A | UT | T1 | FR-§10.4-002 | Requirement acceptance: FR-§10.4-002 | Use adjacent backfill only when quality checks need a small amount of missing context to avoid an unsupported decisive claim. |
| T-L3A-UX-014 | L3A | UX | T1 | FR-§10.4-003 | Requirement acceptance: FR-§10.4-003 | Do not run broad full-game candidate analysis for the first reviewed-moment VOD product. |
| T-L3A-PERF-008 | L3A | PERF | T4 | FR-§10.4-004 | Requirement acceptance: FR-§10.4-004 | Default death-before-objective window: 35 seconds before death to 12 seconds after death, extended to the objective event only if it occurs within +45 seconds, hard cap 100 seconds. |
| T-L3A-PERF-009 | L3A | PERF | T4 | FR-§10.4-005 | Requirement acceptance: FR-§10.4-005 | Default unsafe-damage/teamfight-positioning window: 20 seconds before engage or first major damage to 15 seconds after fight exit/death, hard cap 75 seconds. |
| T-L3A-PERF-010 | L3A | PERF | T4 | FR-§10.4-006 | Requirement acceptance: FR-§10.4-006 | Default bad-reset/unspent-gold window: 35 seconds before rotation or recall decision to 20 seconds after fight start/death, with optional backfill for the prior wave crash or recall opportunity, hard cap 120 seconds. |
| T-L3A-IT-012 | L3A | IT | T2/T3 | FR-§10.4-007 | Requirement acceptance: FR-§10.4-007 | \`farm_drop_after_lane\` is not eligible for the first replay-render canary unless the user selects a timestamp, because it often needs broader map context and repeated windows. |
| T-L3A-PERF-011 | L3A | PERF | T4 | FR-§10.4-008 | Requirement acceptance: FR-§10.4-008 | Default positive disciplined-fight-entry window: 15 seconds before fight entry to 20 seconds after contribution or exit, hard cap 60 seconds. |
| T-L3A-UT-018 | L3A | UT | T1 | FR-§10.4-009 | Requirement acceptance: FR-§10.4-009 | Maximum initial windows: 1. |
| T-L3A-UT-019 | L3A | UT | T1 | FR-§10.4-010 | Requirement acceptance: FR-§10.4-010 | Maximum backfill windows: 1. |
| T-L3A-IT-013 | L3A | IT | T2/T3 | FR-§10.4-011 | Requirement acceptance: FR-§10.4-011 | Maximum total rendered seconds in private beta: 160. |
| T-L3A-UX-015 | L3A | UX | T1 | FR-§10.4-012 | Requirement acceptance: FR-§10.4-012 | The finding depends on wave state but the wave state is not visible in the selected clip. |
| T-L3A-UT-020 | L3A | UT | T1 | FR-§10.4-013 | Requirement acceptance: FR-§10.4-013 | The finding depends on a recall opportunity but the selected clip starts after the opportunity. |
| T-L3A-UT-021 | L3A | UT | T1 | FR-§10.4-014 | Requirement acceptance: FR-§10.4-014 | The finding depends on objective setup and the clip starts after the first river move. |
| T-L3A-UT-022 | L3A | UT | T1 | FR-§10.4-015 | Requirement acceptance: FR-§10.4-015 | The model/evaluator says a planned publishable claim would be unsupported without prior context. |
| T-L3A-UT-023 | L3A | UT | T1 | FR-§10.4-016 | Requirement acceptance: FR-§10.4-016 | Video/game alignment is medium and a second anchor event is needed. |
| T-L3A-UT-024 | L3A | UT | T1 | FR-§10.4-017 | Requirement acceptance: FR-§10.4-017 | All player deaths: from 25 seconds before to 10 seconds after. |
| T-L3A-UT-025 | L3A | UT | T1 | FR-§10.4-018 | Requirement acceptance: FR-§10.4-018 | Objective fights: 45 seconds before to 20 seconds after. |
| T-L3A-UX-016 | L3A | UX | T1 | FR-§10.4-019 | Requirement acceptance: FR-§10.4-019 | First 8 minutes of lane phase for selected deep reviews. |
| T-L3A-UT-026 | L3A | UT | T1 | FR-§10.4-020 | Requirement acceptance: FR-§10.4-020 | First jungle clear for jungle games. |
| T-L3A-UT-027 | L3A | UT | T1 | FR-§10.4-021 | Requirement acceptance: FR-§10.4-021 | First reset and first major component timing. |
| T-L3A-UT-028 | L3A | UT | T1 | FR-§10.4-022 | Requirement acceptance: FR-§10.4-022 | First roam or first failed roam for mid/support games. |
| T-L3A-UT-029 | L3A | UT | T1 | FR-§10.4-023 | Requirement acceptance: FR-§10.4-023 | Major gold swings. |
| T-L3A-UT-030 | L3A | UT | T1 | FR-§10.4-024 | Requirement acceptance: FR-§10.4-024 | Baron/dragon setup windows. |
| T-L3A-UT-031 | L3A | UT | T1 | FR-§10.4-025 | Requirement acceptance: FR-§10.4-025 | Side-lane transition after lane phase. |
| T-L3A-UT-032 | L3A | UT | T1 | FR-§10.4-026 | Requirement acceptance: FR-§10.4-026 | Final decisive fight. |
| T-L3A-UT-033 | L3A | UT | T1 | FR-§10.4-027 | Requirement acceptance: FR-§10.4-027 | Generate timeline candidates from deaths, objectives, tower kills, major kill clusters, gold swings, recall/item-spike windows, and decisive fights. |
| T-L3A-UT-034 | L3A | UT | T1 | FR-§10.4-028 | Requirement acceptance: FR-§10.4-028 | Generate role-template candidates: lane phase, first crash/reset, jungle first clear, support roam windows, ADC teamfight windows, and side-lane transition. |
| T-L3A-UT-035 | L3A | UT | T1 | FR-§10.4-029 | Requirement acceptance: FR-§10.4-029 | Add user-selected timestamps when the user asks for a specific moment. |
| T-L3A-PERF-012 | L3A | PERF | T4 | FR-§10.4-030 | Requirement acceptance: FR-§10.4-030 | Score candidates by likely game impact, role relevance, evidence gap, confidence, and tier budget. |
| T-L3A-UT-036 | L3A | UT | T1 | FR-§10.4-031 | Requirement acceptance: FR-§10.4-031 | Merge overlapping windows while preserving all selection reasons. |
| T-L3A-UT-037 | L3A | UT | T1 | FR-§10.4-032 | Requirement acceptance: FR-§10.4-032 | Analyze high-priority windows first. |
| T-L3A-IT-014 | L3A | IT | T2/T3 | FR-§10.4-033 | Requirement acceptance: FR-§10.4-033 | If quality checks identify unsupported decisive claims, queue adjacent backfill windows and rerun merge/quality checks. |
| T-L3A-CT-001 | L3A | CT | T2/T3 | FR-§10.4-034 | Requirement acceptance: FR-§10.4-034 | Adjacent backfill may be requested only to support, qualify, or reject a specific candidate claim. |
| T-L3A-UX-017 | L3A | UX | T1 | FR-§10.4-035 | Requirement acceptance: FR-§10.4-035 | Backfill cannot be used to fish for unrelated report bloat in the reviewed-moment MVP. |
| T-L3A-UT-038 | L3A | UT | T1 | FR-§10.4-036 | Requirement acceptance: FR-§10.4-036 | If backfill is unavailable, unsupported decisive claims must be downgraded, blocked, or marked \`needs_more_context\`. |
| T-L3A-UT-039 | L3A | UT | T1 | FR-§10.5-001 | Requirement acceptance: FR-§10.5-001 | Lane fundamentals. |
| T-L3A-UT-040 | L3A | UT | T1 | FR-§10.5-002 | Requirement acceptance: FR-§10.5-002 | Wave management. |
| T-L3A-UT-041 | L3A | UT | T1 | FR-§10.5-003 | Requirement acceptance: FR-§10.5-003 | Trading and spacing. |
| T-L3A-UT-042 | L3A | UT | T1 | FR-§10.5-004 | Requirement acceptance: FR-§10.5-004 | Cooldown usage. |
| T-L3A-UT-043 | L3A | UT | T1 | FR-§10.5-005 | Requirement acceptance: FR-§10.5-005 | Jungle tracking. |
| T-L3A-UT-044 | L3A | UT | T1 | FR-§10.5-006 | Requirement acceptance: FR-§10.5-006 | Jungle clearing. |
| T-L3A-UT-045 | L3A | UT | T1 | FR-§10.5-007 | Requirement acceptance: FR-§10.5-007 | Jungle pathing. |
| T-L3A-UT-046 | L3A | UT | T1 | FR-§10.5-008 | Requirement acceptance: FR-§10.5-008 | Lane priority recognition. |
| T-L3A-UT-047 | L3A | UT | T1 | FR-§10.5-009 | Requirement acceptance: FR-§10.5-009 | Matchup execution. |
| T-L3A-UX-018 | L3A | UX | T1 | FR-§10.5-010 | Requirement acceptance: FR-§10.5-010 | Build path execution. |
| T-L3A-UX-019 | L3A | UX | T1 | FR-§10.5-011 | Requirement acceptance: FR-§10.5-011 | Rune page fit. |
| T-L3A-UT-048 | L3A | UT | T1 | FR-§10.5-012 | Requirement acceptance: FR-§10.5-012 | Win condition execution. |
| T-L3A-UT-049 | L3A | UT | T1 | FR-§10.5-013 | Requirement acceptance: FR-§10.5-013 | Recall and tempo. |
| T-L3A-UT-050 | L3A | UT | T1 | FR-§10.5-014 | Requirement acceptance: FR-§10.5-014 | Vision and objective setup. |
| T-L3A-UT-051 | L3A | UT | T1 | FR-§10.5-015 | Requirement acceptance: FR-§10.5-015 | Map movement. |
| T-L3A-UT-052 | L3A | UT | T1 | FR-§10.5-016 | Requirement acceptance: FR-§10.5-016 | Side-lane macro. |
| T-L3A-UT-053 | L3A | UT | T1 | FR-§10.5-017 | Requirement acceptance: FR-§10.5-017 | Teamfight positioning. |
| T-L3A-UT-054 | L3A | UT | T1 | FR-§10.5-018 | Requirement acceptance: FR-§10.5-018 | Target selection. |
| T-L3A-UT-055 | L3A | UT | T1 | FR-§10.5-019 | Requirement acceptance: FR-§10.5-019 | Mechanical execution. |
| T-L3A-UT-056 | L3A | UT | T1 | FR-§10.5-020 | Requirement acceptance: FR-§10.5-020 | Positive/reinforcement. |
| T-L9-IT-001 | L9 | IT | T2/T3 | FR-§10.6-001 | Requirement acceptance: FR-§10.6-001 | What was the player's job in this team composition? |
| T-L9-UT-001 | L9 | UT | T1 | FR-§10.6-002 | Requirement acceptance: FR-§10.6-002 | What was the enemy team's win condition? |
| T-L9-UT-002 | L9 | UT | T1 | FR-§10.6-003 | Requirement acceptance: FR-§10.6-003 | What lane or side of the map should the player have played toward? |
| T-L9-UX-001 | L9 | UX | T1 | FR-§10.6-004 | Requirement acceptance: FR-§10.6-004 | Did the player use the correct build and rune setup for the matchup and game state? |
| T-L9-UT-003 | L9 | UT | T1 | FR-§10.6-005 | Requirement acceptance: FR-§10.6-005 | Did the player execute lane phase or jungle clear according to the matchup? |
| T-L9-UT-004 | L9 | UT | T1 | FR-§10.6-006 | Requirement acceptance: FR-§10.6-006 | What were the biggest turning points? |
| T-L9-UT-005 | L9 | UT | T1 | FR-§10.6-007 | Requirement acceptance: FR-§10.6-007 | Which mistakes were decision mistakes, mechanical mistakes, information mistakes, or execution mistakes? |
| T-L9-UT-006 | L9 | UT | T1 | FR-§10.6-008 | Requirement acceptance: FR-§10.6-008 | Which good plays should the player repeat? |
| T-L9-UT-007 | L9 | UT | T1 | FR-§10.6-009 | Requirement acceptance: FR-§10.6-009 | What are the highest-value habits for the next 3 games? |
| T-L9-UT-008 | L9 | UT | T1 | FR-§10.6-010 | Requirement acceptance: FR-§10.6-010 | Level 1-3 plan. |
| T-L9-UT-009 | L9 | UT | T1 | FR-§10.6-011 | Requirement acceptance: FR-§10.6-011 | Wave control. |
| T-L9-UT-010 | L9 | UT | T1 | FR-§10.6-012 | Requirement acceptance: FR-§10.6-012 | Trade pattern. |
| T-L9-UT-011 | L9 | UT | T1 | FR-§10.6-013 | Requirement acceptance: FR-§10.6-013 | Cooldown and threat range. |
| T-L9-UT-012 | L9 | UT | T1 | FR-§10.6-014 | Requirement acceptance: FR-§10.6-014 | Recall timing. |
| T-L9-UT-013 | L9 | UT | T1 | FR-§10.6-015 | Requirement acceptance: FR-§10.6-015 | Roam or stay decisions. |
| T-L9-UT-014 | L9 | UT | T1 | FR-§10.6-016 | Requirement acceptance: FR-§10.6-016 | Vision placement around lane timing. |
| T-L9-UT-015 | L9 | UT | T1 | FR-§10.6-017 | Requirement acceptance: FR-§10.6-017 | Mid-game lane assignments. |
| T-L9-UT-016 | L9 | UT | T1 | FR-§10.6-018 | Requirement acceptance: FR-§10.6-018 | Teamfight positioning based on champion role. |
| T-L9-UT-017 | L9 | UT | T1 | FR-§10.6-019 | Requirement acceptance: FR-§10.6-019 | First clear quality. |
| T-L9-UT-018 | L9 | UT | T1 | FR-§10.6-020 | Requirement acceptance: FR-§10.6-020 | Route selection. |
| T-L9-UT-019 | L9 | UT | T1 | FR-§10.6-021 | Requirement acceptance: FR-§10.6-021 | Whether pathing matched lane priority and win condition. |
| T-L9-UT-020 | L9 | UT | T1 | FR-§10.6-022 | Requirement acceptance: FR-§10.6-022 | Enemy jungle tracking. |
| T-L9-UT-021 | L9 | UT | T1 | FR-§10.6-023 | Requirement acceptance: FR-§10.6-023 | Gank and countergank choices. |
| T-L9-UT-022 | L9 | UT | T1 | FR-§10.6-024 | Requirement acceptance: FR-§10.6-024 | Objective sequencing. |
| T-L9-UT-023 | L9 | UT | T1 | FR-§10.6-025 | Requirement acceptance: FR-§10.6-025 | Reset timing. |
| T-L9-UT-024 | L9 | UT | T1 | FR-§10.6-026 | Requirement acceptance: FR-§10.6-026 | Invade windows. |
| T-L9-UT-025 | L9 | UT | T1 | FR-§10.6-027 | Requirement acceptance: FR-§10.6-027 | Covering winning lanes or stabilizing losing lanes. |
| T-L9-UT-026 | L9 | UT | T1 | FR-§10.6-028 | Requirement acceptance: FR-§10.6-028 | Lane matchup execution. |
| T-L9-UT-027 | L9 | UT | T1 | FR-§10.6-029 | Requirement acceptance: FR-§10.6-029 | Roam windows. |
| T-L9-IT-002 | L9 | IT | T2/T3 | FR-§10.6-030 | Requirement acceptance: FR-§10.6-030 | Recall sync. |
| T-L9-UT-028 | L9 | UT | T1 | FR-§10.6-031 | Requirement acceptance: FR-§10.6-031 | Vision line setup. |
| T-L9-UT-029 | L9 | UT | T1 | FR-§10.6-032 | Requirement acceptance: FR-§10.6-032 | Objective control. |
| T-L9-UT-030 | L9 | UT | T1 | FR-§10.6-033 | Requirement acceptance: FR-§10.6-033 | Engage/disengage decision quality. |
| T-L9-UT-031 | L9 | UT | T1 | FR-§10.6-034 | Requirement acceptance: FR-§10.6-034 | Carry protection. |
| T-L9-UT-032 | L9 | UT | T1 | FR-§10.6-035 | Requirement acceptance: FR-§10.6-035 | Timestamp. |
| T-L9-UT-033 | L9 | UT | T1 | FR-§10.6-036 | Requirement acceptance: FR-§10.6-036 | What happened. |
| T-L9-UT-034 | L9 | UT | T1 | FR-§10.6-037 | Requirement acceptance: FR-§10.6-037 | Why it mattered. |
| T-L9-UT-035 | L9 | UT | T1 | FR-§10.6-038 | Requirement acceptance: FR-§10.6-038 | Better play. |
| T-L9-UT-036 | L9 | UT | T1 | FR-§10.6-039 | Requirement acceptance: FR-§10.6-039 | Evidence from video and/or timeline. |
| T-L9-UT-037 | L9 | UT | T1 | FR-§10.6-040 | Requirement acceptance: FR-§10.6-040 | Confidence. |
| T-L9-UT-038 | L9 | UT | T1 | FR-§10.6-041 | Requirement acceptance: FR-§10.6-041 | Positive alternative if the player did something well nearby. |
| T-L9-UT-039 | L9 | UT | T1 | FR-§10.6-042 | Requirement acceptance: FR-§10.6-042 | A practice habit. |
| T-L9-UX-002 | L9 | UX | T1 | FR-§10.6-043 | Requirement acceptance: FR-§10.6-043 | Known/inferred/unknown separation so the review does not invent intent, comms, unseen jungle pathing, or camera awareness. |
| T-L9-UT-040 | L9 | UT | T1 | FR-§10.6-044 | Requirement acceptance: FR-§10.6-044 | A support label that reflects the strongest evidence for that claim, not merely the presence of a VOD asset. |
| T-L9-UX-003 | L9 | UX | T1 | FR-§10.6-045 | Requirement acceptance: FR-§10.6-045 | \`replay_world_vod\` can support world-state, wave-state, spacing, positioning, target-selection where attacks are visible, and other visible-action claims. |
| T-L9-UX-004 | L9 | UX | T1 | FR-§10.6-046 | Requirement acceptance: FR-§10.6-046 | \`uploaded_player_pov_vod\` is required for camera-awareness, screen-attention, cursor-visible mechanical, or player-POV UI claims. |
| T-L9-UX-005 | L9 | UX | T1 | FR-§10.6-047 | Requirement acceptance: FR-§10.6-047 | Omniscient or spectator replay information must be labeled as post-game context and cannot be used to claim what the player should have known. |
| T-L9-UX-006 | L9 | UX | T1 | FR-§10.6-048 | Requirement acceptance: FR-§10.6-048 | If replay VOD reveals a hidden enemy position, the coach may discuss it as post-game context only after also checking what visible cues the player could reasonably act on. |
| T-L1-UT-012 | L1 | UT | T1 | FR-§11.1-001 | Requirement acceptance: FR-§11.1-001 | User connects account. |
| T-L1-UX-008 | L1 | UX | T1 | FR-§11.1-002 | Requirement acceptance: FR-§11.1-002 | Backend stores PUUID and region. |
| T-L1-IT-001 | L1 | IT | T2/T3 | FR-§11.1-003 | Requirement acceptance: FR-§11.1-003 | Background job fetches recent match IDs. |
| T-L1-IT-002 | L1 | IT | T2/T3 | FR-§11.1-004 | Requirement acceptance: FR-§11.1-004 | Backend imports match detail and timeline. |
| T-L1-CC-005 | L1 | CC | T1 | FR-§11.1-005 | Requirement acceptance: FR-§11.1-005 | Raw match/timeline payloads are stored as immutable \`riot_raw_snapshots\` with payload hashes. |
| T-L1-UX-009 | L1 | UX | T1 | FR-§11.1-006 | Requirement acceptance: FR-§11.1-006 | Required match and participant facts are normalized into \`matches\` and \`match_participants\`. |
| T-L1-UT-013 | L1 | UT | T1 | FR-§11.1-007 | Requirement acceptance: FR-§11.1-007 | Derived metrics are computed from raw snapshots and normalized facts with an input digest. |
| T-L1-UT-014 | L1 | UT | T1 | FR-§11.1-008 | Requirement acceptance: FR-§11.1-008 | Evidence items are created for citation-worthy timeline events and derived metric windows. |
| T-L1-IT-003 | L1 | IT | T2/T3 | FR-§11.1-009 | Requirement acceptance: FR-§11.1-009 | Analysis jobs generate report findings with claim-level support labels and confidence. |
| T-L1-UT-015 | L1 | UT | T1 | FR-§11.1-010 | Requirement acceptance: FR-§11.1-010 | Quality gates decide whether the report passes, needs revision, is limited-data, or fails. |
| T-L1-UX-010 | L1 | UX | T1 | FR-§11.1-011 | Requirement acceptance: FR-§11.1-011 | Passed or limited-data reports are stored as generated publication artifacts with visible limitations. |
| T-L1-UT-016 | L1 | UT | T1 | FR-§11.1-012 | Requirement acceptance: FR-§11.1-012 | Layer 4+ mistake memory and practice habits are updated only from accepted findings that satisfy evidence and promotion rules. |
| T-L1-UT-017 | L1 | UT | T1 | FR-§11.1-013 | Requirement acceptance: FR-§11.1-013 | Current Habit surfaces update according to the layers that are enabled; broader dashboard/progress surfaces wait until their later layers. |
| T-L1-UT-018 | L1 | UT | T1 | FR-§11.2-001 | Requirement acceptance: FR-§11.2-001 | CS/min by phase. |
| T-L1-UX-011 | L1 | UX | T1 | FR-§11.2-002 | Requirement acceptance: FR-§11.2-002 | CS/min tracker against player average, champion benchmark, and rank-band expectation where available. |
| T-L1-SEC-005 | L1 | SEC | T2/T3 | FR-§11.2-003 | Requirement acceptance: FR-§11.2-003 | Farm retention after lane phase. |
| T-L1-UT-019 | L1 | UT | T1 | FR-§11.2-004 | Requirement acceptance: FR-§11.2-004 | Gold/min. |
| T-L1-SEC-006 | L1 | SEC | T2/T3 | FR-§11.2-005 | Requirement acceptance: FR-§11.2-005 | Gold spent vs unspent gold before key fights. |
| T-L1-UT-020 | L1 | UT | T1 | FR-§11.2-006 | Requirement acceptance: FR-§11.2-006 | XP trend where inferable. |
| T-L1-UT-021 | L1 | UT | T1 | FR-§11.2-007 | Requirement acceptance: FR-§11.2-007 | Death count and death timing. |
| T-L1-UT-022 | L1 | UT | T1 | FR-§11.2-008 | Requirement acceptance: FR-§11.2-008 | Objective participation. |
| T-L1-UT-023 | L1 | UT | T1 | FR-§11.2-009 | Requirement acceptance: FR-§11.2-009 | Vision score. |
| T-L1-UT-024 | L1 | UT | T1 | FR-§11.2-010 | Requirement acceptance: FR-§11.2-010 | Ward placements and removals. |
| T-L1-UT-025 | L1 | UT | T1 | FR-§11.2-011 | Requirement acceptance: FR-§11.2-011 | Damage profile. |
| T-L1-UT-026 | L1 | UT | T1 | FR-§11.2-012 | Requirement acceptance: FR-§11.2-012 | Item timings. |
| T-L1-UX-012 | L1 | UX | T1 | FR-§11.2-013 | Requirement acceptance: FR-§11.2-013 | Build path order and adaptation to enemy team composition. |
| T-L1-UT-027 | L1 | UT | T1 | FR-§11.2-014 | Requirement acceptance: FR-§11.2-014 | Rune setup and matchup fit. |
| T-L1-UT-028 | L1 | UT | T1 | FR-§11.2-015 | Requirement acceptance: FR-§11.2-015 | Level timings. |
| T-L1-UT-029 | L1 | UT | T1 | FR-§11.2-016 | Requirement acceptance: FR-§11.2-016 | Kill participation. |
| T-L1-UT-030 | L1 | UT | T1 | FR-§11.2-017 | Requirement acceptance: FR-§11.2-017 | Matchup context. |
| T-L1-UT-031 | L1 | UT | T1 | FR-§11.2-018 | Requirement acceptance: FR-§11.2-018 | Team composition identity. |
| T-L1-UT-032 | L1 | UT | T1 | FR-§11.2-019 | Requirement acceptance: FR-§11.2-019 | Player-side win condition. |
| T-L1-UT-033 | L1 | UT | T1 | FR-§11.2-020 | Requirement acceptance: FR-§11.2-020 | Lane/jungle side to play toward. |
| T-L1-UT-034 | L1 | UT | T1 | FR-§11.2-021 | Requirement acceptance: FR-§11.2-021 | Objective setup timing. |
| T-L1-UT-035 | L1 | UT | T1 | FR-§11.2-022 | Requirement acceptance: FR-§11.2-022 | Champion win rate. |
| T-L1-PERF-002 | L1 | PERF | T4 | FR-§11.2-023 | Requirement acceptance: FR-§11.2-023 | Role performance. |
| T-L1-UT-036 | L1 | UT | T1 | FR-§11.2-024 | Requirement acceptance: FR-§11.2-024 | CS consistency. |
| T-L1-UT-037 | L1 | UT | T1 | FR-§11.2-025 | Requirement acceptance: FR-§11.2-025 | CS/min trend by champion and role. |
| T-L1-UX-013 | L1 | UX | T1 | FR-§11.2-026 | Requirement acceptance: FR-§11.2-026 | Build path patterns and repeated suboptimal purchases. |
| T-L1-UT-038 | L1 | UT | T1 | FR-§11.2-027 | Requirement acceptance: FR-§11.2-027 | Rune selection patterns. |
| T-L1-UT-039 | L1 | UT | T1 | FR-§11.2-028 | Requirement acceptance: FR-§11.2-028 | Death pattern by minute. |
| T-L1-UT-040 | L1 | UT | T1 | FR-§11.2-029 | Requirement acceptance: FR-§11.2-029 | Objective setup consistency. |
| T-L1-UT-041 | L1 | UT | T1 | FR-§11.2-030 | Requirement acceptance: FR-§11.2-030 | Vision habit trend. |
| T-L1-UT-042 | L1 | UT | T1 | FR-§11.2-031 | Requirement acceptance: FR-§11.2-031 | Most common mistake categories. |
| T-L1-UT-043 | L1 | UT | T1 | FR-§11.2-032 | Requirement acceptance: FR-§11.2-032 | Practice goal completion. |
| T-L1-UT-044 | L1 | UT | T1 | FR-§11.2-033 | Requirement acceptance: FR-§11.2-033 | Win condition execution trend. |
| T-L1-UT-045 | L1 | UT | T1 | FR-§11.2-034 | Requirement acceptance: FR-§11.2-034 | Matchup-specific repeated issues. |
| T-L1-UT-046 | L1 | UT | T1 | FR-§11.3-001 | Requirement acceptance: FR-§11.3-001 | Death occurs within 60 seconds before dragon/baron. |
| T-L1-UT-047 | L1 | UT | T1 | FR-§11.3-002 | Requirement acceptance: FR-§11.3-002 | Player had no completed item spend despite enough gold. |
| T-L1-UT-048 | L1 | UT | T1 | FR-§11.3-003 | Requirement acceptance: FR-§11.3-003 | Team loses objective after death. |
| T-L1-IT-004 | L1 | IT | T2/T3 | FR-§11.3-004 | Requirement acceptance: FR-§11.3-004 | Without VOD, label the claim as \`timeline_supported\` and avoid claiming the exact wave state, player intent, or mechanical cause. |
| T-L1-UT-049 | L1 | UT | T1 | FR-§11.3-005 | Requirement acceptance: FR-§11.3-005 | Player stays on map with large unspent gold. |
| T-L1-UT-050 | L1 | UT | T1 | FR-§11.3-006 | Requirement acceptance: FR-§11.3-006 | Opponent completes item spike earlier. |
| T-L1-UT-051 | L1 | UT | T1 | FR-§11.3-007 | Requirement acceptance: FR-§11.3-007 | Next fight happens with item disadvantage. |
| T-L1-UT-052 | L1 | UT | T1 | FR-§11.3-008 | Requirement acceptance: FR-§11.3-008 | Player gets kill/tower/wave crash. |
| T-L1-UT-053 | L1 | UT | T1 | FR-§11.3-009 | Requirement acceptance: FR-§11.3-009 | No recall, objective move, plate, invade, or vision action follows. |
| T-L1-UT-054 | L1 | UT | T1 | FR-§11.3-010 | Requirement acceptance: FR-§11.3-010 | Wards placed too late. |
| T-L1-UT-055 | L1 | UT | T1 | FR-§11.3-011 | Requirement acceptance: FR-§11.3-011 | Player arrives after objective spawn. |
| T-L1-UT-056 | L1 | UT | T1 | FR-§11.3-012 | Requirement acceptance: FR-§11.3-012 | Player dies face-checking without teammate proximity. |
| T-L1-UT-057 | L1 | UT | T1 | FR-§11.3-013 | Requirement acceptance: FR-§11.3-013 | If vision events are incomplete or no VOD exists, frame the claim as setup timing rather than a visual face-check unless video confirms it. |
| T-L1-SEC-007 | L1 | SEC | T2/T3 | FR-§11.3-014 | Requirement acceptance: FR-§11.3-014 | Player delays a key component needed for lane or teamfights. |
| T-L1-UX-014 | L1 | UX | T1 | FR-§11.3-015 | Requirement acceptance: FR-§11.3-015 | Player buys damage when survivability or utility was required. |
| T-L1-UT-058 | L1 | UT | T1 | FR-§11.3-016 | Requirement acceptance: FR-§11.3-016 | Player skips anti-heal, penetration, armor, magic resistance, or cleanse/QSS-style tech when the enemy composition strongly demands it. |
| T-L1-UT-059 | L1 | UT | T1 | FR-§11.3-017 | Requirement acceptance: FR-§11.3-017 | Player completes an item after the fight where the spike mattered. |
| T-L1-SEC-008 | L1 | SEC | T2/T3 | FR-§11.3-018 | Requirement acceptance: FR-§11.3-018 | Keystone does not match lane trade pattern or teamfight role. |
| T-L1-UT-060 | L1 | UT | T1 | FR-§11.3-019 | Requirement acceptance: FR-§11.3-019 | Secondary tree does not support the champion's needed sustain, scaling, all-in, poke, or utility pattern. |
| T-L1-UT-061 | L1 | UT | T1 | FR-§11.3-020 | Requirement acceptance: FR-§11.3-020 | Stat shards are poorly matched into lane opponent or damage profile. |
| T-L1-UT-062 | L1 | UT | T1 | FR-§11.3-021 | Requirement acceptance: FR-§11.3-021 | Jungler paths toward a lane with no setup while the actual win condition is on the opposite side. |
| T-L1-IT-005 | L1 | IT | T2/T3 | FR-§11.3-022 | Requirement acceptance: FR-§11.3-022 | Mid/support roams while their wave state makes the roam too expensive. |
| T-L1-UT-063 | L1 | UT | T1 | FR-§11.3-023 | Requirement acceptance: FR-§11.3-023 | Top/bot side pressure is ignored despite being the team's clearest route to winning. |
| T-L1-UX-015 | L1 | UX | T1 | FR-§11.3-024 | Requirement acceptance: FR-§11.3-024 | Require VOD/local-log support or multiple strong timeline signals before presenting this as a major finding. |
| T-L1-UT-064 | L1 | UT | T1 | FR-§11.3-025 | Requirement acceptance: FR-§11.3-025 | Player takes fights before their composition's power spike. |
| T-L1-UT-065 | L1 | UT | T1 | FR-§11.3-026 | Requirement acceptance: FR-§11.3-026 | Player groups when their champion should pressure side lane. |
| T-L1-UT-066 | L1 | UT | T1 | FR-§11.3-027 | Requirement acceptance: FR-§11.3-027 | Player side-lanes when their team needs them for the decisive objective fight. |
| T-L1-UT-067 | L1 | UT | T1 | FR-§11.3-028 | Requirement acceptance: FR-§11.3-028 | Player fails to protect the actual carry or overplays for the wrong member. |
| T-L0-UX-037 | L0 | UX | T1 | FR-§12.1-001 | Requirement acceptance: FR-§12.1-001 | Review a Game. |
| T-L0-UT-098 | L0 | UT | T1 | FR-§12.1-002 | Requirement acceptance: FR-§12.1-002 | Current Habit. |
| T-L0-SEC-024 | L0 | SEC | T2/T3 | FR-§12.1-003 | Requirement acceptance: FR-§12.1-003 | Settings / Privacy. |
| T-L0-UX-038 | L0 | UX | T1 | FR-§12.1-004 | Requirement acceptance: FR-§12.1-004 | Reviewed Games as a primary destination. |
| T-L0-SEC-025 | L0 | SEC | T2/T3 | FR-§12.1-005 | Requirement acceptance: FR-§12.1-005 | Billing / Credits unless monetized beta is active. |
| T-L0-UT-099 | L0 | UT | T1 | FR-§12.1-006 | Requirement acceptance: FR-§12.1-006 | Full Dashboard. |
| T-L0-UX-039 | L0 | UX | T1 | FR-§12.1-007 | Requirement acceptance: FR-§12.1-007 | Full VOD Review library. |
| T-L0-UT-100 | L0 | UT | T1 | FR-§12.1-008 | Requirement acceptance: FR-§12.1-008 | Standalone Coach Chat. |
| T-L0-UT-101 | L0 | UT | T1 | FR-§12.1-009 | Requirement acceptance: FR-§12.1-009 | Progress analytics. |
| T-L0-PERF-003 | L0 | PERF | T4 | FR-§12.1-010 | Requirement acceptance: FR-§12.1-010 | Optional native/local capture. |
| T-L2.5-UX-001 | L2.5 | UX | T1 | FR-§12.2-001 | Requirement acceptance: FR-§12.2-001 | Start Review. |
| T-L2.5-CC-001 | L2.5 | CC | T1 | FR-§12.2-002 | Requirement acceptance: FR-§12.2-002 | Link account through RSO when available or use clearly labeled manual Riot ID lookup preview. |
| T-L2.5-IT-001 | L2.5 | IT | T2/T3 | FR-§12.2-003 | Requirement acceptance: FR-§12.2-003 | Import the latest eligible ranked solo/duo match for the user's detected role by default. |
| T-L2.5-UX-002 | L2.5 | UX | T1 | FR-§12.2-004 | Requirement acceptance: FR-§12.2-004 | Let the system select the top decisive review window; the user may choose another only from a tiny candidate set. |
| T-L2.5-UT-001 | L2.5 | UT | T1 | FR-§12.2-005 | Requirement acceptance: FR-§12.2-005 | Generate a timeline Coach Card immediately. |
| T-L2.5-UT-002 | L2.5 | UT | T1 | FR-§12.2-006 | Requirement acceptance: FR-§12.2-006 | Show the data receipt and evidence limits on the Coach Card. |
| T-L2.5-UT-003 | L2.5 | UT | T1 | FR-§12.2-007 | Requirement acceptance: FR-§12.2-007 | Ask the user to commit the next-three-games habit and send them to Current Habit. |
| T-L2.5-IT-002 | L2.5 | IT | T2/T3 | FR-§12.2-008 | Requirement acceptance: FR-§12.2-008 | Ask for \`.rofl\` only when visual evidence would materially improve confidence; replay upload must not block habit commitment. |
| T-L2.5-UX-003 | L2.5 | UX | T1 | FR-§12.2-009 | Requirement acceptance: FR-§12.2-009 | If replay rendering succeeds, revise or enrich the Coach Card with clip-linked evidence; if it fails, preserve the timeline card, keep the habit, restore/release review units, and offer optional fallback video upload for the same selected-window scope. |
| T-L2.5-UX-004 | L2.5 | UX | T1 | FR-§12.2-010 | Requirement acceptance: FR-§12.2-010 | Required user decisions should be limited to account lookup/link, confirming or changing the selected eligible match/window, optional replay upload when evidence requires it, and habit commitment. |
| T-L2.5-UT-004 | L2.5 | UT | T1 | FR-§12.2-011 | Requirement acceptance: FR-§12.2-011 | Main role, current goal, coach tone, upgrade choices, and detailed report preferences are optional and must not block the first Coach Card. |
| T-L2.5-UX-005 | L2.5 | UX | T1 | FR-§12.2-012 | Requirement acceptance: FR-§12.2-012 | Start your first review. |
| T-L2.5-CC-002 | L2.5 | CC | T1 | FR-§12.2-013 | Requirement acceptance: FR-§12.2-013 | Connect Riot account when RSO is available, or use manual Riot ID lookup preview during prototype with clear unverified-account labeling. |
| T-L2.5-UX-006 | L2.5 | UX | T1 | FR-§12.2-014 | Requirement acceptance: FR-§12.2-014 | Show the product promise: "Play first. Review after. Leave with one habit for next game." |
| T-L2.5-CC-003 | L2.5 | CC | T1 | FR-§12.2-015 | Requirement acceptance: FR-§12.2-015 | Show a plain data disclosure: Free Coach Cards use Riot match and timeline data. They cannot confirm wave state, spacing, or exact positioning without compatible visual evidence, and they cannot judge camera movement or screen attention without player-POV evid |
| T-L2.5-IT-003 | L2.5 | IT | T2/T3 | FR-§12.2-016 | Requirement acceptance: FR-§12.2-016 | Import the latest eligible ranked matches. |
| T-L2.5-UT-005 | L2.5 | UT | T1 | FR-§12.2-017 | Requirement acceptance: FR-§12.2-017 | Show a compact match picker if multiple matches are available. |
| T-L2.5-IT-004 | L2.5 | IT | T2/T3 | FR-§12.2-018 | Requirement acceptance: FR-§12.2-018 | Default to the most recent ranked solo queue match with enough timeline data. |
| T-L2.5-CC-004 | L2.5 | CC | T1 | FR-§12.2-019 | Requirement acceptance: FR-§12.2-019 | Hide broad match history, profile browsing, and stat exploration until after the reviewed moment and habit are delivered. |
| T-L2.5-IT-005 | L2.5 | IT | T2/T3 | FR-§12.2-020 | Requirement acceptance: FR-§12.2-020 | If no eligible matches exist, show a realistic sample Coach Card, label it clearly as a sample, and let the user connect or import later. |
| T-L2.5-UT-006 | L2.5 | UT | T1 | FR-§12.2-021 | Requirement acceptance: FR-§12.2-021 | Main role, if not inferable. |
| T-L2.5-UT-007 | L2.5 | UT | T1 | FR-§12.2-022 | Requirement acceptance: FR-§12.2-022 | Current improvement goal, optional. |
| T-L2.5-UT-008 | L2.5 | UT | T1 | FR-§12.2-023 | Requirement acceptance: FR-§12.2-023 | Preferred coach tone, optional: direct, balanced, or encouraging. |
| T-L2.5-UX-007 | L2.5 | UX | T1 | FR-§12.2-024 | Requirement acceptance: FR-§12.2-024 | The review must still work without these preferences. |
| T-L2.5-UT-009 | L2.5 | UT | T1 | FR-§12.2-025 | Requirement acceptance: FR-§12.2-025 | Coach verdict. |
| T-L2.5-UT-010 | L2.5 | UT | T1 | FR-§12.2-026 | Requirement acceptance: FR-§12.2-026 | One top finding with evidence affordance and support label. |
| T-L2.5-UT-011 | L2.5 | UT | T1 | FR-§12.2-027 | Requirement acceptance: FR-§12.2-027 | One positive behavior to repeat. |
| T-L2.5-PERF-001 | L2.5 | PERF | T4 | FR-§12.2-028 | Requirement acceptance: FR-§12.2-028 | One next-game habit with cue, duration, and success metric. |
| T-L2.5-UX-008 | L2.5 | UX | T1 | FR-§12.2-029 | Requirement acceptance: FR-§12.2-029 | Compact data receipt showing what was reviewed and what was not seen. |
| T-L2.5-UT-012 | L2.5 | UT | T1 | FR-§12.2-030 | Requirement acceptance: FR-§12.2-030 | No chart, upgrade prompt, category tab, or secondary finding above the verdict-to-habit path. |
| T-L2.5-UX-009 | L2.5 | UX | T1 | FR-§12.2-031 | Requirement acceptance: FR-§12.2-031 | "What would improve this review" section: |
| T-L2.5-UX-010 | L2.5 | UX | T1 | FR-§12.2-032 | Requirement acceptance: FR-§12.2-032 | Core Habit Coach: habit continuity and more reviewed moments. |
| T-L2.5-UX-011 | L2.5 | UX | T1 | FR-§12.2-033 | Requirement acceptance: FR-§12.2-033 | VOD Review Pass: clip-confirmed reviewed moment. |
| T-L2.5-UT-013 | L2.5 | UT | T1 | FR-§12.2-034 | Requirement acceptance: FR-§12.2-034 | Pro: recurring VOD credits and timestamp-aware follow-up. |
| T-L2.5-PERF-002 | L2.5 | PERF | T4 | FR-§12.2-035 | Requirement acceptance: FR-§12.2-035 | Future native/local capture, once that later layer exists: local logs and auto-capture. |
| T-L2.5-UX-012 | L2.5 | UX | T1 | FR-§12.2-036 | Requirement acceptance: FR-§12.2-036 | End onboarding by asking whether the user wants to practice the recommended habit for the next 3 ranked games. |
| T-L2.5-UX-013 | L2.5 | UX | T1 | FR-§12.2-037 | Requirement acceptance: FR-§12.2-037 | The CTA should take the user to Current Habit, where the habit becomes the main object on the page. |
| T-L4-UT-076 | L4 | UT | T1 | FR-§12.3-001 | Requirement acceptance: FR-§12.3-001 | Fast answer: "What should I work on next?" |
| T-L4-UX-006 | L4 | UX | T1 | FR-§12.3-002 | Requirement acceptance: FR-§12.3-002 | The MVP home should be the Current Habit page. A broader analytics dashboard can come later. |
| T-L4-UX-007 | L4 | UX | T1 | FR-§12.3-003 | Requirement acceptance: FR-§12.3-003 | In Layer 2.5, this page can show the report-embedded primary habit and last reviewed moment. Persistent habit attempts, pattern memory, and success trends become real in Layer 4. |
| T-L4-UT-077 | L4 | UT | T1 | FR-§12.3-004 | Requirement acceptance: FR-§12.3-004 | Current focus habit. |
| T-L4-UT-078 | L4 | UT | T1 | FR-§12.3-005 | Requirement acceptance: FR-§12.3-005 | Why this habit was chosen. |
| T-L4-UT-079 | L4 | UT | T1 | FR-§12.3-006 | Requirement acceptance: FR-§12.3-006 | Cue, action, and success metric for the next ranked game. |
| T-L4-UT-080 | L4 | UT | T1 | FR-§12.3-007 | Requirement acceptance: FR-§12.3-007 | Attempt slots for the next three ranked games once Layer 4 exists. |
| T-L4-UT-081 | L4 | UT | T1 | FR-§12.3-008 | Requirement acceptance: FR-§12.3-008 | Evidence count for the habit across recent games once Layer 4 exists. |
| T-L4-UX-008 | L4 | UX | T1 | FR-§12.3-009 | Requirement acceptance: FR-§12.3-009 | Last reviewed Coach Card. |
| T-L4-UT-082 | L4 | UT | T1 | FR-§12.3-010 | Requirement acceptance: FR-§12.3-010 | Habit attempts across the next three ranked games once Layer 4 exists. |
| T-L4-UX-009 | L4 | UX | T1 | FR-§12.3-011 | Requirement acceptance: FR-§12.3-011 | Last reviewed moment. |
| T-L4-UX-010 | L4 | UX | T1 | FR-§12.3-012 | Requirement acceptance: FR-§12.3-012 | Operational VOD review queue if replay rendering is active. |
| T-L4-UX-011 | L4 | UX | T1 | FR-§12.3-013 | Requirement acceptance: FR-§12.3-013 | Secondary card: Last match review. |
| T-L4-UT-083 | L4 | UT | T1 | FR-§12.3-014 | Requirement acceptance: FR-§12.3-014 | Coach verdict. |
| T-L4-UT-084 | L4 | UT | T1 | FR-§12.3-015 | Requirement acceptance: FR-§12.3-015 | Whether the match reinforced the current habit. |
| T-L4-UT-085 | L4 | UT | T1 | FR-§12.3-016 | Requirement acceptance: FR-§12.3-016 | One positive behavior. |
| T-L4-UT-086 | L4 | UT | T1 | FR-§12.3-017 | Requirement acceptance: FR-§12.3-017 | Link to Coach Card or report. |
| T-L4-UT-087 | L4 | UT | T1 | FR-§12.3-018 | Requirement acceptance: FR-§12.3-018 | Secondary card: Pattern memory. |
| T-L4-UT-088 | L4 | UT | T1 | FR-§12.3-019 | Requirement acceptance: FR-§12.3-019 | Active focus. |
| T-L4-UT-089 | L4 | UT | T1 | FR-§12.3-020 | Requirement acceptance: FR-§12.3-020 | Improving pattern. |
| T-L4-UT-090 | L4 | UT | T1 | FR-§12.3-021 | Requirement acceptance: FR-§12.3-021 | Recurring strength. |
| T-L4-UX-012 | L4 | UX | T1 | FR-§12.3-022 | Requirement acceptance: FR-§12.3-022 | Review queue: |
| T-L4-UT-091 | L4 | UT | T1 | FR-§12.3-023 | Requirement acceptance: FR-§12.3-023 | Coach Cards ready. |
| T-L4-IT-005 | L4 | IT | T2/T3 | FR-§12.3-024 | Requirement acceptance: FR-§12.3-024 | VOD jobs processing. |
| T-L4-IT-006 | L4 | IT | T2/T3 | FR-§12.3-025 | Requirement acceptance: FR-§12.3-025 | Uploads waiting. |
| T-L4-IT-007 | L4 | IT | T2/T3 | FR-§12.3-026 | Requirement acceptance: FR-§12.3-026 | Future native/local logs waiting to sync after that layer exists. |
| T-L4-UT-092 | L4 | UT | T1 | FR-§12.3-027 | Requirement acceptance: FR-§12.3-027 | Detail area: |
| T-L4-UT-093 | L4 | UT | T1 | FR-§12.3-028 | Requirement acceptance: FR-§12.3-028 | Compact habit success trend. |
| T-L4-UX-013 | L4 | UX | T1 | FR-§12.3-029 | Requirement acceptance: FR-§12.3-029 | Mistake trend, positive trend, and role/champion filters after the reviewed-moment loop proves useful. |
| T-L4-UX-014 | L4 | UX | T1 | FR-§12.3-030 | Requirement acceptance: FR-§12.3-030 | Mistake trend chart, positive trend chart, and broader progress analytics should wait until the reviewed-moment loop is working. |
| T-L4-UX-015 | L4 | UX | T1 | FR-§12.3-031 | Requirement acceptance: FR-§12.3-031 | The current focus habit should dominate the page. |
| T-L4-UT-094 | L4 | UT | T1 | FR-§12.3-032 | Requirement acceptance: FR-§12.3-032 | Charts should support the habit story, not compete with it. |
| T-L4-UX-016 | L4 | UX | T1 | FR-§12.3-033 | Requirement acceptance: FR-§12.3-033 | Review queue status should be operational, useful, and visually secondary. |
| T-L0-UT-102 | L0 | UT | T1 | FR-§12.4-001 | Requirement acceptance: FR-§12.4-001 | Coach verdict. |
| T-L0-UT-103 | L0 | UT | T1 | FR-§12.4-002 | Requirement acceptance: FR-§12.4-002 | Next-three-games habit. |
| T-L0-UX-040 | L0 | UX | T1 | FR-§12.4-003 | Requirement acceptance: FR-§12.4-003 | Reviewed moment timestamp/window. |
| T-L0-UT-104 | L0 | UT | T1 | FR-§12.4-004 | Requirement acceptance: FR-§12.4-004 | Data receipt showing what evidence was used and what was missing. |
| T-L0-UT-105 | L0 | UT | T1 | FR-§12.4-005 | Requirement acceptance: FR-§12.4-005 | Evidence label and confidence. |
| T-L0-UT-106 | L0 | UT | T1 | FR-§12.4-006 | Requirement acceptance: FR-§12.4-006 | What happened. |
| T-L0-UT-107 | L0 | UT | T1 | FR-§12.4-007 | Requirement acceptance: FR-§12.4-007 | Why it mattered. |
| T-L0-UT-108 | L0 | UT | T1 | FR-§12.4-008 | Requirement acceptance: FR-§12.4-008 | Better play. |
| T-L0-UT-109 | L0 | UT | T1 | FR-§12.4-009 | Requirement acceptance: FR-§12.4-009 | Positive behavior to repeat. |
| T-L0-UT-110 | L0 | UT | T1 | FR-§12.4-010 | Requirement acceptance: FR-§12.4-010 | Evidence drawer. |
| T-L0-IT-029 | L0 | IT | T2/T3 | FR-§12.4-011 | Requirement acceptance: FR-§12.4-011 | Win condition and role job. |
| T-L0-UT-111 | L0 | UT | T1 | FR-§12.4-012 | Requirement acceptance: FR-§12.4-012 | Practice plan. |
| T-L0-UX-041 | L0 | UX | T1 | FR-§12.4-013 | Requirement acceptance: FR-§12.4-013 | Optional detail drawers for CS, build, runes, matchup, win condition, category breakdown, and timeline where they directly support the verdict. |
| T-L0-UT-112 | L0 | UT | T1 | FR-§12.4-014 | Requirement acceptance: FR-§12.4-014 | More findings as a secondary shelf for paid/deeper reports. |
| T-L0-UT-113 | L0 | UT | T1 | FR-§12.4-015 | Requirement acceptance: FR-§12.4-015 | Coach Cards and reports must be readable, not noisy dashboards full of disconnected charts. |
| T-L0-UX-042 | L0 | UX | T1 | FR-§12.4-016 | Requirement acceptance: FR-§12.4-016 | The page should read like a coach's notebook: verdict, evidence, clips, better play, habit. |
| T-L0-UT-114 | L0 | UT | T1 | FR-§12.4-017 | Requirement acceptance: FR-§12.4-017 | The Coach Card must be readable in under one minute. |
| T-L0-SEC-026 | L0 | SEC | T2/T3 | FR-§12.4-018 | Requirement acceptance: FR-§12.4-018 | A full report should pass the 90-second tilted-user test: verdict, one key mistake, one positive, and one habit should be understandable without opening dense charts. |
| T-L0-UX-043 | L0 | UX | T1 | FR-§12.4-019 | Requirement acceptance: FR-§12.4-019 | The next-game habit must be visible before optional details, charts, filters, or expanded evidence. |
| T-L0-UX-044 | L0 | UX | T1 | FR-§12.4-020 | Requirement acceptance: FR-§12.4-020 | Above the fold, the page may show only: coach verdict, next-three-games habit, reviewed moment, why it mattered, better play, positive behavior, support label, evidence affordance, and limitations. |
| T-L0-UX-045 | L0 | UX | T1 | FR-§12.4-021 | Requirement acceptance: FR-§12.4-021 | Charts, category tabs, build/rune shelves, matchup detail, upgrade prompts, and secondary findings must appear below this path. |
| T-L0-UT-115 | L0 | UT | T1 | FR-§12.4-022 | Requirement acceptance: FR-§12.4-022 | A Coach Card fails UX quality if the user cannot identify the one next-game cue without opening any drawer or scanning any chart. |
| T-L0-IT-030 | L0 | IT | T2/T3 | FR-§12.4-023 | Requirement acceptance: FR-§12.4-023 | The user should remember one action before queueing the next game. |
| T-L0-UT-116 | L0 | UT | T1 | FR-§12.4-024 | Requirement acceptance: FR-§12.4-024 | Each major claim should have an evidence affordance the user can open. |
| T-L0-UX-046 | L0 | UX | T1 | FR-§12.4-025 | Requirement acceptance: FR-§12.4-025 | If the report is limited by missing VOD/local data, the page should say so plainly. |
| T-L0-UT-117 | L0 | UT | T1 | FR-§12.4-026 | Requirement acceptance: FR-§12.4-026 | Category tabs and filters should not be the main reading path. |
| T-L0-UT-118 | L0 | UT | T1 | FR-§12.4-027 | Requirement acceptance: FR-§12.4-027 | Finding cards should include what happened, why it mattered, better play, evidence, support label, and practice cue. |
| T-L0-CC-020 | L0 | CC | T1 | FR-§12.4-028 | Requirement acceptance: FR-§12.4-028 | Shared/exported reports must include support labels, confidence/limits, Riot disclaimer, privacy notice, and third-party anonymization by default. |
| T-L3A-IT-015 | L3A | IT | T2/T3 | FR-§12.5-001 | Requirement acceptance: FR-§12.5-001 | Upload/dropzone. |
| T-L3A-UT-057 | L3A | UT | T1 | FR-§12.5-002 | Requirement acceptance: FR-§12.5-002 | Match selection. |
| T-L3A-UX-020 | L3A | UX | T1 | FR-§12.5-003 | Requirement acceptance: FR-§12.5-003 | Review scope selection: |
| T-L3A-UX-021 | L3A | UX | T1 | FR-§12.5-004 | Requirement acceptance: FR-§12.5-004 | Selected-moment review for the first VOD/replay beta. |
| T-L3A-UX-022 | L3A | UX | T1 | FR-§12.5-005 | Requirement acceptance: FR-§12.5-005 | Role-phase review only after selected-moment review is trusted. |
| T-L3A-UT-058 | L3A | UT | T1 | FR-§12.5-006 | Requirement acceptance: FR-§12.5-006 | Full-game VOD notebook only after Layer 9 begins. |
| T-L3A-UX-023 | L3A | UX | T1 | FR-§12.5-007 | Requirement acceptance: FR-§12.5-007 | Credit cost preview only when monetized beta or review-unit accounting is active. |
| T-L3A-IT-016 | L3A | IT | T2/T3 | FR-§12.5-008 | Requirement acceptance: FR-§12.5-008 | Job status with clear stages: |
| T-L3A-IT-017 | L3A | IT | T2/T3 | FR-§12.5-009 | Requirement acceptance: FR-§12.5-009 | Waiting for upload. |
| T-L3A-IT-018 | L3A | IT | T2/T3 | FR-§12.5-010 | Requirement acceptance: FR-§12.5-010 | Uploading. |
| T-L3A-UT-059 | L3A | UT | T1 | FR-§12.5-011 | Requirement acceptance: FR-§12.5-011 | Checking replay. |
| T-L3A-IT-019 | L3A | IT | T2/T3 | FR-§12.5-012 | Requirement acceptance: FR-§12.5-012 | Waiting for compatible renderer. |
| T-L3A-IT-020 | L3A | IT | T2/T3 | FR-§12.5-013 | Requirement acceptance: FR-§12.5-013 | Rendering selected moment. |
| T-L3A-IT-021 | L3A | IT | T2/T3 | FR-§12.5-014 | Requirement acceptance: FR-§12.5-014 | Checking rendered clip. |
| T-L3A-UT-060 | L3A | UT | T1 | FR-§12.5-015 | Requirement acceptance: FR-§12.5-015 | Validating video. |
| T-L3A-IT-022 | L3A | IT | T2/T3 | FR-§12.5-016 | Requirement acceptance: FR-§12.5-016 | Queued. |
| T-L3A-UT-061 | L3A | UT | T1 | FR-§12.5-017 | Requirement acceptance: FR-§12.5-017 | Aligning with match timeline. |
| T-L3A-UX-024 | L3A | UX | T1 | FR-§12.5-018 | Requirement acceptance: FR-§12.5-018 | Selecting review windows. |
| T-L3A-UT-062 | L3A | UT | T1 | FR-§12.5-019 | Requirement acceptance: FR-§12.5-019 | Analyzing clips. |
| T-L3A-UT-063 | L3A | UT | T1 | FR-§12.5-020 | Requirement acceptance: FR-§12.5-020 | Composing coach notebook. |
| T-L3A-UT-064 | L3A | UT | T1 | FR-§12.5-021 | Requirement acceptance: FR-§12.5-021 | Quality check. |
| T-L3A-UT-065 | L3A | UT | T1 | FR-§12.5-022 | Requirement acceptance: FR-§12.5-022 | Ready. |
| T-L3A-CT-002 | L3A | CT | T2/T3 | FR-§12.5-023 | Requirement acceptance: FR-§12.5-023 | Limited result. |
| T-L3A-UT-066 | L3A | UT | T1 | FR-§12.5-024 | Requirement acceptance: FR-§12.5-024 | Failed/refunded. |
| T-L3A-UT-067 | L3A | UT | T1 | FR-§12.5-025 | Requirement acceptance: FR-§12.5-025 | Video player with timeline markers. |
| T-L3A-UT-068 | L3A | UT | T1 | FR-§12.5-026 | Requirement acceptance: FR-§12.5-026 | Prioritized timestamped findings. |
| T-L3A-UT-069 | L3A | UT | T1 | FR-§12.5-027 | Requirement acceptance: FR-§12.5-027 | Evidence-backed major mistakes. |
| T-L3A-UT-070 | L3A | UT | T1 | FR-§12.5-028 | Requirement acceptance: FR-§12.5-028 | Positive plays worth repeating. |
| T-L3A-UT-071 | L3A | UT | T1 | FR-§12.5-029 | Requirement acceptance: FR-§12.5-029 | Better-play alternatives. |
| T-L3A-UT-072 | L3A | UT | T1 | FR-§12.5-030 | Requirement acceptance: FR-§12.5-030 | One-habit practice plan. |
| T-L3A-UT-073 | L3A | UT | T1 | FR-§12.5-031 | Requirement acceptance: FR-§12.5-031 | Category/severity/source filters as secondary controls. |
| T-L3A-SEC-011 | L3A | SEC | T2/T3 | FR-§12.5-032 | Requirement acceptance: FR-§12.5-032 | Retention setting and delete controls. |
| T-L3A-UT-074 | L3A | UT | T1 | FR-§12.5-033 | Requirement acceptance: FR-§12.5-033 | Category/severity/source filters only after there are multiple findings or windows worth filtering. |
| T-L3A-SEC-012 | L3A | SEC | T2/T3 | FR-§12.5-034 | Requirement acceptance: FR-§12.5-034 | Export button after export/privacy surfaces are ready. |
| T-L3A-SEC-013 | L3A | SEC | T2/T3 | FR-§12.5-035 | Requirement acceptance: FR-§12.5-035 | Share controls only after redacted-by-default export and revocable links are implemented. |
| T-L3A-UX-025 | L3A | UX | T1 | FR-§12.5-036 | Requirement acceptance: FR-§12.5-036 | The first VOD page must center one selected review window and one Coach Card enrichment path. |
| T-L3A-UX-026 | L3A | UX | T1 | FR-§12.5-037 | Requirement acceptance: FR-§12.5-037 | Optional native/local capture status must not appear on this page until the native/local capture layer exists, and even then it is operational status only. |
| T-L3A-SEC-014 | L3A | SEC | T2/T3 | FR-§12.5-038 | Requirement acceptance: FR-§12.5-038 | Full-game, multi-window, clip-library, export polish, and broad filter controls are secondary or deferred surfaces. |
| T-L3A-UT-075 | L3A | UT | T1 | FR-§12.5-039 | Requirement acceptance: FR-§12.5-039 | Clicking a finding jumps the video to the timestamp. |
| T-L3A-UT-076 | L3A | UT | T1 | FR-§12.5-040 | Requirement acceptance: FR-§12.5-040 | Clicking evidence opens the exact clip, timeline event, or local-log summary behind the claim. |
| T-L3A-UX-027 | L3A | UX | T1 | FR-§12.5-041 | Requirement acceptance: FR-§12.5-041 | Timeline markers should distinguish mistake, positive, objective, teamfight, lane, recall, and vision categories. |
| T-L3A-UX-028 | L3A | UX | T1 | FR-§12.5-042 | Requirement acceptance: FR-§12.5-042 | Next/previous finding controls should let the user review the VOD like a film session. |
| T-L3A-UT-077 | L3A | UT | T1 | FR-§12.5-043 | Requirement acceptance: FR-§12.5-043 | Each VOD-sourced finding should expose whether its claims are \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, or \`limited_data\`. |
| T-L3A-IT-023 | L3A | IT | T2/T3 | FR-§12.5-044 | Requirement acceptance: FR-§12.5-044 | Failed VOD jobs should not consume credits. |
| T-L3A-SEC-015 | L3A | SEC | T2/T3 | FR-§12.5-045 | Requirement acceptance: FR-§12.5-045 | Export should include clip-linked findings, not only text. |
| T-L4-UT-095 | L4 | UT | T1 | FR-§12.6-001 | Requirement acceptance: FR-§12.6-001 | Active habit: |
| T-L4-UT-096 | L4 | UT | T1 | FR-§12.6-002 | Requirement acceptance: FR-§12.6-002 | Current cue. |
| T-L4-UT-097 | L4 | UT | T1 | FR-§12.6-003 | Requirement acceptance: FR-§12.6-003 | Success metric. |
| T-L4-UT-098 | L4 | UT | T1 | FR-§12.6-004 | Requirement acceptance: FR-§12.6-004 | Recent evidence. |
| T-L4-UT-099 | L4 | UT | T1 | FR-§12.6-005 | Requirement acceptance: FR-§12.6-005 | Habit history: |
| T-L4-UT-100 | L4 | UT | T1 | FR-§12.6-006 | Requirement acceptance: FR-§12.6-006 | Completed. |
| T-L4-UT-101 | L4 | UT | T1 | FR-§12.6-007 | Requirement acceptance: FR-§12.6-007 | Improved. |
| T-L4-UT-102 | L4 | UT | T1 | FR-§12.6-008 | Requirement acceptance: FR-§12.6-008 | Regressed. |
| T-L4-UT-103 | L4 | UT | T1 | FR-§12.6-009 | Requirement acceptance: FR-§12.6-009 | Paused. |
| T-L4-UT-104 | L4 | UT | T1 | FR-§12.6-010 | Requirement acceptance: FR-§12.6-010 | Recurring mistake memory: |
| T-L4-UT-105 | L4 | UT | T1 | FR-§12.6-011 | Requirement acceptance: FR-§12.6-011 | Pattern cards with evidence and trend. |
| T-L4-UT-106 | L4 | UT | T1 | FR-§12.6-012 | Requirement acceptance: FR-§12.6-012 | Recurring strengths: |
| T-L4-UT-107 | L4 | UT | T1 | FR-§12.6-013 | Requirement acceptance: FR-§12.6-013 | Positive patterns worth repeating. |
| T-L4-UT-108 | L4 | UT | T1 | FR-§12.6-014 | Requirement acceptance: FR-§12.6-014 | Role/champion detail: |
| T-L4-UX-017 | L4 | UX | T1 | FR-§12.6-015 | Requirement acceptance: FR-§12.6-015 | Expandable, not the first screen. |
| T-L4-UT-109 | L4 | UT | T1 | FR-§12.6-016 | Requirement acceptance: FR-§12.6-016 | Weekly coach note: |
| T-L4-UT-110 | L4 | UT | T1 | FR-§12.6-017 | Requirement acceptance: FR-§12.6-017 | Short summary of what changed this week. |
| T-L4-UT-111 | L4 | UT | T1 | FR-§12.6-018 | Requirement acceptance: FR-§12.6-018 | Progress should feel like a habit ledger, not a metrics dump. |
| T-L4-UT-112 | L4 | UT | T1 | FR-§12.6-019 | Requirement acceptance: FR-§12.6-019 | Every active weakness should be paired with at least one strength. |
| T-L4-UT-113 | L4 | UT | T1 | FR-§12.6-020 | Requirement acceptance: FR-§12.6-020 | Celebrate avoided mistakes and clean games against the current habit, not only wins. |
| T-L4-UT-114 | L4 | UT | T1 | FR-§12.6-021 | Requirement acceptance: FR-§12.6-021 | Avoid shame language. |
| T-L6-UX-017 | L6 | UX | T1 | FR-§12.7-001 | Requirement acceptance: FR-§12.7-001 | Let eligible users ask follow-up questions about games and moments the system has already reviewed. |
| T-L6-UX-018 | L6 | UX | T1 | FR-§12.7-002 | Requirement acceptance: FR-§12.7-002 | The MVP should begin with scoped reviewed-moment follow-up before a full chat page. |
| T-L6-UT-035 | L6 | UT | T1 | FR-§12.7-003 | Requirement acceptance: FR-§12.7-003 | Coach Chat is not a generic League chatbot. |
| T-L6-UX-019 | L6 | UX | T1 | FR-§12.7-004 | Requirement acceptance: FR-§12.7-004 | The user must select reviewed evidence before the chat input becomes the primary action. |
| T-L6-UT-036 | L6 | UT | T1 | FR-§12.7-005 | Requirement acceptance: FR-§12.7-005 | Chat should be easiest to enter from a report, finding, VOD timestamp, current habit, or progress pattern. |
| T-L6-UT-037 | L6 | UT | T1 | FR-§12.7-006 | Requirement acceptance: FR-§12.7-006 | Start from a match report: "Ask about this game". |
| T-L6-UT-038 | L6 | UT | T1 | FR-§12.7-007 | Requirement acceptance: FR-§12.7-007 | Start from a finding: "Ask why this mattered". |
| T-L6-UT-039 | L6 | UT | T1 | FR-§12.7-008 | Requirement acceptance: FR-§12.7-008 | Start from a VOD-sourced finding: "Ask about this timestamp". |
| T-L6-UT-040 | L6 | UT | T1 | FR-§12.7-009 | Requirement acceptance: FR-§12.7-009 | Start from a Coach Card: "Ask about this moment". |
| T-L6-UT-041 | L6 | UT | T1 | FR-§12.7-010 | Requirement acceptance: FR-§12.7-010 | Start from the current habit: "How do I practice this next game?" |
| T-L6-UT-042 | L6 | UT | T1 | FR-§12.7-011 | Requirement acceptance: FR-§12.7-011 | Start from Progress: "Compare this pattern across recent games." |
| T-L6-UX-020 | L6 | UX | T1 | FR-§12.7-012 | Requirement acceptance: FR-§12.7-012 | Start from the chat page and select one match, several matches, or all reviewed games. |
| T-L6-UT-043 | L6 | UT | T1 | FR-§12.7-013 | Requirement acceptance: FR-§12.7-013 | Ask longitudinal questions across champion, role, or time period. |
| T-L6-UX-021 | L6 | UX | T1 | FR-§12.7-014 | Requirement acceptance: FR-§12.7-014 | Scope selector: one reviewed match, one VOD review, selected matches, champion, role, current focus habit, or all reviewed games. |
| T-L6-UX-022 | L6 | UX | T1 | FR-§12.7-015 | Requirement acceptance: FR-§12.7-015 | Empty state: "Choose reviewed evidence first. This coach answers from your reports, VOD-sourced findings, local logs, and saved patterns." |
| T-L6-UT-044 | L6 | UT | T1 | FR-§12.7-016 | Requirement acceptance: FR-§12.7-016 | Evidence drawer showing cited findings, timestamps, clips, and report sections. |
| T-L6-UT-045 | L6 | UT | T1 | FR-§12.7-017 | Requirement acceptance: FR-§12.7-017 | Suggested prompts based on the selected game. |
| T-L6-UT-046 | L6 | UT | T1 | FR-§12.7-018 | Requirement acceptance: FR-§12.7-018 | Clear warning when the answer is based only on stats/timeline and not VOD. |
| T-L6-UT-047 | L6 | UT | T1 | FR-§12.7-019 | Requirement acceptance: FR-§12.7-019 | Upgrade gating for users without chat access. |
| T-L6-UX-023 | L6 | UX | T1 | FR-§12.7-020 | Requirement acceptance: FR-§12.7-020 | Generic League questions should be redirected toward reviewed evidence rather than answered as broad advice. |
| T-L6-UT-048 | L6 | UT | T1 | FR-§12.7-021 | Requirement acceptance: FR-§12.7-021 | Each answer should include direct answer, evidence used, limits, and next-game habit where relevant. |
| T-L6-CC-007 | L6 | CC | T1 | FR-§12.7-022 | Requirement acceptance: FR-§12.7-022 | Active-match lockout if League is detected as running in a match. |
| T-L6-UT-049 | L6 | UT | T1 | FR-§12.7-023 | Requirement acceptance: FR-§12.7-023 | Source-scope banner showing whether the answer is based on VOD, timeline, local logs, stats, or knowledge. |
| T-L6-IT-001 | L6 | IT | T2/T3 | FR-§12.7-024 | Requirement acceptance: FR-§12.7-024 | Refusal state for unsupported hidden-information questions. |
| T-L6-SEC-007 | L6 | SEC | T2/T3 | FR-§12.7-025 | Requirement acceptance: FR-§12.7-025 | Thread deletion and export controls. |
| T-L6-UT-050 | L6 | UT | T1 | FR-§12.7-026 | Requirement acceptance: FR-§12.7-026 | "What was the biggest reason I lost this game?" |
| T-L6-UT-051 | L6 | UT | T1 | FR-§12.7-027 | Requirement acceptance: FR-§12.7-027 | "Was this death mechanical or decision-based?" |
| T-L6-UT-052 | L6 | UT | T1 | FR-§12.7-028 | Requirement acceptance: FR-§12.7-028 | "What did I do well this match?" |
| T-L6-UT-053 | L6 | UT | T1 | FR-§12.7-029 | Requirement acceptance: FR-§12.7-029 | "What is one habit I should focus on next game?" |
| T-L6-UT-054 | L6 | UT | T1 | FR-§12.7-030 | Requirement acceptance: FR-§12.7-030 | "Show me patterns across my last five ranked games." |
| T-CC-SEC-013 | CC | SEC | T2/T3 | FR-§12.8-001 | Requirement acceptance: FR-§12.8-001 | Account linking screen showing data accessed, purpose, storage, unlinking, deletion, RSO/manual preview status, and whether match/VOD/chat data becomes coaching memory. |
| T-CC-CC-013 | CC | CC | T1 | FR-§12.8-002 | Requirement acceptance: FR-§12.8-002 | Riot disclaimer surface in footer, account linking, reports/exports, optional native app About/settings if built, shared report pages, and billing/onboarding where relevant. |
| T-CC-CC-014 | CC | CC | T1 | FR-§12.8-003 | Requirement acceptance: FR-§12.8-003 | Privacy/Data settings with export data, delete account, unlink Riot account, delete VODs, delete reports, delete chat, delete local logs, delete clips, revoke share links, reset mistake memory, and view consent history. |
| T-CC-SEC-014 | CC | SEC | T2/T3 | FR-§12.8-004 | Requirement acceptance: FR-§12.8-004 | Deletion UI that explains source-specific consequences. Deleting a VOD removes playable video, generated clips, VOD-sourced evidence, VOD-sourced chat retrieval, VOD-sourced memory occurrences, and public share links. Reports may remain only after affected cla |
| T-CC-SEC-015 | CC | SEC | T2/T3 | FR-§12.8-005 | Requirement acceptance: FR-§12.8-005 | Deletion status UI that distinguishes immediate retrieval/share disablement from async hard deletion, object-storage cleanup, vector cleanup, model-artifact redaction, report revision, and memory recalculation. |
| T-CC-SEC-016 | CC | SEC | T2/T3 | FR-§12.8-006 | Requirement acceptance: FR-§12.8-006 | Replay/VOD processing consent modal explaining \`.rofl\` rendering, video processing, third-party exposure, retention, generated clips, audio, model providers, and deletion. |
| T-CC-CC-015 | CC | CC | T1 | FR-§12.8-007 | Requirement acceptance: FR-§12.8-007 | Native first-run consent explaining local logging, capture/recording, local storage, upload timing, no live advice, pause controls, and local data deletion if optional native capture is built. |
| T-CC-SEC-017 | CC | SEC | T2/T3 | FR-§12.8-008 | Requirement acceptance: FR-§12.8-008 | Share confirmation explaining names/chat/voice exposure and offering redacted export. |
| T-CC-UT-016 | CC | UT | T1 | FR-§12.8-009 | Requirement acceptance: FR-§12.8-009 | Chat scope banner showing selected match/history scope and source limits. |
| T-CC-SEC-018 | CC | SEC | T2/T3 | FR-§12.8-010 | Requirement acceptance: FR-§12.8-010 | Billing checkout showing price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights. |
| T-CC-CC-016 | CC | CC | T1 | FR-§12.8-011 | Requirement acceptance: FR-§12.8-011 | Terms/acceptable use prohibiting live assistance misuse, harassment through shared clips, scraping, impersonation, and API bypass. |
| T-CC-SEC-019 | CC | SEC | T2/T3 | FR-§12.8-012 | Requirement acceptance: FR-§12.8-012 | Subprocessor/model disclosure listing storage, video processing, AI providers, billing, auth, analytics, and support processors. |
| T-L3B-UX-010 | L3B | UX | T1 | FR-§13.0-001 | Requirement acceptance: FR-§13.0-001 | \`.rofl\` replay rendering is available from the web app for the supported Layer 3 canary scope as soon as VOD-backed reviewed moments ship. |
| T-L3B-IT-009 | L3B | IT | T2/T3 | FR-§13.0-002 | Requirement acceptance: FR-§13.0-002 | The user uploads/selects the \`.rofl\`; backend render workers produce WebM/MP4 clips. |
| T-L3B-CT-006 | L3B | CT | T2/T3 | FR-§13.0-003 | Requirement acceptance: FR-§13.0-003 | No desktop install, local helper, manual recording, manual trimming, or codec conversion is required for the normal flow. |
| T-L3B-PERF-007 | L3B | PERF | T4 | FR-§13.0-004 | Requirement acceptance: FR-§13.0-004 | Optional native/local capture is deferred and should not appear as a primary daily destination until its own entry criteria are met. |
| T-L3B-UX-011 | L3B | UX | T1 | FR-§13.1-001 | Requirement acceptance: FR-§13.1-001 | Review setup: match, target player/role, review scope, replay upload/dropzone, fallback video upload. |
| T-L3B-IT-010 | L3B | IT | T2/T3 | FR-§13.1-002 | Requirement acceptance: FR-§13.1-002 | Replay render status: replay uploaded, metadata extracted, render queued, rendering selected windows, rendered clip ready, analysis running. |
| T-L3B-PERF-008 | L3B | PERF | T4 | FR-§13.1-003 | Requirement acceptance: FR-§13.1-003 | Failure state: unsupported patch, invalid replay, capacity unavailable, Replay API unavailable, render failed, low alignment confidence, fallback upload available. |
| T-L3B-SEC-002 | L3B | SEC | T2/T3 | FR-§13.1-004 | Requirement acceptance: FR-§13.1-004 | Evidence preview: rendered clip thumbnails, selected timestamps, support labels, privacy controls. |
| T-L3B-SEC-003 | L3B | SEC | T2/T3 | FR-§13.1-005 | Requirement acceptance: FR-§13.1-005 | Settings: retention, audio processing for fallback videos, deletion, share/export controls. |
| T-L3B-UT-006 | L3B | UT | T1 | FR-§13.2-001 | Requirement acceptance: FR-§13.2-001 | Current patch only; no old-patch archive promise until patch rollover is proven. |
| T-L3B-IT-011 | L3B | IT | T2/T3 | FR-§13.2-002 | Requirement acceptance: FR-§13.2-002 | One platform/region or one render environment family first. |
| T-L3B-IT-012 | L3B | IT | T2/T3 | FR-§13.2-003 | Requirement acceptance: FR-§13.2-003 | One target participant per job. |
| T-L3B-UX-012 | L3B | UX | T1 | FR-§13.2-004 | Requirement acceptance: FR-§13.2-004 | One selected review window per job. |
| T-L3B-UT-007 | L3B | UT | T1 | FR-§13.2-005 | Requirement acceptance: FR-§13.2-005 | Explicitly compatible patches/client environments only. |
| T-L3B-PERF-009 | L3B | PERF | T4 | FR-§13.2-006 | Requirement acceptance: FR-§13.2-006 | Narrow maximum window length, such as 45-75 seconds, until cost and reliability are proven. |
| T-L3B-PERF-010 | L3B | PERF | T4 | FR-§13.2-007 | Requirement acceptance: FR-§13.2-007 | One cost-controlled render profile, such as 720p/30fps or another chosen default. |
| T-L3B-PERF-011 | L3B | PERF | T4 | FR-§13.2-008 | Requirement acceptance: FR-§13.2-008 | Hard concurrency cap, such as one or two render slots during private beta. |
| T-L3B-UT-008 | L3B | UT | T1 | FR-§13.2-009 | Requirement acceptance: FR-§13.2-009 | No audio by default. |
| T-L3B-IT-013 | L3B | IT | T2/T3 | FR-§13.2-010 | Requirement acceptance: FR-§13.2-010 | No full-game rendering. |
| T-L3B-UT-009 | L3B | UT | T1 | FR-§13.2-011 | Requirement acceptance: FR-§13.2-011 | No multi-window bundles. |
| T-L3B-UT-010 | L3B | UT | T1 | FR-§13.2-012 | Requirement acceptance: FR-§13.2-012 | No clip library. |
| T-L3B-UT-011 | L3B | UT | T1 | FR-§13.2-013 | Requirement acceptance: FR-§13.2-013 | No user-facing promise of instant processing. |
| T-L3B-UX-013 | L3B | UX | T1 | FR-§13.2-014 | Requirement acceptance: FR-§13.2-014 | No paid credit or provisional review-unit consumption until a usable review is produced. |
| T-L3B-UT-012 | L3B | UT | T1 | FR-§13.2-015 | Requirement acceptance: FR-§13.2-015 | Internal manual supervision is acceptable during private beta as long as users are never asked to convert, record, trim, or codec-manage replay files. |
| T-L3B-SEC-004 | L3B | SEC | T2/T3 | FR-§13.2-016 | Requirement acceptance: FR-§13.2-016 | Upload \`.rofl\` through signed URLs. |
| T-L3B-CC-007 | L3B | CC | T1 | FR-§13.2-017 | Requirement acceptance: FR-§13.2-017 | Show target windows selected from Riot timeline and user input. |
| T-L3B-IT-014 | L3B | IT | T2/T3 | FR-§13.2-018 | Requirement acceptance: FR-§13.2-018 | Queue server-side render jobs. |
| T-L3B-SEC-005 | L3B | SEC | T2/T3 | FR-§13.2-019 | Requirement acceptance: FR-§13.2-019 | Show render progress, retryable failures, fallback upload options, and privacy/deletion controls. |
| T-L3B-IT-015 | L3B | IT | T2/T3 | FR-§13.2-020 | Requirement acceptance: FR-§13.2-020 | Render selected windows first and expand to bundles/full-game only after the selected-window path is reliable. |
| T-L3B-UX-014 | L3B | UX | T1 | FR-§13.2-021 | Requirement acceptance: FR-§13.2-021 | Asking users to manually convert \`.rofl\` files as the normal flow. |
| T-L3B-UX-015 | L3B | UX | T1 | FR-§13.2-022 | Requirement acceptance: FR-§13.2-022 | Requiring users to record a whole replay manually before the product can help. |
| T-L3B-UX-016 | L3B | UX | T1 | FR-§13.2-023 | Requirement acceptance: FR-§13.2-023 | Requiring a desktop/local helper for the first \`.rofl\` review flow. |
| T-L3B-CC-008 | L3B | CC | T1 | FR-§13.2-024 | Requirement acceptance: FR-§13.2-024 | Live-game analysis, tactical recommendations, report previews, or chat. |
| T-L3B-SEC-006 | L3B | SEC | T2/T3 | FR-§13.2-025 | Requirement acceptance: FR-§13.2-025 | Uploading replay/video artifacts without explicit consent. |
| T-L3B-IT-016 | L3B | IT | T2/T3 | FR-§13.2-026 | Requirement acceptance: FR-§13.2-026 | The rendered clip covers the claimed moment. |
| T-L3B-UX-017 | L3B | UX | T1 | FR-§13.2-027 | Requirement acceptance: FR-§13.2-027 | The relevant player/action is visible enough to support the claim. |
| T-L3B-UT-013 | L3B | UT | T1 | FR-§13.2-028 | Requirement acceptance: FR-§13.2-028 | Game-time/video-time alignment is adequate for the claim. |
| T-L3B-UT-014 | L3B | UT | T1 | FR-§13.2-029 | Requirement acceptance: FR-§13.2-029 | The model observation cites the clip window. |
| T-L3B-UX-018 | L3B | UX | T1 | FR-§13.2-030 | Requirement acceptance: FR-§13.2-030 | The quality gate confirms the claim does not exceed the visible evidence. |
| T-L8-UT-009 | L8 | UT | T1 | FR-§13.3-001 | Requirement acceptance: FR-§13.3-001 | Show minimal recording/logging status. |
| T-L8-UT-010 | L8 | UT | T1 | FR-§13.3-002 | Requirement acceptance: FR-§13.3-002 | Show "analysis will be ready after match". |
| T-L8-SEC-003 | L8 | SEC | T2/T3 | FR-§13.3-003 | Requirement acceptance: FR-§13.3-003 | Show storage/capture health and privacy controls. |
| T-L8-UT-011 | L8 | UT | T1 | FR-§13.3-004 | Requirement acceptance: FR-§13.3-004 | Allow the user to stop logging/recording. |
| T-L8-UT-012 | L8 | UT | T1 | FR-§13.3-005 | Requirement acceptance: FR-§13.3-005 | Tactical recommendations. |
| T-L8-UT-013 | L8 | UT | T1 | FR-§13.3-006 | Requirement acceptance: FR-§13.3-006 | Map prompts. |
| T-L8-CC-005 | L8 | CC | T1 | FR-§13.3-007 | Requirement acceptance: FR-§13.3-007 | Live matchup advice. |
| T-L8-PERF-001 | L8 | PERF | T4 | FR-§13.3-008 | Requirement acceptance: FR-§13.3-008 | Any overlay except a capture-status indicator. |
| T-L8-CC-006 | L8 | CC | T1 | FR-§13.3-009 | Requirement acceptance: FR-§13.3-009 | Live stats, score, gold, CS, objective timers, item state, ability state, summoner spell state, enemy tracking, performance labels, warnings, report previews, evidence drawers, or coach chat. |
| T-L8-CC-007 | L8 | CC | T1 | FR-§13.3-010 | Requirement acceptance: FR-§13.3-010 | No live model calls during \`CAPTURING_IN_GAME\`. |
| T-L8-CC-008 | L8 | CC | T1 | FR-§13.3-011 | Requirement acceptance: FR-§13.3-011 | No live overlay except a capture-status indicator; capture-status overlays must be independently reviewed before release. |
| T-L8-CC-009 | L8 | CC | T1 | FR-§13.3-012 | Requirement acceptance: FR-§13.3-012 | No live chat or evidence drawer while an active match is detected. |
| T-L8-CC-010 | L8 | CC | T1 | FR-§13.3-013 | Requirement acceptance: FR-§13.3-013 | No live upload-to-analysis; uploads may be queued locally and analysis begins after finalization. |
| T-L8-UT-014 | L8 | UT | T1 | FR-§13.3-014 | Requirement acceptance: FR-§13.3-014 | No tactical notifications, sounds, or prompts based on game events. |
| T-L8-CC-011 | L8 | CC | T1 | FR-§13.3-015 | Requirement acceptance: FR-§13.3-015 | No Riot API keys or server secrets in any native binary if one exists later. |
| T-L8-PERF-002 | L8 | PERF | T4 | FR-§13.3-016 | Requirement acceptance: FR-§13.3-016 | No broad file scanning; only explicitly configured replay/video folders for later native capture. |
| T-L8-PERF-003 | L8 | PERF | T4 | FR-§13.3-017 | Requirement acceptance: FR-§13.3-017 | Device pairing tokens should be revocable, scoped, and rotated if native capture exists later. |
| T-L8-UT-015 | L8 | UT | T1 | FR-§13.3-018 | Requirement acceptance: FR-§13.3-018 | Native updates should be signed. |
| T-L8-SEC-004 | L8 | SEC | T2/T3 | FR-§13.3-019 | Requirement acceptance: FR-§13.3-019 | Uninstall should include a delete-local-data path. |
| T-L8-PERF-004 | L8 | PERF | T4 | FR-§13.4-001 | Requirement acceptance: FR-§13.4-001 | Native capture registers a device with the API after web login if this later layer exists. |
| T-L8-CC-012 | L8 | CC | T1 | FR-§13.4-002 | Requirement acceptance: FR-§13.4-002 | The API issues short-lived upload tokens. |
| T-L8-CC-013 | L8 | CC | T1 | FR-§13.4-003 | Requirement acceptance: FR-§13.4-003 | The native binary never contains Riot API secrets. |
| T-L8-IT-003 | L8 | IT | T2/T3 | FR-§13.4-004 | Requirement acceptance: FR-§13.4-004 | Local logs are uploaded only after match completion, replay completion, or session completion. |
| T-L8-IT-004 | L8 | IT | T2/T3 | FR-§13.4-005 | Requirement acceptance: FR-§13.4-005 | Late, duplicated, and unmatched uploads are normal states. |
| T-L8-SEC-005 | L8 | SEC | T2/T3 | FR-§13.4-006 | Requirement acceptance: FR-§13.4-006 | Use idempotency keys based on \`client_session_id\`, \`batch_index\`, and checksum. |
| T-L8-UX-001 | L8 | UX | T1 | FR-§13.4-007 | Requirement acceptance: FR-§13.4-007 | Match linking should be confidence-scored using PUUID, observed start/end time, duration, champion/role metadata when available, and platform region. |
| T-L8-IT-005 | L8 | IT | T2/T3 | FR-§13.4-008 | Requirement acceptance: FR-§13.4-008 | A late matched log should enqueue a new report revision with \`support_label=local_log_supported\` where appropriate instead of mutating an old published report. |
| T-L0-UT-119 | L0 | UT | T1 | FR-§14.1-001 | Requirement acceptance: FR-§14.1-001 | Auth/session management. |
| T-L0-UT-120 | L0 | UT | T1 | FR-§14.1-002 | Requirement acceptance: FR-§14.1-002 | User/account management. |
| T-L0-CC-021 | L0 | CC | T1 | FR-§14.1-003 | Requirement acceptance: FR-§14.1-003 | Riot account linking. |
| T-L0-CT-013 | L0 | CT | T2/T3 | FR-§14.1-004 | Requirement acceptance: FR-§14.1-004 | Match import requests. |
| T-L0-UX-047 | L0 | UX | T1 | FR-§14.1-005 | Requirement acceptance: FR-§14.1-005 | Review-window selection and reviewed-moment APIs. |
| T-L0-UT-121 | L0 | UT | T1 | FR-§14.1-006 | Requirement acceptance: FR-§14.1-006 | Coach Card retrieval. |
| T-L0-UT-122 | L0 | UT | T1 | FR-§14.1-007 | Requirement acceptance: FR-§14.1-007 | Report retrieval. |
| T-L0-IT-031 | L0 | IT | T2/T3 | FR-§14.1-008 | Requirement acceptance: FR-§14.1-008 | Evidence retrieval APIs for report claims. |
| T-L0-IT-032 | L0 | IT | T2/T3 | FR-§14.1-009 | Requirement acceptance: FR-§14.1-009 | Mistake memory, practice habit, and habit-attempt APIs. |
| T-L0-IT-033 | L0 | IT | T2/T3 | FR-§14.1-010 | Requirement acceptance: FR-§14.1-010 | Coach chat thread/message APIs. |
| T-L0-IT-034 | L0 | IT | T2/T3 | FR-§14.1-011 | Requirement acceptance: FR-§14.1-011 | Replay asset, replay render job, render status, render-worker orchestration, and rendered-asset upload APIs. |
| T-L0-SEC-027 | L0 | SEC | T2/T3 | FR-§14.1-012 | Requirement acceptance: FR-§14.1-012 | VOD upload signed URLs. |
| T-L0-UX-048 | L0 | UX | T1 | FR-§14.1-013 | Requirement acceptance: FR-§14.1-013 | Subscription/tier checks and review-credit accounting. |
| T-L0-PERF-004 | L0 | PERF | T4 | FR-§14.1-014 | Requirement acceptance: FR-§14.1-014 | Optional native/local capture device registration only if that later layer exists. |
| T-L0-UT-123 | L0 | UT | T1 | FR-§14.1-015 | Requirement acceptance: FR-§14.1-015 | Source lifecycle registry and source-lineage traversal. |
| T-L0-SEC-028 | L0 | SEC | T2/T3 | FR-§14.1-016 | Requirement acceptance: FR-§14.1-016 | Synchronous retrieval-disablement for deletion requests before async hard deletion/revision jobs. |
| T-L0-SEC-029 | L0 | SEC | T2/T3 | FR-§14.1-017 | Requirement acceptance: FR-§14.1-017 | Tenant isolation enforcement and RLS-safe query patterns. |
| T-L0-CC-022 | L0 | CC | T1 | FR-§14.1-018 | Requirement acceptance: FR-§14.1-018 | Manual-preview versus verified-account authorization gates. |
| T-L0-SEC-030 | L0 | SEC | T2/T3 | FR-§14.1-019 | Requirement acceptance: FR-§14.1-019 | Consent records, privacy deletion requests, export requests, and share-link revocation. |
| T-L0-SEC-031 | L0 | SEC | T2/T3 | FR-§14.1-020 | Requirement acceptance: FR-§14.1-020 | Account unlinking and source-deletion propagation. |
| T-L0-SEC-032 | L0 | SEC | T2/T3 | FR-§14.1-021 | Requirement acceptance: FR-§14.1-021 | Log redaction so secrets, signed URLs, chat content, video URLs, and API keys do not leak into logs or crash reports. |
| T-L0-CC-023 | L0 | CC | T1 | FR-§14.1-022 | Requirement acceptance: FR-§14.1-022 | Layers 1/2 expose Riot import, Coach Card, report, evidence, and quality-check APIs. |
| T-L0-IT-035 | L0 | IT | T2/T3 | FR-§14.1-023 | Requirement acceptance: FR-§14.1-023 | Mistake memory and habit-attempt APIs activate with Layer 4. |
| T-L0-UX-049 | L0 | UX | T1 | FR-§14.1-024 | Requirement acceptance: FR-§14.1-024 | Replay render, VOD signed upload, and review-credit APIs activate with Layer 3/5. |
| T-L0-IT-036 | L0 | IT | T2/T3 | FR-§14.1-025 | Requirement acceptance: FR-§14.1-025 | Coach chat APIs activate with Layer 6/10. |
| T-L0-PERF-005 | L0 | PERF | T4 | FR-§14.1-026 | Requirement acceptance: FR-§14.1-026 | Server-side replay render APIs activate with Layer 3; optional native/local capture device registration activates only in the later native capture layer. |
| T-L1-UT-068 | L1 | UT | T1 | FR-§14.2-001 | Requirement acceptance: FR-§14.2-001 | Fetch match IDs. |
| T-L1-UT-069 | L1 | UT | T1 | FR-§14.2-002 | Requirement acceptance: FR-§14.2-002 | Fetch match detail. |
| T-L1-UT-070 | L1 | UT | T1 | FR-§14.2-003 | Requirement acceptance: FR-§14.2-003 | Fetch match timeline. |
| T-L1-UT-071 | L1 | UT | T1 | FR-§14.2-004 | Requirement acceptance: FR-§14.2-004 | Fetch Data Dragon metadata. |
| T-L1-UT-072 | L1 | UT | T1 | FR-§14.2-005 | Requirement acceptance: FR-§14.2-005 | Normalize raw data. |
| T-L1-PERF-003 | L1 | PERF | T4 | FR-§14.2-006 | Requirement acceptance: FR-§14.2-006 | Respect rate limits and retry headers. |
| T-L1-CC-006 | L1 | CC | T1 | FR-§14.2-007 | Requirement acceptance: FR-§14.2-007 | Centralize Riot API key use on the server only. |
| T-L1-SEC-009 | L1 | SEC | T2/T3 | FR-§14.2-008 | Requirement acceptance: FR-§14.2-008 | Implement per-key/per-user throttles, retry headers, backoff, queueing, caching, audit logs, and kill switches. |
| T-L2-UT-318 | L2 | UT | T1 | FR-§14.3-001 | Requirement acceptance: FR-§14.3-001 | Generate stat/timeline reports. |
| T-L2-UT-319 | L2 | UT | T1 | FR-§14.3-002 | Requirement acceptance: FR-§14.3-002 | Generate \`timeline_supported\` Coach Cards. |
| T-L2-UX-075 | L2 | UX | T1 | FR-§14.3-003 | Requirement acceptance: FR-§14.3-003 | Select and prioritize candidate review windows. |
| T-L2-UT-320 | L2 | UT | T1 | FR-§14.3-004 | Requirement acceptance: FR-§14.3-004 | Generate deterministic candidate claims before model synthesis. |
| T-L2-UT-321 | L2 | UT | T1 | FR-§14.3-005 | Requirement acceptance: FR-§14.3-005 | Pass only validated candidate claims and evidence summaries into final synthesis for Layer 2 timeline Coach Cards. |
| T-L2-UT-322 | L2 | UT | T1 | FR-§14.3-006 | Requirement acceptance: FR-§14.3-006 | Combine match data with local logs when optional native/local-log enrichment exists. |
| T-L2-UT-323 | L2 | UT | T1 | FR-§14.3-007 | Requirement acceptance: FR-§14.3-007 | Create category findings. |
| T-L2-UT-324 | L2 | UT | T1 | FR-§14.3-008 | Requirement acceptance: FR-§14.3-008 | Generate CS/min phase trackers and long-term farming trend analysis. |
| T-L2-UX-076 | L2 | UX | T1 | FR-§14.3-009 | Requirement acceptance: FR-§14.3-009 | Evaluate build path and item timing against champion, role, matchup, enemy team, and game state. |
| T-L2-UT-325 | L2 | UT | T1 | FR-§14.3-010 | Requirement acceptance: FR-§14.3-010 | Evaluate rune choices against matchup, role, champion plan, and observed playstyle. |
| T-L2-UT-326 | L2 | UT | T1 | FR-§14.3-011 | Requirement acceptance: FR-§14.3-011 | Generate win condition reads and post-game "which lane/side should we have played toward" analysis. |
| T-L2-UT-327 | L2 | UT | T1 | FR-§14.3-012 | Requirement acceptance: FR-§14.3-012 | Generate role-specific coaching modules for laners, junglers, supports, and carries. |
| T-L2-UT-328 | L2 | UT | T1 | FR-§14.3-013 | Requirement acceptance: FR-§14.3-013 | Attach claim-level evidence references, confidence, and support labels to every major finding. |
| T-L2-UT-329 | L2 | UT | T1 | FR-§14.3-014 | Requirement acceptance: FR-§14.3-014 | Populate \`known\`, \`inferred\`, \`unknown\`, \`repeatable_cue\`, \`data_limitations\`, and finding-level \`quality_status\` for every publishable major finding. |
| T-L2-CT-007 | L2 | CT | T2/T3 | FR-§14.3-015 | Requirement acceptance: FR-§14.3-015 | Store claim-level validator results with each published finding. |
| T-L2-UT-330 | L2 | UT | T1 | FR-§14.3-016 | Requirement acceptance: FR-§14.3-016 | Separate known facts, inferred coaching interpretation, and unknown evidence gaps in report output. |
| T-L2-CC-017 | L2 | CC | T1 | FR-§14.3-017 | Requirement acceptance: FR-§14.3-017 | Refuse to publish model-created facts that are not traceable to candidate claims or evidence items. |
| T-L2-UT-331 | L2 | UT | T1 | FR-§14.3-018 | Requirement acceptance: FR-§14.3-018 | Calibrate finding severity against evidence strength so \`stat_inferred\` issues cannot become critical without stronger support. |
| T-L2-UT-332 | L2 | UT | T1 | FR-§14.3-019 | Requirement acceptance: FR-§14.3-019 | Run report quality gates before publishing. |
| T-L2-UT-333 | L2 | UT | T1 | FR-§14.3-020 | Requirement acceptance: FR-§14.3-020 | Run targeted retry/refinement passes for fixable quality failures. |
| T-L2-IT-020 | L2 | IT | T2/T3 | FR-§14.3-021 | Requirement acceptance: FR-§14.3-021 | Generate mistake pattern updates and persistent practice habits when Layer 4 exists. |
| T-L2-IT-021 | L2 | IT | T2/T3 | FR-§14.3-022 | Requirement acceptance: FR-§14.3-022 | Generate habit attempts after later match imports when Layer 4 exists. |
| T-L2-UT-334 | L2 | UT | T1 | FR-§14.3-023 | Requirement acceptance: FR-§14.3-023 | Generate final report JSON and display text. |
| T-L2-CT-008 | L2 | CT | T2/T3 | FR-§14.3-024 | Requirement acceptance: FR-§14.3-024 | Version report schemas. |
| T-L2-CC-018 | L2 | CC | T1 | FR-§14.3-025 | Requirement acceptance: FR-§14.3-025 | Reject report generation for active or unfinalized live/local capture sessions if optional native capture exists. |
| T-L2-SEC-020 | L2 | SEC | T2/T3 | FR-§14.3-026 | Requirement acceptance: FR-§14.3-026 | Retrieval-disable or delete derived report chunks and pattern occurrences when source reports/matches are deleted. |
| T-L3A-IT-024 | L3A | IT | T2/T3 | FR-§14.4-001 | Requirement acceptance: FR-§14.4-001 | Consume rendered replay outputs exactly like uploaded videos after FFmpeg probe succeeds. |
| T-L3A-IT-025 | L3A | IT | T2/T3 | FR-§14.4-002 | Requirement acceptance: FR-§14.4-002 | Probe video metadata. |
| T-L3A-UX-029 | L3A | UX | T1 | FR-§14.4-003 | Requirement acceptance: FR-§14.4-003 | Segment video, starting with selected reviewed-moment windows. |
| T-L3A-UT-078 | L3A | UT | T1 | FR-§14.4-004 | Requirement acceptance: FR-§14.4-004 | Extract frames/clips. |
| T-L3A-UT-079 | L3A | UT | T1 | FR-§14.4-005 | Requirement acceptance: FR-§14.4-005 | Run visual analysis. |
| T-L3A-UT-080 | L3A | UT | T1 | FR-§14.4-006 | Requirement acceptance: FR-§14.4-006 | Link findings to timestamps. |
| T-L3A-PERF-013 | L3A | PERF | T4 | FR-§14.4-007 | Requirement acceptance: FR-§14.4-007 | Manage processing costs. |
| T-L3A-UX-030 | L3A | UX | T1 | FR-§14.4-008 | Requirement acceptance: FR-§14.4-008 | Enforce duration caps and review-credit policies. |
| T-L3A-UX-031 | L3A | UX | T1 | FR-§14.4-009 | Requirement acceptance: FR-§14.4-009 | Extract role-specific review windows, including lane phase, first clear, first reset, objective setup, side-lane transition, and decisive fights. |
| T-L3A-IT-026 | L3A | IT | T2/T3 | FR-§14.4-010 | Requirement acceptance: FR-§14.4-010 | Produce visual observations for wave state, spacing, clear efficiency, pathing, teamfight positioning, and target selection. |
| T-L3A-PERF-014 | L3A | PERF | T4 | FR-§14.4-011 | Requirement acceptance: FR-§14.4-011 | Produce camera/map-awareness observations only from uploaded player-POV evidence or a future source that captures camera state; replay-rendered world VOD must mark camera awareness as unsupported. |
| T-L3A-UT-081 | L3A | UT | T1 | FR-§14.4-012 | Requirement acceptance: FR-§14.4-012 | Emit VOD segment observations as \`evidence_items\` that can be reused by reports and chat. |
| T-L3A-UT-082 | L3A | UT | T1 | FR-§14.4-013 | Requirement acceptance: FR-§14.4-013 | Write publishable VOD coaching claims into canonical \`coaching_claims\` under durable \`coaching_findings\`. |
| T-L3A-SEC-016 | L3A | SEC | T2/T3 | FR-§14.4-014 | Requirement acceptance: FR-§14.4-014 | Enforce VOD retention/deletion status before processing. |
| T-L3A-SEC-017 | L3A | SEC | T2/T3 | FR-§14.4-015 | Requirement acceptance: FR-§14.4-015 | Delete generated clips, VOD segment artifacts, embeddings, share links, and VOD-sourced evidence when the parent VOD is deleted. |
| T-L3A-CT-003 | L3A | CT | T2/T3 | FR-§14.4.1-001 | Requirement acceptance: FR-§14.4.1-001 | Consume \`replay_render_request\` jobs from Redis while persisting authoritative state in Postgres. |
| T-L3A-CC-005 | L3A | CC | T1 | FR-§14.4.1-002 | Requirement acceptance: FR-§14.4.1-002 | Fetch uploaded \`.rofl\` files from private object storage using short-lived service credentials. |
| T-L3A-CT-004 | L3A | CT | T2/T3 | FR-§14.4.1-003 | Requirement acceptance: FR-§14.4.1-003 | Verify replay file integrity, region/platform metadata, patch/client compatibility, render budget, and requested windows. |
| T-L3A-CT-005 | L3A | CT | T2/T3 | FR-§14.4.1-004 | Requirement acceptance: FR-§14.4.1-004 | Run isolated replay-capable render environments for supported League client versions. |
| T-L3A-IT-027 | L3A | IT | T2/T3 | FR-§14.4.1-005 | Requirement acceptance: FR-§14.4.1-005 | Launch replay playback inside the render environment, seek to selected windows, record output, and encode WebM/MP4 artifacts. |
| T-L3A-PERF-015 | L3A | PERF | T4 | FR-§14.4.1-006 | Requirement acceptance: FR-§14.4.1-006 | Prefer selected-window rendering first; do not default to full-game rendering until latency, cost, storage, and quality are proven. |
| T-L3A-IT-028 | L3A | IT | T2/T3 | FR-§14.4.1-007 | Requirement acceptance: FR-§14.4.1-007 | Upload rendered artifacts to private object storage with checksums. |
| T-L3A-IT-029 | L3A | IT | T2/T3 | FR-§14.4.1-008 | Requirement acceptance: FR-§14.4.1-008 | Update \`replay_render_jobs\`, \`vod_assets\`, and related status fields after each durable step. |
| T-L3A-IT-030 | L3A | IT | T2/T3 | FR-§14.4.1-009 | Requirement acceptance: FR-§14.4.1-009 | Emit structured phase-level status events: \`worker_preflight\`, \`fetching_replay\`, \`environment_preparing\`, \`client_launching\`, \`replay_loading\`, \`replay_api_ready\`, \`seeking_window\`, \`recording_window\`, \`uploading_rendered_artifact\`, and \`ve |
| T-L3A-CT-006 | L3A | CT | T2/T3 | FR-§14.4.1-010 | Requirement acceptance: FR-§14.4.1-010 | Register worker capabilities: supported client versions, render profiles, environment family, max concurrency, health, and Replay API schema hash. |
| T-L3A-CC-006 | L3A | CC | T1 | FR-§14.4.1-011 | Requirement acceptance: FR-§14.4.1-011 | Acquire jobs through short-lived leases; heartbeat during each phase; release, retry, or fail jobs on lease expiry according to attempt count and durable stage. |
| T-L3A-SEC-018 | L3A | SEC | T2/T3 | FR-§14.4.1-012 | Requirement acceptance: FR-§14.4.1-012 | Use idempotency keys based on \`replay_asset_id + requested_window_set_digest + render_profile_id + environment_family + required_client_version\`; do not include a specific worker ID so jobs can retry on another worker. |
| T-L3A-CT-007 | L3A | CT | T2/T3 | FR-§14.4.1-013 | Requirement acceptance: FR-§14.4.1-013 | Emit the full required failure enum defined in section 10.3, including policy/blocking states such as \`client_auth_required\`, \`client_terms_or_update_blocked\`, and \`anti_cheat_or_policy_blocked\`. |
| T-L3A-SEC-019 | L3A | SEC | T2/T3 | FR-§14.4.1-014 | Requirement acceptance: FR-§14.4.1-014 | Never decide billing. Workers report render facts; the API/credit service decides hold release, partial acceptance, refund, or consumption. |
| T-L3A-IT-031 | L3A | IT | T2/T3 | FR-§14.4.1-015 | Requirement acceptance: FR-§14.4.1-015 | Never consume paid credits for failed technical render jobs. |
| T-L3A-CC-007 | L3A | CC | T1 | FR-§14.4.1-016 | Requirement acceptance: FR-§14.4.1-016 | Keep render-worker logs free of signed URLs, user secrets, Riot API keys, chat text, raw private video links, and full replay object URLs. Store structured and redacted diagnostic logs in private object storage with retention controls. |
| T-L3A-SEC-020 | L3A | SEC | T2/T3 | FR-§14.4.1-017 | Requirement acceptance: FR-§14.4.1-017 | \`input_signed_get_url_ref\`, worker credentials, and callback auth are opaque secret references; raw signed URLs are never serialized into durable logs or model-visible artifacts. |
| T-L3A-UX-032 | L3A | UX | T1 | FR-§14.4.1-018 | Requirement acceptance: FR-§14.4.1-018 | \`target_puuid_ref\` should be encrypted, hashed, or otherwise minimized for the worker; the worker needs targeting context, not broad account history. |
| T-L3A-CT-008 | L3A | CT | T2/T3 | FR-§14.4.1-019 | Requirement acceptance: FR-§14.4.1-019 | \`render_profile.profile_id\`, \`environment_family\`, and \`required_client_version\` are part of job idempotency and capability matching. |
| T-L3A-CT-009 | L3A | CT | T2/T3 | FR-§14.4.1-020 | Requirement acceptance: FR-§14.4.1-020 | The worker must verify replay checksum, requested windows, render profile, patch/client compatibility, and Replay API readiness before recording. |
| T-L3A-CT-010 | L3A | CT | T2/T3 | FR-§14.4.1-021 | Requirement acceptance: FR-§14.4.1-021 | Railway may run the dispatcher/orchestrator and status/event ingestion, but render execution should default to a specialized host until ordinary app hosting is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation |
| T-L3A-CT-011 | L3A | CT | T2/T3 | FR-§14.4.1-022 | Requirement acceptance: FR-§14.4.1-022 | Keep the render worker contract portable so this subsystem can move among Railway, Fly.io, AWS/GCP/Azure cloud workstations, Kubernetes, bare-metal GPU/graphics hosts, a controlled physical render box, or another approved specialized host without changing the  |
| T-L3A-SEC-021 | L3A | SEC | T2/T3 | FR-§14.4.1-023 | Requirement acceptance: FR-§14.4.1-023 | \`replay_render_request\` payloads must include the listed schema/job, tenant/user, replay asset, match context, requested windows, render profile, storage, callback, and budget fields. |
| T-L3A-CT-012 | L3A | CT | T2/T3 | FR-§14.4.1-024 | Requirement acceptance: FR-§14.4.1-024 | Successful \`replay_render_result\` payloads must include the listed environment, output, metrics, and log fields for each rendered window. |
| T-L3A-SEC-022 | L3A | SEC | T2/T3 | FR-§14.4.1-025 | Requirement acceptance: FR-§14.4.1-025 | Failed \`replay_render_result\` payloads must include the listed failure code, failure stage, retryability, user-visible message key, diagnostic artifact, credit action, and next-action fields. |
| T-L3A-IT-032 | L3A | IT | T2/T3 | FR-§14.4.2-001 | Requirement acceptance: FR-§14.4.2-001 | Use OpenAI Responses API for multimodal analysis, structured observations, final synthesis, and evaluator/quality passes. |
| T-L3A-CT-013 | L3A | CT | T2/T3 | FR-§14.4.2-002 | Requirement acceptance: FR-§14.4.2-002 | Use Structured Outputs / JSON Schema for model responses whenever observations become durable product state. |
| T-L3A-SEC-023 | L3A | SEC | T2/T3 | FR-§14.4.2-003 | Requirement acceptance: FR-§14.4.2-003 | Packetize clips into selected frames/keyframes/crops plus structured context for observation calls rather than assuming full-match native video ingestion. |
| T-L3A-UT-083 | L3A | UT | T1 | FR-§14.4.2-004 | Requirement acceptance: FR-§14.4.2-004 | Keep an internal \`AiProvider\` abstraction so future providers can be tested, but implement OpenAI first. |
| T-L3A-UT-084 | L3A | UT | T1 | FR-§14.4.2-005 | Requirement acceptance: FR-§14.4.2-005 | Use cheaper/smaller models only for low-risk classification or prefiltering; use the strongest selected model for high-value VOD coaching synthesis. |
| T-L3A-CT-014 | L3A | CT | T2/T3 | FR-§14.4.2-006 | Requirement acceptance: FR-§14.4.2-006 | Store model input digests, prompt versions, model versions, raw attempt artifacts, structured outputs, costs, and quality-gate results. |
| T-L3A-CC-008 | L3A | CC | T1 | FR-§14.4.2-007 | Requirement acceptance: FR-§14.4.2-007 | Riot context builder converts match/timeline data into compact structured context: target player, champion, role, rank context, teams, objectives, deaths, items, gold/XP swings, and nearby timeline events. |
| T-L3A-UX-033 | L3A | UX | T1 | FR-§14.4.2-008 | Requirement acceptance: FR-§14.4.2-008 | Candidate claim builder creates deterministic timeline/stat claims for Layer 2, including death/objective timing, item/CS windows, gold/XP swings, and explicit missing-evidence limits. |
| T-L3A-UX-034 | L3A | UX | T1 | FR-§14.4.2-009 | Requirement acceptance: FR-§14.4.2-009 | Review-window selector chooses candidate windows programmatically from deaths, objective setups, recall/tempo spots, jungle pathing windows, lane-priority conflicts, and major swings. |
| T-L3A-CC-009 | L3A | CC | T1 | FR-§14.4.2-010 | Requirement acceptance: FR-§14.4.2-010 | Video packet builder uses FFmpeg/PyAV/OpenCV to probe rendered video, extract clips/keyframes/crops, align game-time/video-time, and attach nearby Riot timeline context. |
| T-L3A-UX-035 | L3A | UX | T1 | FR-§14.4.2-011 | Requirement acceptance: FR-§14.4.2-011 | Observation calls send selected frame packets plus structured context to OpenAI Responses API and require JSON observations with visible evidence, known/inferred/unknown fields, better-play options, confidence, and limitations. |
| T-L3A-UT-085 | L3A | UT | T1 | FR-§14.4.2-012 | Requirement acceptance: FR-§14.4.2-012 | Programmatic validator rejects or downgrades hidden-information claims, unsupported visual claims, generic advice, timestamp mismatches, missing evidence, and findings without a practical better play. |
| T-L3A-UT-086 | L3A | UT | T1 | FR-§14.4.2-013 | Requirement acceptance: FR-§14.4.2-013 | Claim-level validator verifies every generated claim against source scope, visibility-to-player, camera perspective, timestamp alignment, and evidence refs. |
| T-L3A-UT-087 | L3A | UT | T1 | FR-§14.4.2-014 | Requirement acceptance: FR-§14.4.2-014 | Synthesis call generates the final Coach Card/report only from validated observations, candidate claims, and timeline facts. |
| T-L3A-UT-088 | L3A | UT | T1 | FR-§14.4.2-015 | Requirement acceptance: FR-§14.4.2-015 | Final evaluator checks generic prose, role/rank fit, hollow positivity, finding overload, hidden-information implications, and one-habit clarity. |
| T-L3A-IT-033 | L3A | IT | T2/T3 | FR-§14.4.2-016 | Requirement acceptance: FR-§14.4.2-016 | Persistence writes \`evidence_items\`, \`coaching_claims\`, \`coaching_findings\`, \`claim_evidence_refs\`, summary \`finding_evidence_refs\`, report JSON, quality checks, and model attempt artifacts. |
| T-L3A-UT-089 | L3A | UT | T1 | FR-§14.4.2-017 | Requirement acceptance: FR-§14.4.2-017 | Publication occurs only after deterministic blocking checks pass. |
| T-L3A-UT-090 | L3A | UT | T1 | FR-§14.4.2-018 | Requirement acceptance: FR-§14.4.2-018 | A VOD observation is not itself a published coaching claim. |
| T-L3A-UX-036 | L3A | UX | T1 | FR-§14.4.2-019 | Requirement acceptance: FR-§14.4.2-019 | A publishable VOD claim requires a compatible observation, sufficient timestamp alignment for the claimed precision, primary evidence refs to the segment, and any needed timeline context. |
| T-L3A-UX-037 | L3A | UX | T1 | FR-§14.4.2-020 | Requirement acceptance: FR-§14.4.2-020 | Replay-world observations may support visible world-state claims, but camera-awareness and cursor/screen-attention claims must be blocked unless the evidence scope is uploaded player POV or a future camera-state source. |
| T-L3A-UT-091 | L3A | UT | T1 | FR-§14.4.2-021 | Requirement acceptance: FR-§14.4.2-021 | Replay-only hidden information may be described only as post-game context and cannot be used as the fault basis unless visibility-to-player/team evidence supports it. |
| T-L3A-UX-038 | L3A | UX | T1 | FR-§14.4.2-022 | Requirement acceptance: FR-§14.4.2-022 | The merge step must separate visible fact, coaching inference, better-play alternative, positive behavior, and limitation claims into separate \`coaching_claims\`. |
| T-L3A-UT-092 | L3A | UT | T1 | FR-§14.4.2-023 | Requirement acceptance: FR-§14.4.2-023 | If the observation cannot support a better-play cue or repeatable positive cue, it may remain an evidence item or limitation but must not publish as a major finding. |
| T-L4-SEC-007 | L4 | SEC | T2/T3 | FR-§14.5-001 | Requirement acceptance: FR-§14.5-001 | Normalize report findings and VOD-sourced findings into persistent mistake/strength pattern keys. |
| T-L4-UT-115 | L4 | UT | T1 | FR-§14.5-002 | Requirement acceptance: FR-§14.5-002 | Track weighted occurrences across matches using severity, impact, evidence strength, recency, role/champion fit, and rank band. |
| T-L4-IT-008 | L4 | IT | T2/T3 | FR-§14.5-003 | Requirement acceptance: FR-§14.5-003 | Maintain separate states for \`watchlist_pattern\`, \`active_pattern\`, \`current_focus_habit\`, \`one_game_focus_habit\`, \`positive_strength_pattern\`, \`archived\`, and \`source_removed\`. |
| T-L4-SEC-008 | L4 | SEC | T2/T3 | FR-§14.5-004 | Requirement acceptance: FR-§14.5-004 | Apply occurrence weights, evidence caps, dispute caps, role/champion fit, and source-deletion recalculation before promoting any habit. |
| T-L4-UT-116 | L4 | UT | T1 | FR-§14.5-005 | Requirement acceptance: FR-§14.5-005 | Promote recurring issues into active focus habits. |
| T-L4-UT-117 | L4 | UT | T1 | FR-§14.5-006 | Requirement acceptance: FR-§14.5-006 | Track habit attempts as \`not_observed\`, \`succeeded\`, \`repeated\`, \`unclear\`, or \`needs_vod\`. |
| T-L4-UT-118 | L4 | UT | T1 | FR-§14.5-007 | Requirement acceptance: FR-§14.5-007 | Promote recurring strengths into positive patterns when evidence shows repeatable value. |
| T-L4-UX-018 | L4 | UX | T1 | FR-§14.5-008 | Requirement acceptance: FR-§14.5-008 | Avoid merging unrelated cross-role or cross-champion events into one habit unless the behavior is genuinely transferable. |
| T-L4-UT-119 | L4 | UT | T1 | FR-§14.5-009 | Requirement acceptance: FR-§14.5-009 | Decay inactive patterns and track recent wins against the pattern. |
| T-L4-UT-120 | L4 | UT | T1 | FR-§14.5-010 | Requirement acceptance: FR-§14.5-010 | Track when a habit improves or regresses. |
| T-L4-UX-019 | L4 | UX | T1 | FR-§14.5-011 | Requirement acceptance: FR-§14.5-011 | Expose progress data to Current Habit first, then to Progress pages after that layer exists. Do not require or center a broad dashboard. |
| T-L4-UT-121 | L4 | UT | T1 | FR-§14.5-012 | Requirement acceptance: FR-§14.5-012 | Feed recurring pattern context into future reports and coach chat. |
| T-L4-SEC-009 | L4 | SEC | T2/T3 | FR-§14.5-013 | Requirement acceptance: FR-§14.5-013 | Make pattern evidence visible, exportable, archivable/resettable, and deletable. |
| T-L4-SEC-010 | L4 | SEC | T2/T3 | FR-§14.5-014 | Requirement acceptance: FR-§14.5-014 | Remove or recalculate occurrences when source reports, VODs, or local logs are deleted. |
| T-L4-UT-122 | L4 | UT | T1 | FR-§14.5-015 | Requirement acceptance: FR-§14.5-015 | Never let \`limited_data\` or \`stat_inferred\` findings promote a durable pattern by volume alone. |
| T-L4-CC-002 | L4 | CC | T1 | FR-§14.5-016 | Requirement acceptance: FR-§14.5-016 | Reject memory writes for manual-preview subjects unless an approved ownership-verification model has upgraded the subject. |
| T-L6-UT-055 | L6 | UT | T1 | FR-§14.6-001 | Requirement acceptance: FR-§14.6-001 | Create and manage chat threads. |
| T-L6-UT-056 | L6 | UT | T1 | FR-§14.6-002 | Requirement acceptance: FR-§14.6-002 | Enforce subscription-tier access. |
| T-L6-UT-057 | L6 | UT | T1 | FR-§14.6-003 | Requirement acceptance: FR-§14.6-003 | Start with scoped "Ask about this moment" follow-up before broad chat surfaces. |
| T-L6-SEC-008 | L6 | SEC | T2/T3 | FR-§14.6-004 | Requirement acceptance: FR-§14.6-004 | Resolve tenant, user, deletion status, source lifecycle status, allowed match set, and allowed source set first, then retrieve relevant report, claim, finding, evidence, VOD observation, local-log, and mistake-pattern chunks only from layers that are active. |
| T-L6-UT-058 | L6 | UT | T1 | FR-§14.6-005 | Requirement acceptance: FR-§14.6-005 | Generate grounded answers with citations. |
| T-L6-CT-004 | L6 | CT | T2/T3 | FR-§14.6-006 | Requirement acceptance: FR-§14.6-006 | Separate answer, evidence, inference, limits, confidence, and practice habit in the response schema. |
| T-L6-UT-059 | L6 | UT | T1 | FR-§14.6-007 | Requirement acceptance: FR-§14.6-007 | Store chat messages and cited evidence. |
| T-L6-CC-008 | L6 | CC | T1 | FR-§14.6-008 | Requirement acceptance: FR-§14.6-008 | Refuse or qualify answers when evidence is missing. |
| T-L6-UT-060 | L6 | UT | T1 | FR-§14.6-009 | Requirement acceptance: FR-§14.6-009 | Support match-scoped and cross-match questions. |
| T-L6-UT-061 | L6 | UT | T1 | FR-§14.6-010 | Requirement acceptance: FR-§14.6-010 | Include current focus habit and recurring mistake context when relevant. |
| T-L6-IT-002 | L6 | IT | T2/T3 | FR-§14.6-011 | Requirement acceptance: FR-§14.6-011 | Enforce that match-specific evidence is retrieved before longitudinal memory or generic champion knowledge influences the answer. |
| T-L6-UT-062 | L6 | UT | T1 | FR-§14.6-012 | Requirement acceptance: FR-§14.6-012 | Enforce recurring-memory retrieval before generic champion knowledge. |
| T-L6-CC-009 | L6 | CC | T1 | FR-§14.6-013 | Requirement acceptance: FR-§14.6-013 | Enforce active-match lockout. |
| T-L6-SEC-009 | L6 | SEC | T2/T3 | FR-§14.6-014 | Requirement acceptance: FR-§14.6-014 | Enforce \`tenant_id\`, \`user_id\`, source scope, retrieval eligibility, source deletion status, and tenant isolation at the service/database layer. |
| T-L6-CC-010 | L6 | CC | T1 | FR-§14.6-015 | Requirement acceptance: FR-§14.6-015 | Refuse live tactical help, hidden-information guesses, teammate scoring, and MMR/ELO replacement framing. |
| T-L6-CC-011 | L6 | CC | T1 | FR-§14.6-016 | Requirement acceptance: FR-§14.6-016 | Refuse teammate intent, griefing, comms, true-MMR, and live tactical questions through schema-level \`answer_type = refused / insufficient_evidence\`. |
| T-L6-UT-063 | L6 | UT | T1 | FR-§14.6-017 | Requirement acceptance: FR-§14.6-017 | Store per-answer claim objects, not only final text. |
| T-L6-SEC-010 | L6 | SEC | T2/T3 | FR-§14.6-018 | Requirement acceptance: FR-§14.6-018 | Support chat thread export and deletion. |
| T-L6-UT-064 | L6 | UT | T1 | FR-§14.6-019 | Requirement acceptance: FR-§14.6-019 | Use a structured prompt that separates evidence from user question. |
| T-L6-IT-003 | L6 | IT | T2/T3 | FR-§14.6-020 | Requirement acceptance: FR-§14.6-020 | Use a retrieval layer backed by Postgres full-text search and/or vector search. |
| T-L6-SEC-011 | L6 | SEC | T2/T3 | FR-§14.6-021 | Requirement acceptance: FR-§14.6-021 | Keep source filters strict by \`tenant_id\` and \`user_id\` so users can never retrieve another player's private reviews. |
| T-L6-SEC-012 | L6 | SEC | T2/T3 | FR-§14.6-022 | Requirement acceptance: FR-§14.6-022 | Exclude active/unfinalized local capture sessions and deleted sources from retrieval. |
| T-L6-CT-005 | L6 | CT | T2/T3 | FR-§14.6-023 | Requirement acceptance: FR-§14.6-023 | Version chat prompts and answer schemas the same way report schemas are versioned. |
| T-L6-CC-012 | L6 | CC | T1 | FR-§14.6-024 | Requirement acceptance: FR-§14.6-024 | Add evaluator checks for unsupported hidden-information claims, generic answers, missing citations, and answers that imply live-game coaching. |
| T-L6-IT-004 | L6 | IT | T2/T3 | FR-§14.6-025 | Requirement acceptance: FR-§14.6-025 | Use a citation verifier that rejects assistant messages before storage if any match-specific claim lacks an allowed citation. |
| T-L6-UX-024 | L6 | UX | T1 | FR-§14.6-026 | Requirement acceptance: FR-§14.6-026 | Use a generic-knowledge-dominance evaluator so League theory can frame an answer only after reviewed-game evidence has done the core work. |
| T-L0-IT-037 | L0 | IT | T2/T3 | FR-§14.7-001 | Requirement acceptance: FR-§14.7-001 | Railway service: FastAPI API. |
| T-L0-CC-024 | L0 | CC | T1 | FR-§14.7-002 | Requirement acceptance: FR-§14.7-002 | Railway service: Python worker process for Riot import, report generation, quality gates, memory updates, chat chunking, and video packet preparation. |
| T-L0-IT-038 | L0 | IT | T2/T3 | FR-§14.7-003 | Requirement acceptance: FR-§14.7-003 | Railway Redis: queue transport/cache/transient coordination. |
| T-L0-IT-039 | L0 | IT | T2/T3 | FR-§14.7-004 | Requirement acceptance: FR-§14.7-004 | Supabase Postgres: durable database and job authority. |
| T-L0-IT-040 | L0 | IT | T2/T3 | FR-§14.7-005 | Requirement acceptance: FR-§14.7-005 | Cloudflare R2 or Supabase Storage: \`.rofl\`, rendered WebM/MP4, clips, frames, and artifacts. |
| T-L0-IT-041 | L0 | IT | T2/T3 | FR-§14.7-006 | Requirement acceptance: FR-§14.7-006 | Replay render dispatcher/orchestrator and status/event ingestion: Railway-compatible. |
| T-L0-CT-014 | L0 | CT | T2/T3 | FR-§14.7-007 | Requirement acceptance: FR-§14.7-007 | Replay render execution workers: specialized host by default until proven otherwise. The execution host must satisfy League client OS/GPU/display/client-version requirements, Replay API readiness, object-storage access, isolation, log redaction, and policy app |
| T-L0-CT-015 | L0 | CT | T2/T3 | FR-§14.7-008 | Requirement acceptance: FR-§14.7-008 | The API contract must not change when moving render execution among Railway, a cloud GPU/workstation VM, a bare-metal render box, Kubernetes, or another provider. |
| T-L0-IT-042 | L0 | IT | T2/T3 | FR-§14.7-009 | Requirement acceptance: FR-§14.7-009 | OpenAI API: multimodal observations, structured outputs, final synthesis, and evaluator passes. |
| T-L0-CC-025 | L0 | CC | T1 | FR-§14.7-010 | Requirement acceptance: FR-§14.7-010 | Route-aware Riot API rate limiting and retry handling. |
| T-L0-IT-043 | L0 | IT | T2/T3 | FR-§14.7-011 | Requirement acceptance: FR-§14.7-011 | Separate job steps for match list, match detail, timeline, normalization, report generation, quality checks, and publication. |
| T-L0-SEC-033 | L0 | SEC | T2/T3 | FR-§14.7-012 | Requirement acceptance: FR-§14.7-012 | Idempotency keys for imports, raw snapshots, report generation, replay assets, replay render jobs, rendered asset uploads, VOD upload completion, VOD segments, local log batches, and knowledge chunks. |
| T-L0-UT-124 | L0 | UT | T1 | FR-§14.7-013 | Requirement acceptance: FR-§14.7-013 | Exponential backoff for transient HTTP/provider failures, while honoring provider retry headers when available. |
| T-L0-IT-044 | L0 | IT | T2/T3 | FR-§14.7-014 | Requirement acceptance: FR-§14.7-014 | Dead-letter states for repeated job failures. |
| T-L0-UT-125 | L0 | UT | T1 | FR-§14.7-015 | Requirement acceptance: FR-§14.7-015 | Model outputs stored as attempt artifacts and published only after quality checks pass. |
| T-L0-SEC-034 | L0 | SEC | T2/T3 | FR-§14.7-016 | Requirement acceptance: FR-§14.7-016 | Private object storage keys, signed uploads/downloads, checksum verification, and lifecycle cleanup for raw VODs/clips. |
| T-L0-PERF-006 | L0 | PERF | T4 | FR-§14.7-017 | Requirement acceptance: FR-§14.7-017 | Pull-based render worker leases with capability registration, lease expiry, phase heartbeats, and health checks. |
| T-L0-CT-016 | L0 | CT | T2/T3 | FR-§14.7-018 | Requirement acceptance: FR-§14.7-018 | A worker capability registry for \`environment_family\`, supported client versions, render profiles, max concurrency, health, and Replay API schema hash. |
| T-L0-SEC-035 | L0 | SEC | T2/T3 | FR-§14.7-019 | Requirement acceptance: FR-§14.7-019 | Redacted render logs and diagnostic bundles stored privately with retention limits. |
| T-L0-CT-017 | L0 | CT | T2/T3 | FR-§14.7-020 | Requirement acceptance: FR-§14.7-020 | Correlation IDs from API request through worker jobs. |
| T-L0-CC-026 | L0 | CC | T1 | FR-§14.7-021 | Requirement acceptance: FR-§14.7-021 | Metrics for queue depth, job age, Riot API retries, report quality pass/fail rate, evidence coverage, VOD segment success rate, render success rate by patch/environment, render queue age, render wall-clock per clip second, alignment confidence distribution, fa |
| T-L0-SEC-036 | L0 | SEC | T2/T3 | FR-§14.7-022 | Requirement acceptance: FR-§14.7-022 | Tests that assert chat retrieval always filters by \`tenant_id\`, \`user_id\`, resolved match scope, resolved source scope, retrieval eligibility, deletion status, and tier. |
| T-CC-UT-017 | CC | UT | T1 | FR-ADR-001-001 | Requirement acceptance: FR-ADR-001-001 | The app can log during games, but coaching feedback is generated after the match. |
| T-CC-UX-005 | CC | UX | T1 | FR-ADR-001-002 | Requirement acceptance: FR-ADR-001-002 | Any future native/local capture workflow must enforce the \`DISCONNECTED -> LINKED_IDLE -> CAPTURING_IN_GAME -> MATCH_ENDED_PENDING_UPLOAD -> UPLOADING_POST_GAME -> PROCESSING_POST_GAME -> REPORT_READY\` state machine. |
| T-CC-UX-006 | CC | UX | T1 | FR-ADR-001-003 | Requirement acceptance: FR-ADR-001-003 | During \`CAPTURING_IN_GAME\`, coaching UI, chat, analysis output, report generation, contextual stats, alerts, evidence drawers, and upload-to-analysis are disabled. |
| T-CC-SEC-020 | CC | SEC | T2/T3 | FR-ADR-001-004 | Requirement acceptance: FR-ADR-001-004 | All report generation, chat retrieval, evidence drawers, and match-specific model calls must pass the \`source_session\` gate: post-game eligible or published, not active, not unfinalized, not deleted, and covered by valid consent. |
| T-L1-CC-007 | L1 | CC | T1 | FR-ADR-002-001 | Requirement acceptance: FR-ADR-002-001 | Store users by PUUID and display Riot ID. |
| T-L0-SEC-037 | L0 | SEC | T2/T3 | FR-ADR-003-001 | Requirement acceptance: FR-ADR-003-001 | Use a monorepo with web, API, replay-render workers, AI/video workers, and shared packages. |
| T-L3B-UT-015 | L3B | UT | T1 | FR-ADR-004-001 | Requirement acceptance: FR-ADR-004-001 | The first serviceable product is a web app. |
| T-L3B-UX-019 | L3B | UX | T1 | FR-ADR-004-002 | Requirement acceptance: FR-ADR-004-002 | \`.rofl\` replay rendering is handled by backend/server-side render workers, not by a required desktop app. |
| T-L3B-IT-017 | L3B | IT | T2/T3 | FR-ADR-004-003 | Requirement acceptance: FR-ADR-004-003 | Users upload/select replays through the web app and receive rendered WebM/MP4 clips plus coaching in the web app. |
| T-L3B-CT-007 | L3B | CT | T2/T3 | FR-ADR-004-004 | Requirement acceptance: FR-ADR-004-004 | Layer 3 proves this through a stable replay/VOD job contract plus a narrow private render canary before broad external availability. |
| T-L3B-UX-020 | L3B | UX | T1 | FR-ADR-004-005 | Requirement acceptance: FR-ADR-004-005 | Optional native/local capture is deferred and must never be required for the first VOD-backed reviewed-moment flow. |
| T-L3A-CT-015 | L3A | CT | T2/T3 | FR-ADR-005-001 | Requirement acceptance: FR-ADR-005-001 | VOD review must be a queued asynchronous workflow, not a request/response API call. |
| T-L3A-IT-034 | L3A | IT | T2/T3 | FR-ADR-005-002 | Requirement acceptance: FR-ADR-005-002 | VOD processing uses separate state machines for assets, jobs, and segments. |
| T-L3A-IT-035 | L3A | IT | T2/T3 | FR-ADR-005-003 | Requirement acceptance: FR-ADR-005-003 | Replay inputs, replay render jobs, rendered VOD assets, VOD analysis jobs, and VOD segments have separate state families. |
| T-L3A-UT-093 | L3A | UT | T1 | FR-ADR-005-004 | Requirement acceptance: FR-ADR-005-004 | Segment observations become \`evidence_items\`; publishable VOD claims become canonical \`coaching_claims\` under \`coaching_findings\`. |
| T-L3A-SEC-024 | L3A | SEC | T2/T3 | FR-ADR-005-005 | Requirement acceptance: FR-ADR-005-005 | Segment budgets, deterministic segment keys, partial-completion policy, and backfill windows are required cost and quality controls. |
| T-L3A-CT-016 | L3A | CT | T2/T3 | FR-ADR-005-006 | Requirement acceptance: FR-ADR-005-006 | Credits/review units use hold/release/consume states and are consumed only after a passed review or explicit user acceptance of a usable partial/limited result. |
| T-L3B-UX-021 | L3B | UX | T1 | FR-ADR-005-007 | Requirement acceptance: FR-ADR-005-007 | A downloaded \`.rofl\` replay is the preferred consumer input for VOD-backed reviewed-moment coaching when available. |
| T-L3B-IT-018 | L3B | IT | T2/T3 | FR-ADR-005-008 | Requirement acceptance: FR-ADR-005-008 | \`.rofl\` files must be rendered into WebM/MP4 through compatible server-side replay render environments before visual analysis. |
| T-L3B-UX-022 | L3B | UX | T1 | FR-ADR-005-009 | Requirement acceptance: FR-ADR-005-009 | The product owns replay rendering as backend infrastructure; users should not be asked to manually convert, record, trim, install helpers, or codec-manage replays as the normal flow. |
| T-L3B-PERF-012 | L3B | PERF | T4 | FR-ADR-005-010 | Requirement acceptance: FR-ADR-005-010 | Fallback video upload remains optional for unsupported patches, render failures, capacity limits, or users who already have a recording. |
| T-L3B-PERF-013 | L3B | PERF | T4 | FR-ADR-005-011 | Requirement acceptance: FR-ADR-005-011 | The first render proof is a current-patch, one-window, one-target-participant, one-profile private canary with hard concurrency caps and no full-game or old-patch promise. |
| T-L6-IT-005 | L6 | IT | T2/T3 | FR-ADR-006-001 | Requirement acceptance: FR-ADR-006-001 | The AI chat bot must answer from retrieved report/VOD/local-log evidence, not from generic League knowledge alone. |
| T-L6-UT-065 | L6 | UT | T1 | FR-ADR-006-002 | Requirement acceptance: FR-ADR-006-002 | Chat must resolve an explicit thread scope, allowed match set, and allowed source/evidence set before full-text or vector retrieval. |
| T-L6-SEC-013 | L6 | SEC | T2/T3 | FR-ADR-006-003 | Requirement acceptance: FR-ADR-006-003 | Retrieval must filter by \`tenant_id\`, \`user_id\`, allowed matches, allowed source objects, source lifecycle status, retrieval eligibility, deletion status, quality status, source type, and subscription tier before semantic ranking. |
| T-L6-UX-025 | L6 | UX | T1 | FR-ADR-006-004 | Requirement acceptance: FR-ADR-006-004 | Chat must retrieve match-specific reviewed evidence first, scoped mistake/strength memory second, and generic champion knowledge only as labeled context after reviewed evidence has answered what it can. |
| T-L6-CT-006 | L6 | CT | T2/T3 | FR-ADR-006-005 | Requirement acceptance: FR-ADR-006-005 | Match-specific chat claims must be represented as claim objects with citations and validator results before an assistant message is stored. |
| T-L6-UX-026 | L6 | UX | T1 | FR-ADR-006-006 | Requirement acceptance: FR-ADR-006-006 | Generic League knowledge may frame an answer only after scoped reviewed-game evidence has answered what it can. |
| T-L0-UT-126 | L0 | UT | T1 | FR-ADR-007-001 | Requirement acceptance: FR-ADR-007-001 | Every major match-specific claim must include evidence references, a confidence value, and a canonical support label. |
| T-L0-UT-127 | L0 | UT | T1 | FR-ADR-007-002 | Requirement acceptance: FR-ADR-007-002 | Every major finding must be stored as a durable \`coaching_findings\` row with one or more \`coaching_claims\` linked to \`evidence_items\` through \`claim_evidence_refs\`. |
| T-L0-UT-128 | L0 | UT | T1 | FR-ADR-007-003 | Requirement acceptance: FR-ADR-007-003 | Support labels are assigned per major claim, not just per report or finding. |
| T-L0-IT-045 | L0 | IT | T2/T3 | FR-ADR-007-004 | Requirement acceptance: FR-ADR-007-004 | The canonical persisted labels are \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, \`knowledge_based\`, and \`limited_data\`; deprecated phrase labels are normalized before persistence. |
| T-L0-UT-129 | L0 | UT | T1 | FR-ADR-007-005 | Requirement acceptance: FR-ADR-007-005 | Evidence compatibility checks are assigned per claim. A finding may not inherit \`vod_confirmed\` for all text merely because one VOD segment exists. |
| T-L0-IT-046 | L0 | IT | T2/T3 | FR-ADR-007-006 | Requirement acceptance: FR-ADR-007-006 | If a finding contains multiple major claims with different support levels, the claims must be persisted separately under the finding or the finding must be split into atomic findings. |
| T-L0-UT-130 | L0 | UT | T1 | FR-ADR-007-007 | Requirement acceptance: FR-ADR-007-007 | Every major finding must separate known facts, inferred coaching interpretation, unknown evidence gaps, repeatable cue, and data limitations. |
| T-L0-SEC-038 | L0 | SEC | T2/T3 | FR-ADR-007-008 | Requirement acceptance: FR-ADR-007-008 | Evidence objects carry privacy, redaction, visibility, and source-deletion metadata. |
| T-L0-UT-131 | L0 | UT | T1 | FR-ADR-007-009 | Requirement acceptance: FR-ADR-007-009 | Evidence objects must record source scope, player visibility, and camera perspective. |
| T-L0-UX-050 | L0 | UX | T1 | FR-ADR-007-010 | Requirement acceptance: FR-ADR-007-010 | Replay-world VOD and uploaded player-POV evidence are distinct. Camera/map-awareness, screen-attention, cursor-visible mechanics, and player-POV UI claims require uploaded player-POV evidence or a future camera-state source. |
| T-L4-UT-123 | L4 | UT | T1 | FR-ADR-008-001 | Requirement acceptance: FR-ADR-008-001 | Recurring mistakes and recurring strengths are first-class entities, not just dashboard summaries. |
| T-L4-UT-124 | L4 | UT | T1 | FR-ADR-008-002 | Requirement acceptance: FR-ADR-008-002 | Pattern promotion uses weighted evidence, recency, role/champion fit, rank band, and decay. |
| T-L4-UX-020 | L4 | UX | T1 | FR-ADR-008-003 | Requirement acceptance: FR-ADR-008-003 | \`limited_data\` findings can support later review but cannot independently promote an active habit or strength. |
| T-L4-UX-021 | L4 | UX | T1 | FR-ADR-008-004 | Requirement acceptance: FR-ADR-008-004 | Durable recurring patterns require explicit weighted thresholds and contribution caps. |
| T-L4-UT-125 | L4 | UT | T1 | FR-ADR-008-005 | Requirement acceptance: FR-ADR-008-005 | A single critical \`vod_confirmed\` issue may create a temporary one-game focus habit, but must not be represented as a recurring pattern. |
| T-L4-SEC-011 | L4 | SEC | T2/T3 | FR-ADR-008-006 | Requirement acceptance: FR-ADR-008-006 | Disputed, deleted, \`limited_data\`, and \`stat_inferred\` findings are capped or excluded by deterministic rules. |
| T-L4-CC-003 | L4 | CC | T1 | FR-ADR-008-007 | Requirement acceptance: FR-ADR-008-007 | Manual-preview subjects are not memory-eligible until account ownership is verified. |
| T-L2-UT-335 | L2 | UT | T1 | FR-ADR-009-001 | Requirement acceptance: FR-ADR-009-001 | Reports should be scored before publication and withheld or regenerated if they are too generic, unsupported, or not actionable. |
| T-L2-UX-077 | L2 | UX | T1 | FR-ADR-009-002 | Requirement acceptance: FR-ADR-009-002 | \`pass\`, \`needs_revision\`, \`limited_data\`, and \`fail\` have distinct product behavior. \`limited_data\` may be shown only with visible limits and a conservative measurable habit; \`fail\` is never shown. |
| T-L2-UT-336 | L2 | UT | T1 | FR-ADR-009-003 | Requirement acceptance: FR-ADR-009-003 | Quality gates apply to report-level structure and finding-level evidence, not just final prose. |
| T-L2-UT-337 | L2 | UT | T1 | FR-ADR-009-004 | Requirement acceptance: FR-ADR-009-004 | Quality gates also apply at the claim level. |
| T-L2-UX-078 | L2 | UX | T1 | FR-ADR-009-005 | Requirement acceptance: FR-ADR-009-005 | A \`pass\` report requires one evidenced or conservative evidence-backed positive behavior and one measurable primary habit. |
| T-L2-CC-019 | L2 | CC | T1 | FR-ADR-009-006 | Requirement acceptance: FR-ADR-009-006 | Model-as-judge evaluators may require revision, but deterministic validators own evidence compatibility, source deletion, active-match lockout, tenant isolation, and publication permission. |
| T-CC-SEC-021 | CC | SEC | T2/T3 | FR-ADR-010-001 | Requirement acceptance: FR-ADR-010-001 | Consent records, deletion requests, exports, share links, retention rules, and source-deletion markers are first-class product/data-model concerns. |
| T-CC-SEC-022 | CC | SEC | T2/T3 | FR-ADR-010-002 | Requirement acceptance: FR-ADR-010-002 | Deleting a source must synchronously retrieval-disable descendant findings, claims, evidence refs, knowledge chunks, embeddings, clips, signed URLs, share links, and mistake-memory occurrences. Hard deletion and report revision may be asynchronous, but retriev |
| T-CC-SEC-023 | CC | SEC | T2/T3 | FR-ADR-010-003 | Requirement acceptance: FR-ADR-010-003 | Content-bearing model attempt artifacts are derived artifacts and must be deleted or redacted when their source is deleted. Minimal non-content operational audit may remain. |
| T-CC-SEC-024 | CC | SEC | T2/T3 | FR-ADR-010-004 | Requirement acceptance: FR-ADR-010-004 | Privacy controls are available to all users regardless of subscription tier. |
| T-L2-UX-079 | L2 | UX | T1 | FR-ADR-011-001 | Requirement acceptance: FR-ADR-011-001 | The first shippable coaching output is a Coach Card for one reviewed moment, not a full analytics report. |
| T-L2-UX-080 | L2 | UX | T1 | FR-ADR-011-002 | Requirement acceptance: FR-ADR-011-002 | Broad reports, dashboards, and chat should compose around reviewed moments after the reviewed-moment loop proves useful. |
| T-L2-IT-022 | L2 | IT | T2/T3 | FR-ADR-011-003 | Requirement acceptance: FR-ADR-011-003 | Server-rendered selected-moment VOD should ship before optional native/local logging and before full-game VOD. Manual selected-moment upload is only the fallback path. |
| T-L2-UT-338 | L2 | UT | T1 | FR-ADR-011-004 | Requirement acceptance: FR-ADR-011-004 | The MVP Coach Card must prove one claim-level evidence chain, one evidenced or conservative evidence-backed positive behavior, and one measurable next-game habit before broader report modules expand. |
| T-L0-CC-027 | L0 | CC | T1 | FR-ADR-012-001 | Requirement acceptance: FR-ADR-012-001 | Riot match/timeline payloads are stored as immutable raw snapshots while retained. |
| T-L0-UT-132 | L0 | UT | T1 | FR-ADR-012-002 | Requirement acceptance: FR-ADR-012-002 | Normalized tables store only facts needed for lists, filters, joins, and common heuristics. |
| T-L0-SEC-039 | L0 | SEC | T2/T3 | FR-ADR-012-003 | Requirement acceptance: FR-ADR-012-003 | Derived metrics are first-class reproducible artifacts with schema versions, input digests, source lineage, deletion status, and retrieval eligibility. |
| T-L0-UT-133 | L0 | UT | T1 | FR-ADR-012-004 | Requirement acceptance: FR-ADR-012-004 | Evidence items are user-facing citation targets that point to raw snapshot paths, derived metrics, report sections, VOD segments, local-log windows, or mistake patterns. |
| T-L0-UT-134 | L0 | UT | T1 | FR-ADR-012-005 | Requirement acceptance: FR-ADR-012-005 | Coaching claims are the enforceable citation grain for match-specific assertions. |
| T-L0-UX-051 | L0 | UX | T1 | FR-ADR-012-006 | Requirement acceptance: FR-ADR-012-006 | Coaching findings are the durable user-facing coaching units that group claims into reviewed moments and habits. |
| T-L0-CT-018 | L0 | CT | T2/T3 | FR-ADR-012-007 | Requirement acceptance: FR-ADR-012-007 | Reports are generated publication artifacts and are revised by creating new versions, not by overwriting old published reports. |
| T-L0-UT-135 | L0 | UT | T1 | FR-ADR-012-008 | Requirement acceptance: FR-ADR-012-008 | Mistake memory and chat chunks cite published findings/claims/evidence; they do not become independent truth stores or uncited model memory. |
| T-L0-IT-047 | L0 | IT | T2/T3 | FR-ADR-012-009 | Requirement acceptance: FR-ADR-012-009 | Source lifecycle and lineage connect raw inputs, normalized facts, derived metrics, evidence, claims, findings, reports, memory, chat chunks, storage objects, and model artifacts without collapsing them into one store. |
| T-L0-UX-052 | L0 | UX | T1 | FR-ADR-013-001 | Requirement acceptance: FR-ADR-013-001 | Build the backend API in Python with FastAPI. |
| T-L0-UX-053 | L0 | UX | T1 | FR-ADR-013-002 | Requirement acceptance: FR-ADR-013-002 | Build AI/video/background workers in Python. |
| T-L0-IT-048 | L0 | IT | T2/T3 | FR-ADR-013-003 | Requirement acceptance: FR-ADR-013-003 | Use SQLAlchemy 2.x plus Alembic for Postgres access and migrations. |
| T-L0-CT-019 | L0 | CT | T2/T3 | FR-ADR-013-004 | Requirement acceptance: FR-ADR-013-004 | Use Pydantic and JSON Schema for API/worker/model-output validation. |
| T-L0-IT-049 | L0 | IT | T2/T3 | FR-ADR-013-005 | Requirement acceptance: FR-ADR-013-005 | Use Supabase Postgres as the primary database and durable source of truth. |
| T-L0-IT-050 | L0 | IT | T2/T3 | FR-ADR-013-006 | Requirement acceptance: FR-ADR-013-006 | Use Postgres full-text and \`pgvector\` for retrieval when chat/memory retrieval begins. |
| T-L0-IT-051 | L0 | IT | T2/T3 | FR-ADR-013-007 | Requirement acceptance: FR-ADR-013-007 | Use Redis for queues/cache/transient coordination, with durable job state in Postgres. |
| T-L0-IT-052 | L0 | IT | T2/T3 | FR-ADR-013-008 | Requirement acceptance: FR-ADR-013-008 | Deploy MVP API and workers on Railway where feasible. |
| T-L0-IT-053 | L0 | IT | T2/T3 | FR-ADR-013-009 | Requirement acceptance: FR-ADR-013-009 | Use Cloudflare R2 or Supabase Storage for \`.rofl\`, rendered video, clips, frames, and artifacts. |
| T-L0-IT-054 | L0 | IT | T2/T3 | FR-ADR-013-010 | Requirement acceptance: FR-ADR-013-010 | Use OpenAI Responses API directly for MVP AI analysis and final synthesis; do not use Agents SDK as the core execution engine. |
| T-L0-CT-020 | L0 | CT | T2/T3 | FR-ADR-013-011 | Requirement acceptance: FR-ADR-013-011 | Treat replay render execution as a specialized host concern unless Railway or another ordinary app host is proven to satisfy League client OS/GPU/display/client-version, Replay API, object-storage, isolation, and policy requirements. |
| T-L0-IT-055 | L0 | IT | T2/T3 | FR-§16.0-001 | Requirement acceptance: FR-§16.0-001 | Focused ranked match import for top, jungle, mid, ADC, and support. |
| T-L0-UX-054 | L0 | UX | T1 | FR-§16.0-002 | Requirement acceptance: FR-§16.0-002 | One selected review window. |
| T-L0-UT-136 | L0 | UT | T1 | FR-§16.0-003 | Requirement acceptance: FR-§16.0-003 | One \`timeline_supported\` Coach Card. |
| T-L0-UX-055 | L0 | UX | T1 | FR-§16.0-004 | Requirement acceptance: FR-§16.0-004 | Data receipt showing what was and was not reviewed. |
| T-L0-UT-137 | L0 | UT | T1 | FR-§16.0-005 | Requirement acceptance: FR-§16.0-005 | One positive behavior. |
| T-L0-UT-138 | L0 | UT | T1 | FR-§16.0-006 | Requirement acceptance: FR-§16.0-006 | One primary next-three-games habit. |
| T-L0-UX-056 | L0 | UX | T1 | FR-§16.0-007 | Requirement acceptance: FR-§16.0-007 | Current Habit page with the committed cue. |
| T-L0-UT-139 | L0 | UT | T1 | FR-§16.0-008 | Requirement acceptance: FR-§16.0-008 | Thin habit attempt tracking across later ranked games. |
| T-L0-IT-056 | L0 | IT | T2/T3 | FR-§16.0-009 | Requirement acceptance: FR-§16.0-009 | Server-side \`.rofl\` rendering for one selected window where supported. |
| T-L0-IT-057 | L0 | IT | T2/T3 | FR-§16.0-010 | Requirement acceptance: FR-§16.0-010 | Manual video fallback for render failures or unsupported patches. |
| T-L0-IT-058 | L0 | IT | T2/T3 | FR-§16.0-011 | Requirement acceptance: FR-§16.0-011 | Explicit limited-data and render-failure states. |
| T-L0-UT-140 | L0 | UT | T1 | FR-§16.0-012 | Requirement acceptance: FR-§16.0-012 | Full dashboards. |
| T-L0-UT-141 | L0 | UT | T1 | FR-§16.0-013 | Requirement acceptance: FR-§16.0-013 | Broad report libraries as a primary destination. |
| T-L0-UX-057 | L0 | UX | T1 | FR-§16.0-014 | Requirement acceptance: FR-§16.0-014 | Full-game VOD review. |
| T-L0-UT-142 | L0 | UT | T1 | FR-§16.0-015 | Requirement acceptance: FR-§16.0-015 | Role eligibility is limited to top, jungle, mid, ADC, and support; broad unsupported role analysis remains blocked. |
| T-L0-UT-143 | L0 | UT | T1 | FR-§16.0-016 | Requirement acceptance: FR-§16.0-016 | Standalone coach chat. |
| T-L0-PERF-007 | L0 | PERF | T4 | FR-§16.0-017 | Requirement acceptance: FR-§16.0-017 | Native/local capture. |
| T-L0-CC-028 | L0 | CC | T1 | FR-§16.0-018 | Requirement acceptance: FR-§16.0-018 | Rune import, scouting, overlays, or live advice. |
| T-L0-UX-058 | L0 | UX | T1 | FR-§16.0-019 | Requirement acceptance: FR-§16.0-019 | Visible paid packaging unless the beta is explicitly monetized. |
| T-L0-UT-144 | L0 | UT | T1 | FR-§16.0-020 | Requirement acceptance: FR-§16.0-020 | Internal prototype: Layers 0 through 2 prove the evidence spine and one readable Coach Card. |
| T-L0-CT-021 | L0 | CT | T2/T3 | FR-§16.0-021 | Requirement acceptance: FR-§16.0-021 | First external beta: Layers 0 through 4 plus the role/rank VOD-depth feature track prove review window selection, immediate habit commitment, Current Habit, thin habit attempts, selected-window VOD contract, replay-rendered VOD confirmation where possible, and role/rank-calibrated selected-window coaching across all five roles. |
| T-L0-SEC-040 | L0 | SEC | T2/T3 | FR-§16.0-022 | Requirement acceptance: FR-§16.0-022 | Monetized beta: Layer 5 adds entitlements, credits, billing, upgrade copy, and refund/limited-data policy. |
| T-L0-UX-059 | L0 | UX | T1 | FR-§16.0-023 | Requirement acceptance: FR-§16.0-023 | Chat beta: Layer 6 adds controlled reviewed-moment follow-up, not broad generic chat. |
| T-L0-PERF-008 | L0 | PERF | T4 | FR-§16.0-024 | Requirement acceptance: FR-§16.0-024 | Optional native/local capture beta: only after replay-rendered web VOD demand and local capture/log friction are proven. |
| T-L0-UX-060 | L0 | UX | T1 | FR-§16.0-025 | Requirement acceptance: FR-§16.0-025 | Layers 0-5 are sufficient to build the coherent Reviewed Moment + Habit Beta plus monetized scoped review credits. |
| T-L0-SEC-041 | L0 | SEC | T2/T3 | FR-§16.0-026 | Requirement acceptance: FR-§16.0-026 | Layers 0-5 and the role/rank VOD-depth feature track may define schema stubs, copy placeholders, and quality gates for later capabilities, but must not implement native/local capture, full-game VOD notebooks, full-history chat, broad dashboards, full replay automation, or public share/export polish. |
| T-L0-SEC-042 | L0 | SEC | T2/T3 | FR-§16.0-027 | Requirement acceptance: FR-§16.0-027 | If a Layer 0-5 task does not improve the first reviewed moment, claim-level evidence, Current Habit, selected-window replay/VOD proof, thin habit attempts, privacy/deletion/account ownership, or scoped billing/credits, defer it. |
| T-L0-UX-061 | L0 | UX | T1 | FR-§16.0-028 | Requirement acceptance: FR-§16.0-028 | Layer 5 monetization is allowed to package only review scopes that exist and pass quality/credit gates; it must not sell future native capture, full-game replay rendering, or full chat as available benefits. |
| T-L0-IT-059 | L0 | IT | T2/T3 | FR-§16.0-029 | Requirement acceptance: FR-§16.0-029 | Coach Card completion: eligible match import to published Coach Card. |
| T-L0-IT-060 | L0 | IT | T2/T3 | FR-§16.0-030 | Requirement acceptance: FR-§16.0-030 | Habit activation: user accepts or can restate the next-game cue. |
| T-L0-IT-061 | L0 | IT | T2/T3 | FR-§16.0-031 | Requirement acceptance: FR-§16.0-031 | Replay proof: \`.rofl\` upload attempt rate and successful selected-window render rate. |
| T-L0-UT-145 | L0 | UT | T1 | FR-§16.0-032 | Requirement acceptance: FR-§16.0-032 | Evidence trust: usefulness rating for timeline-only vs \`vod_confirmed\` cards. |
| T-L0-IT-062 | L0 | IT | T2/T3 | FR-§16.0-033 | Requirement acceptance: FR-§16.0-033 | Second-session behavior: user imports at least one later ranked game after committing the habit. |
| T-L0-UT-146 | L0 | UT | T1 | FR-§16.0-034 | Requirement acceptance: FR-§16.0-034 | Habit attempt classification: \`succeeded\`, \`repeated\`, \`not_observed\`, \`unclear\`, or \`needs_vod\`. |
| T-L0-CT-022 | L0 | CT | T2/T3 | FR-§16.0-035 | Requirement acceptance: FR-§16.0-035 | Second-review demand: user requests another review or uploads another replay. |
| T-L0-UT-147 | L0 | UT | T1 | FR-§16.0-036 | Requirement acceptance: FR-§16.0-036 | Quality: user feedback rates findings as \`useful\`, \`wrong\`, \`too_generic\`, \`needs_video\`, or \`not_actionable\`. |
| T-L0-SEC-043 | L0 | SEC | T2/T3 | FR-§16-L0-001 | Requirement acceptance: FR-§16-L0-001 | Set up the web-first repo, local dev, shared schemas, evidence spine, and primary web UI shell. |
| T-L0-UT-148 | L0 | UT | T1 | FR-§16-L0-002 | Requirement acceptance: FR-§16-L0-002 | Monorepo scaffold. |
| T-L0-UT-149 | L0 | UT | T1 | FR-§16-L0-003 | Requirement acceptance: FR-§16-L0-003 | Primary web app shell. |
| T-L0-IT-063 | L0 | IT | T2/T3 | FR-§16-L0-004 | Requirement acceptance: FR-§16-L0-004 | API service shell. |
| T-L0-CT-023 | L0 | CT | T2/T3 | FR-§16-L0-005 | Requirement acceptance: FR-§16-L0-005 | Database schema/migrations. |
| T-L0-IT-064 | L0 | IT | T2/T3 | FR-§16-L0-006 | Requirement acceptance: FR-§16-L0-006 | Local Docker Compose for Postgres and Redis. |
| T-L0-UT-150 | L0 | UT | T1 | FR-§16-L0-007 | Requirement acceptance: FR-§16-L0-007 | Basic auth placeholder. |
| T-L0-SEC-044 | L0 | SEC | T2/T3 | FR-§16-L0-008 | Requirement acceptance: FR-§16-L0-008 | Minimal local UI primitives needed for Review a Game, Coach Card, Current Habit, evidence drawers, and settings/privacy. |
| T-L0-CT-024 | L0 | CT | T2/T3 | FR-§16-L0-009 | Requirement acceptance: FR-§16-L0-009 | Finding, evidence, review window, reviewed moment, report envelope, and quality-check schemas. |
| T-L0-CT-025 | L0 | CT | T2/T3 | FR-§16-L0-010 | Requirement acceptance: FR-§16-L0-010 | Claim-level source/evidence schema, compatibility result schema, and evidence scope fields. |
| T-L0-SEC-045 | L0 | SEC | T2/T3 | FR-§16-L0-011 | Requirement acceptance: FR-§16-L0-011 | Tenant/user isolation primitives. |
| T-L0-IT-065 | L0 | IT | T2/T3 | FR-§16-L0-012 | Requirement acceptance: FR-§16-L0-012 | Source session, lifecycle, lineage, object-storage metadata, and synchronous retrieval-disablement primitives. |
| T-L0-CT-026 | L0 | CT | T2/T3 | FR-§16-L0-013 | Requirement acceptance: FR-§16-L0-013 | Canonical claim support-label enum: \`vod_confirmed\`, \`timeline_supported\`, \`local_log_supported\`, \`stat_inferred\`, \`knowledge_based\`, \`limited_data\`. |
| T-L0-SEC-046 | L0 | SEC | T2/T3 | FR-§16-L0-014 | Requirement acceptance: FR-§16-L0-014 | Minimal model attempt artifact schema with content-bearing artifact deletion/redaction semantics. |
| T-L0-CT-027 | L0 | CT | T2/T3 | FR-§16-L0-015 | Requirement acceptance: FR-§16-L0-015 | Stub schemas for habit, habit attempt, feedback, credits, VOD, local logs, and chat citations may be documented in \`packages/coaching-schema\`, but do not require production tables yet. |
| T-L0-CT-028 | L0 | CT | T2/T3 | FR-§16-L0-016 | Requirement acceptance: FR-§16-L0-016 | \`EvidenceItem\`, \`ClaimEvidenceRef\`, \`CoachingClaim\`, \`CoachingFinding\`, \`ReportEnvelope\`, and \`QualityCheck\` schemas in \`packages/coaching-schema\`. |
| T-L0-SEC-047 | L0 | SEC | T2/T3 | FR-§16-L0-017 | Requirement acceptance: FR-§16-L0-017 | Migrations for users/tenants/source lifecycle/account profiles/account links/manual lookup sessions/matches/raw snapshots/participants/user match subjects/derived metrics/jobs/review windows/reviewed moments/reports/findings/claims/evidence/claim refs/quality  |
| T-L0-UT-151 | L0 | UT | T1 | FR-§16-L0-018 | Requirement acceptance: FR-§16-L0-018 | First Coach Card quality gate skeleton. |
| T-L0-SEC-048 | L0 | SEC | T2/T3 | FR-§16-L0-019 | Requirement acceptance: FR-§16-L0-019 | Basic privacy/delete controls and a data-export request shell for generated reports; polished sharing/export surfaces wait until their layer explicitly ships. |
| T-L0-CC-029 | L0 | CC | T1 | FR-§16-L0-020 | Requirement acceptance: FR-§16-L0-020 | Riot disclaimer visible in product surfaces used by the MVP. |
| T-L1-UX-016 | L1 | UX | T1 | FR-§16-L1-001 | Requirement acceptance: FR-§16-L1-001 | Import ranked matches and identify role-specific review windows for top, jungle, mid, ADC, and support. |
| T-L1-CC-008 | L1 | CC | T1 | FR-§16-L1-002 | Requirement acceptance: FR-§16-L1-002 | Manual Riot ID lookup preview clearly labeled as unverified. |
| T-L1-SEC-010 | L1 | SEC | T2/T3 | FR-§16-L1-003 | Requirement acceptance: FR-§16-L1-003 | Manual lookup sessions with short retention and no durable ownership claims. |
| T-L1-CC-009 | L1 | CC | T1 | FR-§16-L1-004 | Requirement acceptance: FR-§16-L1-004 | Riot account profile table separated from user account link verification. |
| T-L1-SEC-011 | L1 | SEC | T2/T3 | FR-§16-L1-005 | Requirement acceptance: FR-§16-L1-005 | User match subject table with ownership, memory, chat, and share eligibility flags. |
| T-L1-UX-017 | L1 | UX | T1 | FR-§16-L1-006 | Requirement acceptance: FR-§16-L1-006 | PUUID resolution. |
| T-L1-IT-006 | L1 | IT | T2/T3 | FR-§16-L1-007 | Requirement acceptance: FR-§16-L1-007 | Match list import. |
| T-L1-IT-007 | L1 | IT | T2/T3 | FR-§16-L1-008 | Requirement acceptance: FR-§16-L1-008 | Match detail/timeline storage. |
| T-L1-UT-073 | L1 | UT | T1 | FR-§16-L1-009 | Requirement acceptance: FR-§16-L1-009 | Immutable raw match/timeline snapshots stored by hash. |
| T-L1-UT-074 | L1 | UT | T1 | FR-§16-L1-010 | Requirement acceptance: FR-§16-L1-010 | Normalized match and participant rows. |
| T-L1-UT-075 | L1 | UT | T1 | FR-§16-L1-011 | Requirement acceptance: FR-§16-L1-011 | Narrow derived metrics for citation-worthy metrics, plus evidence items for deaths, objectives, item completions where available, and CS phase metrics. |
| T-L1-UT-076 | L1 | UT | T1 | FR-§16-L1-012 | Requirement acceptance: FR-§16-L1-012 | Compact eligible match picker. |
| T-L1-UX-018 | L1 | UX | T1 | FR-§16-L1-013 | Requirement acceptance: FR-§16-L1-013 | Supporting match detail drawer only where it helps explain the selected review window. |
| T-L1-UT-077 | L1 | UT | T1 | FR-§16-L1-014 | Requirement acceptance: FR-§16-L1-014 | Ranked role match filter. |
| T-L1-UX-019 | L1 | UX | T1 | FR-§16-L1-015 | Requirement acceptance: FR-§16-L1-015 | Candidate review-window selector for deaths, objective setup, resets, farm-drop windows, and major swings. |
| T-L1-UT-078 | L1 | UT | T1 | FR-§16-L1-016 | Requirement acceptance: FR-§16-L1-016 | Prototype limits that prevent manual lookup from creating durable mistake memory, private chat, paid account history, or account-ownership claims. |
| T-L2-CC-020 | L2 | CC | T1 | FR-§16-L2-001 | Requirement acceptance: FR-§16-L2-001 | Generate one evidence-backed Coach Card from Riot data that gives the user one specific next-game cue without pretending to see video. |
| T-L2-UX-081 | L2 | UX | T1 | FR-§16-L2-002 | Requirement acceptance: FR-§16-L2-002 | The first screen must show coach verdict, next-three-games habit, reviewed moment, evidence-backed positive behavior, support label, and limitations before any chart, tab, locked section, or secondary finding. |
| T-L2-UX-082 | L2 | UX | T1 | FR-§16-L2-003 | Requirement acceptance: FR-§16-L2-003 | Do not make major claims about wave state, spacing, exact positioning, mechanics, target selection, player intent, teammate intent, enemy intent, or hidden jungle pathing unless later compatible evidence supports them. Camera/map-awareness, screen-attention, a |
| T-L2-CT-009 | L2 | CT | T2/T3 | FR-§16-L2-004 | Requirement acceptance: FR-§16-L2-004 | Report schema. |
| T-L2-CT-010 | L2 | CT | T2/T3 | FR-§16-L2-005 | Requirement acceptance: FR-§16-L2-005 | Reviewed moment schema. |
| T-L2-CT-011 | L2 | CT | T2/T3 | FR-§16-L2-006 | Requirement acceptance: FR-§16-L2-006 | Review window schema. |
| T-L2-UT-339 | L2 | UT | T1 | FR-§16-L2-007 | Requirement acceptance: FR-§16-L2-007 | Basic stat/timeline analysis. |
| T-L2-UT-340 | L2 | UT | T1 | FR-§16-L2-008 | Requirement acceptance: FR-§16-L2-008 | CS/min phase tracker. |
| T-L2-UX-083 | L2 | UX | T1 | FR-§16-L2-009 | Requirement acceptance: FR-§16-L2-009 | First build/rune/matchup notes only when they directly affect the reviewed moment. |
| T-L2-IT-023 | L2 | IT | T2/T3 | FR-§16-L2-010 | Requirement acceptance: FR-§16-L2-010 | First short role-specific job-to-be-done / win-condition note with confidence label. |
| T-L2-UT-341 | L2 | UT | T1 | FR-§16-L2-011 | Requirement acceptance: FR-§16-L2-011 | Deterministic timeline candidate claims before model synthesis. |
| T-L2-CT-012 | L2 | CT | T2/T3 | FR-§16-L2-012 | Requirement acceptance: FR-§16-L2-012 | Claim-level schema and validator. |
| T-L2-UT-342 | L2 | UT | T1 | FR-§16-L2-013 | Requirement acceptance: FR-§16-L2-013 | Source/claim compatibility matrix for timeline-only analysis. |
| T-L2-UT-343 | L2 | UT | T1 | FR-§16-L2-014 | Requirement acceptance: FR-§16-L2-014 | One major improvement. |
| T-L2-UT-344 | L2 | UT | T1 | FR-§16-L2-015 | Requirement acceptance: FR-§16-L2-015 | Positive feedback section. |
| T-L2-UT-345 | L2 | UT | T1 | FR-§16-L2-016 | Requirement acceptance: FR-§16-L2-016 | Support/confidence labels on claim-level findings. |
| T-L2-UT-346 | L2 | UT | T1 | FR-§16-L2-017 | Requirement acceptance: FR-§16-L2-017 | Major findings stored as \`coaching_findings\` rows with major assertions stored as \`coaching_claims\`. |
| T-L2-UT-347 | L2 | UT | T1 | FR-§16-L2-018 | Requirement acceptance: FR-§16-L2-018 | Claim-level citations stored through \`evidence_items\` and \`claim_evidence_refs\`; \`finding_evidence_refs\` may remain a summary convenience. |
| T-L2-UT-348 | L2 | UT | T1 | FR-§16-L2-019 | Requirement acceptance: FR-§16-L2-019 | Report JSON references finding IDs and claim IDs. |
| T-L2-UT-349 | L2 | UT | T1 | FR-§16-L2-020 | Requirement acceptance: FR-§16-L2-020 | Quality checks block publication when a major finding lacks primary evidence. |
| T-L2-CC-021 | L2 | CC | T1 | FR-§16-L2-021 | Requirement acceptance: FR-§16-L2-021 | Quality checks also block or revise generic prose, missing positive behavior, missing next-game habit, unsupported visual/hidden-information claims, live-advice language, and role/rank mismatches. |
| T-L2-UT-350 | L2 | UT | T1 | FR-§16-L2-022 | Requirement acceptance: FR-§16-L2-022 | Publication blocked when model output introduces uncited facts not present in candidate claims or evidence items. |
| T-L2-CT-013 | L2 | CT | T2/T3 | FR-§16-L2-023 | Requirement acceptance: FR-§16-L2-023 | One primary next-game habit stored in the report payload. |
| T-L2-UX-084 | L2 | UX | T1 | FR-§16-L2-024 | Requirement acceptance: FR-§16-L2-024 | Habit commitment CTA that sends the user to Current Habit immediately after the Coach Card. |
| T-L2-IT-024 | L2 | IT | T2/T3 | FR-§16-L2-025 | Requirement acceptance: FR-§16-L2-025 | Current Habit shell may display the report-embedded habit before persistent habit attempts exist. |
| T-L2-UX-085 | L2 | UX | T1 | FR-§16-L2-026 | Requirement acceptance: FR-§16-L2-026 | Coach Card page UI. |
| T-L2.5-UT-014 | L2.5 | UT | T1 | FR-§16-L2.5-001 | Requirement acceptance: FR-§16-L2.5-001 | Add the Current Habit shell and internal usage/entitlement scaffolding without turning the first experience into a paywall or pricing funnel. |
| T-L2.5-UX-014 | L2.5 | UX | T1 | FR-§16-L2.5-002 | Requirement acceptance: FR-§16-L2.5-002 | First-run onboarding. |
| T-L2.5-UX-015 | L2.5 | UX | T1 | FR-§16-L2.5-003 | Requirement acceptance: FR-§16-L2.5-003 | Current Habit page shell. |
| T-L2.5-UT-015 | L2.5 | UT | T1 | FR-§16-L2.5-004 | Requirement acceptance: FR-§16-L2.5-004 | Report entitlement snapshots. |
| T-L2.5-UT-016 | L2.5 | UT | T1 | FR-§16-L2.5-005 | Requirement acceptance: FR-§16-L2.5-005 | Usage events. |
| T-L2.5-UT-017 | L2.5 | UT | T1 | FR-§16-L2.5-006 | Requirement acceptance: FR-§16-L2.5-006 | Internal feature flags for Free/Core/VOD depth. |
| T-L2.5-UX-016 | L2.5 | UX | T1 | FR-§16-L2.5-007 | Requirement acceptance: FR-§16-L2.5-007 | Missing-evidence copy primitives. |
| T-L2.5-UX-017 | L2.5 | UX | T1 | FR-§16-L2.5-008 | Requirement acceptance: FR-§16-L2.5-008 | Locked-section previews. |
| T-L2.5-UT-018 | L2.5 | UT | T1 | FR-§16-L2.5-009 | Requirement acceptance: FR-§16-L2.5-009 | Public upgrade prompts. |
| T-L2.5-SEC-001 | L2.5 | SEC | T2/T3 | FR-§16-L2.5-010 | Requirement acceptance: FR-§16-L2.5-010 | Billing placeholder UI. |
| T-L2.5-UX-018 | L2.5 | UX | T1 | FR-§16-L2.5-011 | Requirement acceptance: FR-§16-L2.5-011 | Provisional review-unit messaging that maps to future VOD credits. |
| T-L2.5-UX-019 | L2.5 | UX | T1 | FR-§16-L2.5-012 | Requirement acceptance: FR-§16-L2.5-012 | Visible upgrade prompts should not appear before the user has received a complete useful Coach Card and before the VOD path has real success/failure states. |
| T-L2.5-UX-020 | L2.5 | UX | T1 | FR-§16-L2.5-013 | Requirement acceptance: FR-§16-L2.5-013 | Layer 2.5b is not a full shipping layer by itself. Its visible packaging pieces become the explicit Layer 3.5 once Layer 3B has produced trustworthy VOD success/failure states. |
| T-L2.5-UT-019 | L2.5 | UT | T1 | FR-§16-L2.5-014 | Requirement acceptance: FR-§16-L2.5-014 | Free Coach Memo / Coach Card format. |
| T-L2.5-UX-021 | L2.5 | UX | T1 | FR-§16-L2.5-015 | Requirement acceptance: FR-§16-L2.5-015 | Core Habit Coach continuity-focused Coach Card/report format. |
| T-L2.5-UX-022 | L2.5 | UX | T1 | FR-§16-L2.5-016 | Requirement acceptance: FR-§16-L2.5-016 | First-run onboarding flow and sample Coach Card state. |
| T-L2.5-UX-023 | L2.5 | UX | T1 | FR-§16-L2.5-017 | Requirement acceptance: FR-§16-L2.5-017 | Current Habit page shell that can display the report-embedded primary habit; persistent habit attempts wait until Layer 4. |
| T-L2.5-UT-020 | L2.5 | UT | T1 | FR-§16-L2.5-018 | Requirement acceptance: FR-§16-L2.5-018 | Report entitlement snapshot model. |
| T-L2.5-UX-024 | L2.5 | UX | T1 | FR-§16-L2.5-019 | Requirement acceptance: FR-§16-L2.5-019 | Locked-section preview components only after Layer 3B render canary proof and Layer 3.5 visible packaging begins. |
| T-L2.5-UX-025 | L2.5 | UX | T1 | FR-§16-L2.5-020 | Requirement acceptance: FR-§16-L2.5-020 | Usage event tracking for free Coach Cards, Core Habit Coach depth/continuity, and provisional review-unit placeholders; real VOD credits and paid enforcement wait until Layer 5. |
| T-L2.5-SEC-002 | L2.5 | SEC | T2/T3 | FR-§16-L2.5-021 | Requirement acceptance: FR-§16-L2.5-021 | Billing/upgrade placeholder UI without full Stripe integration only when monetized beta or Layer 3.5 visible packaging begins. |
| T-L2.5-UX-026 | L2.5 | UX | T1 | FR-§16-L2.5-022 | Requirement acceptance: FR-§16-L2.5-022 | Plain upgrade copy tied to missing evidence, mistake memory, chat, and VOD credits after it can point to real states. |
| T-L2.5-UX-027 | L2.5 | UX | T1 | FR-§16-L2.5-023 | Requirement acceptance: FR-§16-L2.5-023 | Provisional private-beta review units that can later map cleanly to paid VOD credits. |
| T-L3A-SEC-025 | L3A | SEC | T2/T3 | FR-§16-L3A-001 | Requirement acceptance: FR-§16-L3A-001 | Build the durable VOD/replay contract, object-storage workflow, state machines, consent, probe, selected-window segment, evidence, and review-unit hold semantics without depending on render-host success. |
| T-L3A-IT-036 | L3A | IT | T2/T3 | FR-§16-L3A-002 | Requirement acceptance: FR-§16-L3A-002 | Full-game rendering. |
| T-L3A-UX-039 | L3A | UX | T1 | FR-§16-L3A-003 | Requirement acceptance: FR-§16-L3A-003 | Multiple rendered windows per review. |
| T-L3A-UT-094 | L3A | UT | T1 | FR-§16-L3A-004 | Requirement acceptance: FR-§16-L3A-004 | Role-phase VOD packages. |
| T-L3A-UT-095 | L3A | UT | T1 | FR-§16-L3A-005 | Requirement acceptance: FR-§16-L3A-005 | Clip library. |
| T-L3A-SEC-026 | L3A | SEC | T2/T3 | FR-§16-L3A-006 | Requirement acceptance: FR-§16-L3A-006 | Sharing/export polish. |
| T-L3A-UT-096 | L3A | UT | T1 | FR-§16-L3A-007 | Requirement acceptance: FR-§16-L3A-007 | Audio processing. |
| T-L3A-UT-097 | L3A | UT | T1 | FR-§16-L3A-008 | Requirement acceptance: FR-§16-L3A-008 | Timestamp-aware chat. |
| T-L3A-UX-040 | L3A | UX | T1 | FR-§16-L3A-009 | Requirement acceptance: FR-§16-L3A-009 | \`.rofl\` replay selection/upload UI with fallback video upload for selected-window processing. |
| T-L3A-UT-098 | L3A | UT | T1 | FR-§16-L3A-010 | Requirement acceptance: FR-§16-L3A-010 | Replay asset model. |
| T-L3A-IT-037 | L3A | IT | T2/T3 | FR-§16-L3A-011 | Requirement acceptance: FR-§16-L3A-011 | Replay render job model. |
| T-L3A-UT-099 | L3A | UT | T1 | FR-§16-L3A-012 | Requirement acceptance: FR-§16-L3A-012 | VOD asset model. |
| T-L3A-IT-038 | L3A | IT | T2/T3 | FR-§16-L3A-013 | Requirement acceptance: FR-§16-L3A-013 | VOD analysis job model. |
| T-L3A-UT-100 | L3A | UT | T1 | FR-§16-L3A-014 | Requirement acceptance: FR-§16-L3A-014 | VOD segment model. |
| T-L3A-UX-041 | L3A | UX | T1 | FR-§16-L3A-015 | Requirement acceptance: FR-§16-L3A-015 | Signed upload flow for \`.rofl\` and fallback video. |
| T-L3A-CC-010 | L3A | CC | T1 | FR-§16-L3A-016 | Requirement acceptance: FR-§16-L3A-016 | Private object storage with checksums, short-lived signed URLs, retention, deletion propagation, and no public bucket ACLs. |
| T-L3A-CT-017 | L3A | CT | T2/T3 | FR-§16-L3A-017 | Requirement acceptance: FR-§16-L3A-017 | Render status APIs and host-portable worker lease contract. |
| T-L3A-IT-039 | L3A | IT | T2/T3 | FR-§16-L3A-018 | Requirement acceptance: FR-§16-L3A-018 | Fallback video upload path for pipeline validation and unsupported render cases. |
| T-L3A-UX-042 | L3A | UX | T1 | FR-§16-L3A-019 | Requirement acceptance: FR-§16-L3A-019 | Review-window selection. |
| T-L3A-IT-040 | L3A | IT | T2/T3 | FR-§16-L3A-020 | Requirement acceptance: FR-§16-L3A-020 | Video metadata worker and FFmpeg probe for rendered or uploaded videos. |
| T-L3A-IT-041 | L3A | IT | T2/T3 | FR-§16-L3A-021 | Requirement acceptance: FR-§16-L3A-021 | Separate replay-asset, replay-render-job, VOD-asset, VOD-analysis-job, and segment state machines. |
| T-L3A-SEC-027 | L3A | SEC | T2/T3 | FR-§16-L3A-022 | Requirement acceptance: FR-§16-L3A-022 | Deterministic segment keys and segment-level retry behavior. |
| T-L3A-UT-101 | L3A | UT | T1 | FR-§16-L3A-023 | Requirement acceptance: FR-§16-L3A-023 | Video-time to game-time alignment fields, alignment status, citation mode, and confidence. |
| T-L3A-UT-102 | L3A | UT | T1 | FR-§16-L3A-024 | Requirement acceptance: FR-§16-L3A-024 | Segment extraction for selected window only. |
| T-L3A-UT-103 | L3A | UT | T1 | FR-§16-L3A-025 | Requirement acceptance: FR-§16-L3A-025 | Segment observations stored as \`evidence_items\`. |
| T-L3A-UT-104 | L3A | UT | T1 | FR-§16-L3A-026 | Requirement acceptance: FR-§16-L3A-026 | VOD observations include evidence scope, player visibility, camera perspective, and whether the source can support camera-awareness claims. |
| T-L3A-UX-043 | L3A | UX | T1 | FR-§16-L3A-027 | Requirement acceptance: FR-§16-L3A-027 | Evidence drawer with clip timestamp, support label, alignment/limitation copy, and private-by-default controls. |
| T-L3A-CT-018 | L3A | CT | T2/T3 | FR-§16-L3A-028 | Requirement acceptance: FR-§16-L3A-028 | Partial/limited result acceptance and review-unit restoration semantics. |
| T-L3A-SEC-028 | L3A | SEC | T2/T3 | FR-§16-L3A-029 | Requirement acceptance: FR-§16-L3A-029 | VOD upload consent, retention controls, private-by-default assets, deletion propagation, and redacted sharing flow. |
| T-L3A-SEC-029 | L3A | SEC | T2/T3 | FR-§16-L3A-030 | Requirement acceptance: FR-§16-L3A-030 | VOD/replay deletion synchronously revokes signed URLs, share links, VOD-derived evidence, VOD-derived chunks, and VOD-derived memory eligibility before asynchronous hard deletion. |
| T-L3B-UX-023 | L3B | UX | T1 | FR-§16-L3B-001 | Requirement acceptance: FR-§16-L3B-001 | Prove that a user can upload a recent \`.rofl\`, the backend can render one selected review window, and the Coach Card can be visually confirmed or honestly left timeline-only without losing trust. |
| T-L3B-UT-016 | L3B | UT | T1 | FR-§16-L3B-002 | Requirement acceptance: FR-§16-L3B-002 | One platform/region first, preferably the founder or earliest private beta region. |
| T-L3B-UT-017 | L3B | UT | T1 | FR-§16-L3B-003 | Requirement acceptance: FR-§16-L3B-003 | Current patch only. |
| T-L3B-CT-008 | L3B | CT | T2/T3 | FR-§16-L3B-004 | Requirement acceptance: FR-§16-L3B-004 | One render environment image/version active at a time. |
| T-L3B-UT-018 | L3B | UT | T1 | FR-§16-L3B-005 | Requirement acceptance: FR-§16-L3B-005 | One target participant. |
| T-L3B-IT-019 | L3B | IT | T2/T3 | FR-§16-L3B-006 | Requirement acceptance: FR-§16-L3B-006 | Render one selected window only. |
| T-L3B-UT-019 | L3B | UT | T1 | FR-§16-L3B-007 | Requirement acceptance: FR-§16-L3B-007 | One supported environment family. |
| T-L3B-UT-020 | L3B | UT | T1 | FR-§16-L3B-008 | Requirement acceptance: FR-§16-L3B-008 | Support only explicitly compatible patches/client environments. |
| T-L3B-UX-024 | L3B | UX | T1 | FR-§16-L3B-009 | Requirement acceptance: FR-§16-L3B-009 | Use one cost-controlled render profile, initially 720p/30fps WebM first, with MP4 remux/transcode only if product compatibility requires it. |
| T-L3B-PERF-014 | L3B | PERF | T4 | FR-§16-L3B-010 | Requirement acceptance: FR-§16-L3B-010 | Hard concurrency cap. |
| T-L3B-UT-021 | L3B | UT | T1 | FR-§16-L3B-011 | Requirement acceptance: FR-§16-L3B-011 | No audio by default. |
| T-L3B-UT-022 | L3B | UT | T1 | FR-§16-L3B-012 | Requirement acceptance: FR-§16-L3B-012 | Do not promise instant processing. |
| T-L3B-CT-009 | L3B | CT | T2/T3 | FR-§16-L3B-013 | Requirement acceptance: FR-§16-L3B-013 | Do not consume paid credits or provisional review units for technical failures, and consume only after quality passes or the user accepts a limited result. |
| T-L3B-UT-023 | L3B | UT | T1 | FR-§16-L3B-014 | Requirement acceptance: FR-§16-L3B-014 | Do not label a claim \`vod_confirmed\` unless the clip visibly supports that claim and alignment confidence is sufficient. |
| T-L3B-IT-020 | L3B | IT | T2/T3 | FR-§16-L3B-015 | Requirement acceptance: FR-§16-L3B-015 | No full-game rendering, multi-window bundles, old-patch replay archive, or public SLA promise. |
| T-L3B-UX-025 | L3B | UX | T1 | FR-§16-L3B-016 | Requirement acceptance: FR-§16-L3B-016 | Private beta copy must say replay rendering is in beta, render failures restore the review unit, and fallback video is optional. |
| T-L3B-IT-021 | L3B | IT | T2/T3 | FR-§16-L3B-017 | Requirement acceptance: FR-§16-L3B-017 | Render success rate by current patch and environment. |
| T-L3B-PERF-015 | L3B | PERF | T4 | FR-§16-L3B-018 | Requirement acceptance: FR-§16-L3B-018 | Median render queue age. |
| T-L3B-PERF-016 | L3B | PERF | T4 | FR-§16-L3B-019 | Requirement acceptance: FR-§16-L3B-019 | Median render wall-clock time per clip second. |
| T-L3B-UT-024 | L3B | UT | T1 | FR-§16-L3B-020 | Requirement acceptance: FR-§16-L3B-020 | Alignment confidence distribution. |
| T-L3B-UT-025 | L3B | UT | T1 | FR-§16-L3B-021 | Requirement acceptance: FR-§16-L3B-021 | Failure-code distribution. |
| T-L3B-UX-026 | L3B | UX | T1 | FR-§16-L3B-022 | Requirement acceptance: FR-§16-L3B-022 | Percentage of jobs requiring fallback video. |
| T-L3B-IT-022 | L3B | IT | T2/T3 | FR-§16-L3B-023 | Requirement acceptance: FR-§16-L3B-023 | Percentage of reports downgraded to \`limited_data\` despite render success. |
| T-L3B-UT-026 | L3B | UT | T1 | FR-§16-L3B-024 | Requirement acceptance: FR-§16-L3B-024 | User usefulness rating for the \`vod_confirmed\` or VOD-limited finding. |
| T-L3B-E2E-001 | L3B | E2E | T4 | FR-§16-L3B-025 | Requirement acceptance: FR-§16-L3B-025 | Successful behavior across at least one patch rollover before public expansion. |
| T-L3B-IT-023 | L3B | IT | T2/T3 | FR-§16-L3B-026 | Requirement acceptance: FR-§16-L3B-026 | Server-side replay render job orchestration. |
| T-L3B-IT-024 | L3B | IT | T2/T3 | FR-§16-L3B-027 | Requirement acceptance: FR-§16-L3B-027 | Render worker pool/environment plan. |
| T-L3B-UT-027 | L3B | UT | T1 | FR-§16-L3B-028 | Requirement acceptance: FR-§16-L3B-028 | Patch/client compatibility detection. |
| T-L3B-IT-025 | L3B | IT | T2/T3 | FR-§16-L3B-029 | Requirement acceptance: FR-§16-L3B-029 | Replay-control readiness check inside render workers. |
| T-L3B-IT-026 | L3B | IT | T2/T3 | FR-§16-L3B-030 | Requirement acceptance: FR-§16-L3B-030 | Server-side \`.rofl\` launch and selected-window render control. |
| T-L3B-IT-027 | L3B | IT | T2/T3 | FR-§16-L3B-031 | Requirement acceptance: FR-§16-L3B-031 | WebM/MP4 rendered output upload to private object storage. |
| T-L3B-UX-027 | L3B | UX | T1 | FR-§16-L3B-032 | Requirement acceptance: FR-§16-L3B-032 | Render worker capability registration, lease acquisition, heartbeat, lease expiry, and phase-level status events. |
| T-L3B-CT-010 | L3B | CT | T2/T3 | FR-§16-L3B-033 | Requirement acceptance: FR-§16-L3B-033 | Required render failure enum and user-visible message mapping. |
| T-L3B-PERF-017 | L3B | PERF | T4 | FR-§16-L3B-034 | Requirement acceptance: FR-§16-L3B-034 | Render failure states for unsupported patch, capacity unavailable, Replay API unavailable, render failure, user cancel, policy/client blocks, and low alignment confidence. |
| T-L3B-UX-028 | L3B | UX | T1 | FR-§16-L3B-035 | Requirement acceptance: FR-§16-L3B-035 | Fallback video upload UI for the same selected-window review scope. |
| T-L3B-UT-028 | L3B | UT | T1 | FR-§16-L3B-036 | Requirement acceptance: FR-§16-L3B-036 | \`vod_confirmed\` claims written into canonical \`coaching_claims\` under \`coaching_findings\`. |
| T-L3B-UT-029 | L3B | UT | T1 | FR-§16-L3B-037 | Requirement acceptance: FR-§16-L3B-037 | VOD claim-level compatibility validator so replay-world VOD does not become player-POV evidence. |
| T-L3B-E2E-002 | L3B | E2E | T4 | FR-§16-L3B-038 | Requirement acceptance: FR-§16-L3B-038 | \`needs_more_context\`, \`completed_partial\`, and \`limited_data\` outcomes with explicit acceptance/refund behavior. |
| T-L3B-UT-030 | L3B | UT | T1 | FR-§16-L3B-039 | Requirement acceptance: FR-§16-L3B-039 | VOD coaching claims are marked memory-eligible through canonical \`coaching_claims\`/\`coaching_findings\`; actual mistake-pattern occurrence writes begin in Layer 4. |
| T-L3B-IT-028 | L3B | IT | T2/T3 | FR-§16-L3B-040 | Requirement acceptance: FR-§16-L3B-040 | Patch-rollover render test before public expansion. |
| T-L3.5-UX-001 | L3.5 | UX | T1 | FR-§16-L3.5-001 | Requirement acceptance: FR-§16-L3.5-001 | Introduce missing-evidence upgrade copy, locked-preview states, and review-unit messaging only after the selected-window VOD pipeline and replay-render canary can honestly explain success, failure, fallback, and limited-data outcomes. |
| T-L3.5-UT-001 | L3.5 | UT | T1 | FR-§16-L3.5-002 | Requirement acceptance: FR-§16-L3.5-002 | Stripe checkout. |
| T-L3.5-UT-002 | L3.5 | UT | T1 | FR-§16-L3.5-003 | Requirement acceptance: FR-§16-L3.5-003 | Paid credit consumption. |
| T-L3.5-IT-001 | L3.5 | IT | T2/T3 | FR-§16-L3.5-004 | Requirement acceptance: FR-§16-L3.5-004 | Public promise of broad replay-render availability. |
| T-L3.5-SEC-001 | L3.5 | SEC | T2/T3 | FR-§16-L3.5-005 | Requirement acceptance: FR-§16-L3.5-005 | Full billing navigation as a primary destination. |
| T-L3.5-UX-002 | L3.5 | UX | T1 | FR-§16-L3.5-006 | Requirement acceptance: FR-§16-L3.5-006 | Upgrade-first onboarding. |
| T-L3.5-UX-003 | L3.5 | UX | T1 | FR-§16-L3.5-007 | Requirement acceptance: FR-§16-L3.5-007 | Missing-evidence CTAs backed by real states: |
| T-L3.5-UT-003 | L3.5 | UT | T1 | FR-§16-L3.5-008 | Requirement acceptance: FR-§16-L3.5-008 | \`timeline_supported\` finding that needs visual confirmation. |
| T-L3.5-UT-004 | L3.5 | UT | T1 | FR-§16-L3.5-009 | Requirement acceptance: FR-§16-L3.5-009 | \`stat_inferred\` finding that needs VOD before becoming decisive. |
| T-L3.5-PERF-001 | L3.5 | PERF | T4 | FR-§16-L3.5-010 | Requirement acceptance: FR-§16-L3.5-010 | replay render unavailable because of unsupported patch, capacity, policy/client block, or low alignment. |
| T-L3.5-UX-004 | L3.5 | UX | T1 | FR-§16-L3.5-011 | Requirement acceptance: FR-§16-L3.5-011 | player-POV evidence needed for camera/screen/cursor claims. |
| T-L3.5-UX-005 | L3.5 | UX | T1 | FR-§16-L3.5-012 | Requirement acceptance: FR-§16-L3.5-012 | Locked-preview components for deeper reviewed moments, VOD confirmation, mistake continuity, and controlled follow-up, but only below the complete Coach Card and habit. |
| T-L3.5-UX-006 | L3.5 | UX | T1 | FR-§16-L3.5-013 | Requirement acceptance: FR-§16-L3.5-013 | Provisional review-unit copy that matches Layer 3A/3B hold, release, partial-acceptance, and fallback behavior. |
| T-L3.5-UX-007 | L3.5 | UX | T1 | FR-§16-L3.5-014 | Requirement acceptance: FR-§16-L3.5-014 | Upgrade language that sells proof, precision, continuity, or controlled follow-up without saying the timeline Coach Card was not a real review. |
| T-L3.5-UX-008 | L3.5 | UX | T1 | FR-§16-L3.5-015 | Requirement acceptance: FR-§16-L3.5-015 | Product analytics for which evidence gaps naturally trigger replay upload, fallback video upload, second review demand, or Core continuity interest. |
| T-L3.5-UX-009 | L3.5 | UX | T1 | FR-§16-L3.5-016 | Requirement acceptance: FR-§16-L3.5-016 | The first Free/early experience must still end with a useful habit, not a locked preview. |
| T-L3.5-CC-001 | L3.5 | CC | T1 | FR-§16-L3.5-017 | Requirement acceptance: FR-§16-L3.5-017 | "Unlock the real review" and similar copy is forbidden. |
| T-L3.5-UX-010 | L3.5 | UX | T1 | FR-§16-L3.5-018 | Requirement acceptance: FR-§16-L3.5-018 | Public VOD CTAs stay scoped to selected-window visual confirmation until render reliability, patch rollover, and cost gates support broader promises. |
| T-L3.5-SEC-002 | L3.5 | SEC | T2/T3 | FR-§16-L3.5-019 | Requirement acceptance: FR-§16-L3.5-019 | Billing/Stripe integration and paid credit enforcement wait until Layer 5. |
| T-L4-UT-126 | L4 | UT | T1 | FR-§16-L4-001 | Requirement acceptance: FR-§16-L4-001 | Make the product feel like a coach over repeated games by tracking one active habit across the next three ranked games. Full pattern promotion can mature after the attempt loop works. |
| T-L4-UT-127 | L4 | UT | T1 | FR-§16-L4-002 | Requirement acceptance: FR-§16-L4-002 | Initial ranked role mistake categories. |
| T-L4-IT-009 | L4 | IT | T2/T3 | FR-§16-L4-003 | Requirement acceptance: FR-§16-L4-003 | Thin habit assignment persistence. |
| T-L4-UT-128 | L4 | UT | T1 | FR-§16-L4-004 | Requirement acceptance: FR-§16-L4-004 | Habit attempt status across the next three ranked games: \`not_observed\`, \`succeeded\`, \`repeated\`, \`unclear\`, \`needs_vod\`. |
| T-L4-UT-129 | L4 | UT | T1 | FR-§16-L4-005 | Requirement acceptance: FR-§16-L4-005 | Basic finding feedback: \`useful\`, \`obvious\`, \`wrong\`, \`too_generic\`, \`needs_video\`, \`not_actionable\`. |
| T-L4-UT-130 | L4 | UT | T1 | FR-§16-L4-006 | Requirement acceptance: FR-§16-L4-006 | Initial mistake pattern normalization for role-specific beta patterns across top, jungle, mid, ADC, and support. |
| T-L4-UT-131 | L4 | UT | T1 | FR-§16-L4-007 | Requirement acceptance: FR-§16-L4-007 | Pattern promotion only after evidence thresholds are met. |
| T-L4-IT-010 | L4 | IT | T2/T3 | FR-§16-L4-008 | Requirement acceptance: FR-§16-L4-008 | Persistent \`practice_habits\`, \`habit_attempts\`, and \`user_feedback_on_findings\`. |
| T-L4-UT-132 | L4 | UT | T1 | FR-§16-L4-009 | Requirement acceptance: FR-§16-L4-009 | Promotion of memory-eligible \`coaching_claims\`/\`coaching_findings\`, including timeline-only and \`vod_confirmed\` findings, into \`mistake_pattern_occurrences\` only after evidence thresholds pass. |
| T-L4-SEC-012 | L4 | SEC | T2/T3 | FR-§16-L4-010 | Requirement acceptance: FR-§16-L4-010 | Exact occurrence weights, promotion thresholds, \`stat_inferred\` caps, \`limited_data\` caps, dispute rules, and source-deletion recalculation. |
| T-L4-UT-133 | L4 | UT | T1 | FR-§16-L4-011 | Requirement acceptance: FR-§16-L4-011 | Separate \`one_game_focus_habit\` from durable recurring patterns. |
| T-L4-UT-134 | L4 | UT | T1 | FR-§16-L4-012 | Requirement acceptance: FR-§16-L4-012 | Current focus habit. |
| T-L4-UT-135 | L4 | UT | T1 | FR-§16-L4-013 | Requirement acceptance: FR-§16-L4-013 | Habit attempts across the next three ranked games. |
| T-L4-UT-136 | L4 | UT | T1 | FR-§16-L4-014 | Requirement acceptance: FR-§16-L4-014 | Report quality gates. |
| T-L4-UX-022 | L4 | UX | T1 | FR-§16-L4-015 | Requirement acceptance: FR-§16-L4-015 | Current Habit page remains the primary post-review destination. |
| T-L4-UT-137 | L4 | UT | T1 | FR-§16-L4-016 | Requirement acceptance: FR-§16-L4-016 | Broad progress dashboard, trend charts, drill plans, weekly notes, cross-role aggregation, and full strength-pattern promotion are deferred. |
| T-L4-UT-138 | L4 | UT | T1 | FR-§16-L4-017 | Requirement acceptance: FR-§16-L4-017 | Memory context available to future reports and controlled chat as cited pattern evidence, not as uncited model memory. |
| T-L4-UT-139 | L4 | UT | T1 | FR-§16-L4-018 | Requirement acceptance: FR-§16-L4-018 | Verified account-linking gate for production saved profiles, or an approved alternative ownership-verification model. |
| T-L4-CC-004 | L4 | CC | T1 | FR-§16-L4-019 | Requirement acceptance: FR-§16-L4-019 | Manual-preview findings are not eligible for pattern occurrence writes, active habits, private reviewed-history chat, account-linked paid history, or shareable progress profiles. |
| T-L4-SEC-013 | L4 | SEC | T2/T3 | FR-§16-L4-020 | Requirement acceptance: FR-§16-L4-020 | Mistake memory evidence inspection, archive/reset, export, and source-deletion propagation. |
| T-L5-UX-080 | L5 | UX | T1 | FR-§16-L5-001 | Requirement acceptance: FR-§16-L5-001 | Turn the entitlement scaffolding into real subscription tiers, VOD credits, and processing-cost controls before expensive review and chat usage expands publicly. |
| T-L5-UT-082 | L5 | UT | T1 | FR-§16-L5-002 | Requirement acceptance: FR-§16-L5-002 | Free Coach Memo limits. |
| T-L5-UT-083 | L5 | UT | T1 | FR-§16-L5-003 | Requirement acceptance: FR-§16-L5-003 | Core Habit Coach limits. |
| T-L5-UX-081 | L5 | UX | T1 | FR-§16-L5-004 | Requirement acceptance: FR-§16-L5-004 | VOD Review Pass selected-moment credit. |
| T-L5-UX-082 | L5 | UX | T1 | FR-§16-L5-005 | Requirement acceptance: FR-§16-L5-005 | Pro Review Credits plan that exposes only review scopes that actually exist. |
| T-L5-UT-084 | L5 | UT | T1 | FR-§16-L5-006 | Requirement acceptance: FR-§16-L5-006 | Usage metering. |
| T-L5-UT-085 | L5 | UT | T1 | FR-§16-L5-007 | Requirement acceptance: FR-§16-L5-007 | Stripe integration for monetized beta. |
| T-L5-SEC-010 | L5 | SEC | T2/T3 | FR-§16-L5-008 | Requirement acceptance: FR-§16-L5-008 | Billing UI that discloses price, renewal, tier limits, VOD credits, cancellation, refunds/credits policy, free tier availability, and non-paywalled privacy rights. |
| T-L5-UX-083 | L5 | UX | T1 | FR-§16-L5-009 | Requirement acceptance: FR-§16-L5-009 | Upgrade prompts tied to missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit. |
| T-L5-UX-084 | L5 | UX | T1 | FR-§16-L5-010 | Requirement acceptance: FR-§16-L5-010 | Credit refund/restoration path for failed technical jobs, no-usable-review outcomes, and failed quality gates. |
| T-L5-CC-005 | L5 | CC | T1 | FR-§16-L5-011 | Requirement acceptance: FR-§16-L5-011 | Riot disclaimer surfaces. |
| T-L5-SEC-011 | L5 | SEC | T2/T3 | FR-§16-L5-012 | Requirement acceptance: FR-§16-L5-012 | Billing renewal/cancellation disclosures. |
| T-L5-SEC-012 | L5 | SEC | T2/T3 | FR-§16-L5-013 | Requirement acceptance: FR-§16-L5-013 | Privacy controls available to all tiers. |
| T-L5-SEC-013 | L5 | SEC | T2/T3 | FR-§16-L5-014 | Requirement acceptance: FR-§16-L5-014 | VOD/chat consent surfaces. |
| T-L6-UX-027 | L6 | UX | T1 | FR-§16-L6-001 | Requirement acceptance: FR-§16-L6-001 | Let users ask a small number of grounded follow-up questions about reviewed moments. |
| T-L6-UT-066 | L6 | UT | T1 | FR-§16-L6-002 | Requirement acceptance: FR-§16-L6-002 | "Ask about this moment" action. |
| T-L6-UT-067 | L6 | UT | T1 | FR-§16-L6-003 | Requirement acceptance: FR-§16-L6-003 | Evidence-scoped retrieval. |
| T-L6-UX-028 | L6 | UX | T1 | FR-§16-L6-004 | Requirement acceptance: FR-§16-L6-004 | Scope resolver that converts the selected reviewed moment into an explicit allowed evidence/finding set before retrieval. |
| T-L6-UX-029 | L6 | UX | T1 | FR-§16-L6-005 | Requirement acceptance: FR-§16-L6-005 | Retrieval order that uses match-specific reviewed evidence before scoped memory and generic knowledge. |
| T-L6-UT-068 | L6 | UT | T1 | FR-§16-L6-006 | Requirement acceptance: FR-§16-L6-006 | Citation verifier before assistant messages are stored. |
| T-L6-CT-007 | L6 | CT | T2/T3 | FR-§16-L6-007 | Requirement acceptance: FR-§16-L6-007 | Cited answer schema. |
| T-L6-CT-008 | L6 | CT | T2/T3 | FR-§16-L6-008 | Requirement acceptance: FR-§16-L6-008 | Structured chat answer schema with per-claim citations. |
| T-L6-UT-069 | L6 | UT | T1 | FR-§16-L6-009 | Requirement acceptance: FR-§16-L6-009 | Known-vs-inferred limits. |
| T-L6-PERF-003 | L6 | PERF | T4 | FR-§16-L6-010 | Requirement acceptance: FR-§16-L6-010 | Follow-up usage caps. |
| T-L6-UT-070 | L6 | UT | T1 | FR-§16-L6-011 | Requirement acceptance: FR-§16-L6-011 | Hidden-information refusal policy. |
| T-L6-UT-071 | L6 | UT | T1 | FR-§16-L6-012 | Requirement acceptance: FR-§16-L6-012 | Generic-knowledge-dominance evaluator. |
| T-L6-UT-072 | L6 | UT | T1 | FR-§16-L6-013 | Requirement acceptance: FR-§16-L6-013 | Teammate intent and emotional blame redirect evaluator. |
| T-L6-CC-013 | L6 | CC | T1 | FR-§16-L6-014 | Requirement acceptance: FR-§16-L6-014 | Active-match lockout. |
| T-L6-SEC-014 | L6 | SEC | T2/T3 | FR-§16-L6-015 | Requirement acceptance: FR-§16-L6-015 | Source-deletion-aware retrieval. |
| T-L6-SEC-015 | L6 | SEC | T2/T3 | FR-§16-L6-016 | Requirement acceptance: FR-§16-L6-016 | Chat thread export and deletion. |
| T-L7-SEC-001 | L7 | SEC | T2/T3 | FR-§16-L7-001 | Requirement acceptance: FR-§16-L7-001 | Maintain role-specific and rank-calibrated reviewed-moment taxonomies, quality gates, VOD evidence rules, and habit patterns for all five roles without enabling live coaching or unsupported broad analysis. |
| T-L7-UX-001 | L7 | UX | T1 | FR-§16-L7-002 | Requirement acceptance: FR-§16-L7-002 | Reviewed-moment taxonomy for top, jungle, mid, ADC, and support. |
| T-L7-UT-001 | L7 | UT | T1 | FR-§16-L7-003 | Requirement acceptance: FR-§16-L7-003 | Role-specific quality gates. |
| T-L7-UT-002 | L7 | UT | T1 | FR-§16-L7-004 | Requirement acceptance: FR-§16-L7-004 | Role-specific habit patterns. |
| T-L7-UT-003 | L7 | UT | T1 | FR-§16-L7-005 | Requirement acceptance: FR-§16-L7-005 | Role/champion-specific analysis beyond ADC. |
| T-L7-UX-002 | L7 | UX | T1 | FR-§16-L7-006 | Requirement acceptance: FR-§16-L7-006 | Broader matchup, win condition, pathing, build, and rune modules where evidence quality supports them. |
| T-L8-UX-002 | L8 | UX | T1 | FR-§16-L8-001 | Requirement acceptance: FR-§16-L8-001 | Add optional native/local logging after the web reviewed-moment and server-rendered VOD loops have proven value. This layer must not be required for the initial replay upload and coaching flow. |
| T-L8-PERF-005 | L8 | PERF | T4 | FR-§16-L8-002 | Requirement acceptance: FR-§16-L8-002 | Native/local capture app only if justified by entry criteria. |
| T-L8-PERF-006 | L8 | PERF | T4 | FR-§16-L8-003 | Requirement acceptance: FR-§16-L8-003 | Login/device pairing for local logs/capture. |
| T-L8-UT-016 | L8 | UT | T1 | FR-§16-L8-004 | Requirement acceptance: FR-§16-L8-004 | Local game detection. |
| T-L8-CC-014 | L8 | CC | T1 | FR-§16-L8-005 | Requirement acceptance: FR-§16-L8-005 | Live Client Data polling. |
| T-L8-UT-017 | L8 | UT | T1 | FR-§16-L8-006 | Requirement acceptance: FR-§16-L8-006 | Local event log format. |
| T-L8-IT-006 | L8 | IT | T2/T3 | FR-§16-L8-007 | Requirement acceptance: FR-§16-L8-007 | Upload after match. |
| T-L8-UT-018 | L8 | UT | T1 | FR-§16-L8-008 | Requirement acceptance: FR-§16-L8-008 | Local-log report enrichment. |
| T-L8-IT-007 | L8 | IT | T2/T3 | FR-§16-L8-009 | Requirement acceptance: FR-§16-L8-009 | Native post-game state machine. |
| T-L8-CC-015 | L8 | CC | T1 | FR-§16-L8-010 | Requirement acceptance: FR-§16-L8-010 | Active-match UI restricted to capture/logging status only. |
| T-L8-SEC-006 | L8 | SEC | T2/T3 | FR-§16-L8-011 | Requirement acceptance: FR-§16-L8-011 | Native first-run consent and local delete controls. |
| T-L8-CC-016 | L8 | CC | T1 | FR-§16-L8-012 | Requirement acceptance: FR-§16-L8-012 | No Riot API keys or server secrets in native code or bundles. |
| T-L8-UT-019 | L8 | UT | T1 | FR-§16-L8-013 | Requirement acceptance: FR-§16-L8-013 | Revocable, scoped, rotated device pairing tokens. |
| T-L8-UT-020 | L8 | UT | T1 | FR-§16-L8-014 | Requirement acceptance: FR-§16-L8-014 | Signed native app updates. |
| T-L8-UT-021 | L8 | UT | T1 | FR-§16-L8-015 | Requirement acceptance: FR-§16-L8-015 | Configured-folder-only file access; no broad filesystem scanning. |
| T-L8-SEC-007 | L8 | SEC | T2/T3 | FR-§16-L8-016 | Requirement acceptance: FR-§16-L8-016 | Uninstall path that can delete local app data. |
| T-L8-IT-008 | L8 | IT | T2/T3 | FR-§16-L8-017 | Requirement acceptance: FR-§16-L8-017 | Web app can import matches. |
| T-L8-UT-022 | L8 | UT | T1 | FR-§16-L8-018 | Requirement acceptance: FR-§16-L8-018 | Web app can generate evidence-backed Coach Cards. |
| T-L8-UX-003 | L8 | UX | T1 | FR-§16-L8-019 | Requirement acceptance: FR-§16-L8-019 | Replay-rendered reviewed-moment VOD has repeat demand. |
| T-L8-UX-004 | L8 | UX | T1 | FR-§16-L8-020 | Requirement acceptance: FR-§16-L8-020 | Users cite local evidence/capture friction as a major blocker after the web replay-rendering flow exists. |
| T-L8-UT-023 | L8 | UT | T1 | FR-§16-L8-021 | Requirement acceptance: FR-§16-L8-021 | Mistake memory is useful enough that better local timing would improve it. |
| T-L8-PERF-007 | L8 | PERF | T4 | FR-§16-L8-022 | Requirement acceptance: FR-§16-L8-022 | Local logging or capture materially improves top findings. |
| T-L8-IT-009 | L8 | IT | T2/T3 | FR-§16-L8-023 | Requirement acceptance: FR-§16-L8-023 | Native post-game state machine is implemented and tested. |
| T-L8-UT-024 | L8 | UT | T1 | FR-§16-L8-024 | Requirement acceptance: FR-§16-L8-024 | Backend rejects coaching/chat/report generation for active or unfinalized sessions. |
| T-L8-CC-017 | L8 | CC | T1 | FR-§16-L8-025 | Requirement acceptance: FR-§16-L8-025 | Active-match UI has been reviewed for forbidden live UX. |
| T-L9-SEC-001 | L9 | SEC | T2/T3 | FR-§16-L9-001 | Requirement acceptance: FR-§16-L9-001 | Expand from the Layer 3A/3B selected-window contract into selected-moment bundles and full-game VOD notebooks only after selected-window cost, storage, alignment, privacy/deletion, and quality gates are reliable. |
| T-L9-UX-007 | L9 | UX | T1 | FR-§16-L9-002 | Requirement acceptance: FR-§16-L9-002 | VOD upload UI. |
| T-L9-UX-008 | L9 | UX | T1 | FR-§16-L9-003 | Requirement acceptance: FR-§16-L9-003 | Signed upload flow. |
| T-L9-IT-003 | L9 | IT | T2/T3 | FR-§16-L9-004 | Requirement acceptance: FR-§16-L9-004 | Video metadata worker. |
| T-L9-UT-041 | L9 | UT | T1 | FR-§16-L9-005 | Requirement acceptance: FR-§16-L9-005 | Segmenting pipeline. |
| T-L9-IT-004 | L9 | IT | T2/T3 | FR-§16-L9-006 | Requirement acceptance: FR-§16-L9-006 | Asset/job/segment state machines. |
| T-L9-PERF-001 | L9 | PERF | T4 | FR-§16-L9-007 | Requirement acceptance: FR-§16-L9-007 | Segment-level cost tracking and budget policy. |
| T-L9-E2E-001 | L9 | E2E | T4 | FR-§16-L9-008 | Requirement acceptance: FR-§16-L9-008 | Multi-window credit/refund policy that extends the Layer 3 partial/limited acceptance model instead of charging for failed windows. |
| T-L9-UT-042 | L9 | UT | T1 | FR-§16-L9-009 | Requirement acceptance: FR-§16-L9-009 | Backfill windows when quality checks find unsupported decisive claims. |
| T-L9-UX-009 | L9 | UX | T1 | FR-§16-L9-010 | Requirement acceptance: FR-§16-L9-010 | Timestamped findings UI. |
| T-L9-UX-010 | L9 | UX | T1 | FR-§16-L9-011 | Requirement acceptance: FR-§16-L9-011 | Role-specific VOD review templates for laners, junglers, supports, and carries. |
| T-L9-UT-043 | L9 | UT | T1 | FR-§16-L9-012 | Requirement acceptance: FR-§16-L9-012 | Full-depth VOD coaching claims with positive feedback, better-play alternatives, and practice habits. |
| T-L9-IT-005 | L9 | IT | T2/T3 | FR-§16-L9-013 | Requirement acceptance: FR-§16-L9-013 | Full-depth VOD claim compatibility matrix, including replay-world vs uploaded-player-POV distinctions. |
| T-L9-UT-044 | L9 | UT | T1 | FR-§16-L9-014 | Requirement acceptance: FR-§16-L9-014 | Clickable evidence drawer for each major VOD-sourced finding. |
| T-L9-UT-045 | L9 | UT | T1 | FR-§16-L9-015 | Requirement acceptance: FR-§16-L9-015 | VOD segment observations write to \`evidence_items\`. |
| T-L9-UT-046 | L9 | UT | T1 | FR-§16-L9-016 | Requirement acceptance: FR-§16-L9-016 | VOD coaching claims write to canonical \`coaching_claims\` under \`coaching_findings\` and, when Layer 4 memory is active, into mistake memory after evidence thresholds pass. |
| T-L9-IT-006 | L9 | IT | T2/T3 | FR-§16-L9-017 | Requirement acceptance: FR-§16-L9-017 | Full-game rendering from \`.rofl\` remains out of scope here unless the Layer 3B render canary has matured beyond selected windows; uploaded full VOD can be analyzed without implying full replay-render automation. |
| T-L10-UX-001 | L10 | UX | T1 | FR-§16-L10-001 | Requirement acceptance: FR-§16-L10-001 | Let higher-tier users ask grounded follow-up questions about games already reviewed by the system. |
| T-L10-UT-001 | L10 | UT | T1 | FR-§16-L10-002 | Requirement acceptance: FR-§16-L10-002 | Chat thread and message models. |
| T-L10-UT-002 | L10 | UT | T1 | FR-§16-L10-003 | Requirement acceptance: FR-§16-L10-003 | Knowledge chunk generation from \`coaching_findings\`, \`coaching_claims\`, \`evidence_items\`, report sections, VOD observations, local-log summaries, and active mistake patterns. |
| T-L10-UT-003 | L10 | UT | T1 | FR-§16-L10-004 | Requirement acceptance: FR-§16-L10-004 | Scope resolver before retrieval. |
| T-L10-SEC-001 | L10 | SEC | T2/T3 | FR-§16-L10-005 | Requirement acceptance: FR-§16-L10-005 | Retrieval service filtered by tenant, user, resolved match scope, resolved source scope, source lifecycle status, retrieval permission, deletion status, quality status, source type, and subscription tier. |
| T-L10-UT-004 | L10 | UT | T1 | FR-§16-L10-006 | Requirement acceptance: FR-§16-L10-006 | Retrieval order that uses resolved match evidence first, scoped recurring-memory evidence second, and generic champion knowledge only as labeled context. |
| T-L10-UT-005 | L10 | UT | T1 | FR-§16-L10-007 | Requirement acceptance: FR-§16-L10-007 | Citation verifier before assistant messages are stored. |
| T-L10-IT-001 | L10 | IT | T2/T3 | FR-§16-L10-008 | Requirement acceptance: FR-§16-L10-008 | Chat API with cited evidence. |
| T-L10-IT-002 | L10 | IT | T2/T3 | FR-§16-L10-009 | Requirement acceptance: FR-§16-L10-009 | Chat API with per-answer claim objects and citation quality checks. |
| T-L10-UT-006 | L10 | UT | T1 | FR-§16-L10-010 | Requirement acceptance: FR-§16-L10-010 | Match report "Ask about this game" entry point. |
| T-L10-UT-007 | L10 | UT | T1 | FR-§16-L10-011 | Requirement acceptance: FR-§16-L10-011 | VOD-sourced finding "Ask about this timestamp" entry point. |
| T-L10-UX-002 | L10 | UX | T1 | FR-§16-L10-012 | Requirement acceptance: FR-§16-L10-012 | Coach Chat page with scope selector and evidence drawer. |
| T-L10-UT-008 | L10 | UT | T1 | FR-§16-L10-013 | Requirement acceptance: FR-§16-L10-013 | Chat answers include current habit and recurring mistake context when relevant. |
| T-L10-UT-009 | L10 | UT | T1 | FR-§16-L10-014 | Requirement acceptance: FR-§16-L10-014 | Tier gating for Core scoped follow-up and Pro VOD chat. |
| T-L10-UT-010 | L10 | UT | T1 | FR-§16-L10-015 | Requirement acceptance: FR-§16-L10-015 | Hidden-information refusal policy. |
| T-L10-UT-011 | L10 | UT | T1 | FR-§16-L10-016 | Requirement acceptance: FR-§16-L10-016 | Generic-knowledge-dominance evaluator and teammate-blame redirect evaluator. |
| T-L10-CC-001 | L10 | CC | T1 | FR-§16-L10-017 | Requirement acceptance: FR-§16-L10-017 | Active-match lockout. |
| T-L10-SEC-002 | L10 | SEC | T2/T3 | FR-§16-L10-018 | Requirement acceptance: FR-§16-L10-018 | Source-deletion-aware retrieval. |
| T-L10-SEC-003 | L10 | SEC | T2/T3 | FR-§16-L10-019 | Requirement acceptance: FR-§16-L10-019 | Chat thread export and deletion. |
| T-L10-UT-012 | L10 | UT | T1 | FR-§16-L10-020 | Requirement acceptance: FR-§16-L10-020 | Per-answer known/inferred/unknown limits. |
| T-L11-PERF-001 | L11 | PERF | T4 | FR-§16-L11-001 | Requirement acceptance: FR-§16-L11-001 | Reduce remaining capture friction for Pro/VOD users only after selected-window server-side replay rendering, Layer 9 VOD depth, and optional native capture have each met their entry criteria. |
| T-L11-PERF-002 | L11 | PERF | T4 | FR-§16-L11-002 | Requirement acceptance: FR-§16-L11-002 | Native/local capture settings. |
| T-L11-SEC-001 | L11 | SEC | T2/T3 | FR-§16-L11-003 | Requirement acceptance: FR-§16-L11-003 | Full-game replay render automation only where cost, storage, patch compatibility, alignment, policy approval, deletion semantics, and UX are proven. |
| T-L11-SEC-002 | L11 | SEC | T2/T3 | FR-§16-L11-004 | Requirement acceptance: FR-§16-L11-004 | Configured replay-folder detection with explicit consent. |
| T-L11-UT-001 | L11 | UT | T1 | FR-§16-L11-005 | Requirement acceptance: FR-§16-L11-005 | Segment recording. |
| T-L11-IT-001 | L11 | IT | T2/T3 | FR-§16-L11-006 | Requirement acceptance: FR-§16-L11-006 | Upload queue. |
| T-L11-UT-002 | L11 | UT | T1 | FR-§16-L11-007 | Requirement acceptance: FR-§16-L11-007 | Match-to-VOD linking. |
| T-L11-IT-002 | L11 | IT | T2/T3 | FR-§16-L11-008 | Requirement acceptance: FR-§16-L11-008 | Replay/post-game state feature flag. |
| T-L11-SEC-003 | L11 | SEC | T2/T3 | FR-§16-L11-009 | Requirement acceptance: FR-§16-L11-009 | Separate auto-record and auto-upload consent. |
| T-L11-IT-003 | L11 | IT | T2/T3 | FR-§16-L11-010 | Requirement acceptance: FR-§16-L11-010 | Post-game-only upload/analysis gating. |
| T-CC-CC-017 | CC | CC | T1 | FR-§17.1-001 | Requirement acceptance: FR-§17.1-001 | [ ]  Verify Riot policy position for server-side commercial replay-client automation before production. |
| T-CC-IT-004 | CC | IT | T2/T3 | FR-§18.0-001 | Requirement acceptance: FR-§18.0-001 | Initial player segment: ranked players in top, jungle, mid, ADC, or support across all rank bands, with early QA weighted toward Gold-Emerald but explicit acceptance for lower and higher ranks through rank-calibrated coaching. |
| T-CC-UX-007 | CC | UX | T1 | FR-§18.0-002 | Requirement acceptance: FR-§18.0-002 | First role focus: all five ranked roles with selected-window depth; role-specific depth must not collapse into ADC heuristics with renamed labels. |
| T-CC-CT-001 | CC | CT | T2/T3 | FR-§18.0-003 | Requirement acceptance: FR-§18.0-003 | First VOD shape: selected-window VOD contract first, replay-rendered reviewed-moment clips from \`.rofl\` where possible through the Layer 3B canary, fallback uploaded video for the same selected-window scope, selected-moment bundles and role-phase review late |
| T-CC-UX-008 | CC | UX | T1 | FR-§18.0-004 | Requirement acceptance: FR-§18.0-004 | First chat shape: scoped reviewed-moment follow-up before broad match or cross-game chat. |
| T-CC-UX-009 | CC | UX | T1 | FR-§18.0-005 | Requirement acceptance: FR-§18.0-005 | First paid moment: support both Core Habit Coach for habit continuity and a one-off VOD Review Pass for one serious reviewed moment. |
| T-CC-UX-010 | CC | UX | T1 | FR-§18.0-006 | Requirement acceptance: FR-§18.0-006 | First beta name and promise: Reviewed Moment + Habit Beta; review one moment from the last ranked game in the player's role, leave with one cue for the next three games, and optionally use \`.rofl\` replay rendering to visually confirm the selected window where supported. |
| T-CC-UX-011 | CC | UX | T1 | FR-§18.0-007 | Requirement acceptance: FR-§18.0-007 | First login posture: saved reports, habits, memory, VOD uploads, and private follow-up require login; users can see a demo/mock Coach Card before account creation. |
| T-CC-UX-012 | CC | UX | T1 | FR-§18.0-008 | Requirement acceptance: FR-§18.0-008 | VOD-required claim classes: wave state, spacing, target selection, cooldown trading, and mechanical execution require compatible visual evidence before becoming major findings, or must be clearly labeled as missing evidence. Camera/map-awareness, screen-attent |
| T-CC-UX-013 | CC | UX | T1 | FR-§18.0-009 | Requirement acceptance: FR-§18.0-009 | First upgrade posture: visible upgrade prompts explain missing evidence, continuity, or controlled follow-up after a useful Coach Card and habit; they must not be the first memorable product outcome. |
| T-CC-CC-018 | CC | CC | T1 | FR-§18.0-010 | Requirement acceptance: FR-§18.0-010 | Manual Riot ID lookup posture: manual lookup is an unverified prototype preview only. Durable mistake memory, private account-history chat, account-linked paid history, VOD-to-account ownership, and shareable long-term profiles require Riot Sign On or another  |
| T-CC-CC-019 | CC | CC | T1 | FR-§18.0-011 | Requirement acceptance: FR-§18.0-011 | Claim-level evidence posture: durable \`coaching_findings\` remain the user-facing coaching unit, but mixed-strength assertions inside a finding live in \`coaching_claims\` and resolve through \`claim_evidence_refs\` to durable \`evidence_items\`. |
| T-CC-UT-018 | CC | UT | T1 | FR-§18.0-012 | Requirement acceptance: FR-§18.0-012 | Source-of-truth posture: raw inputs, normalized facts, derived metrics, \`evidence_items\`, \`coaching_claims\`, and \`coaching_findings\` are the auditable truth path. Reports, mistake memory, and chat chunks may denormalize for UX or retrieval, but they must |
| T-CC-SEC-025 | CC | SEC | T2/T3 | FR-§18.0-013 | Requirement acceptance: FR-§18.0-013 | Source lifecycle posture: retrieval disabling, share-link revocation, memory exclusion, report suppression/revision, and model-context exclusion happen synchronously when a source is deleted or disabled; hard deletion of objects, chunks/embeddings, generated c |
| T-CC-SEC-026 | CC | SEC | T2/T3 | FR-§18.0-014 | Requirement acceptance: FR-§18.0-014 | Layer 0-5 plus the role/rank VOD-depth feature track are enough for a coherent Reviewed Moment + Habit Beta plus monetized scoped credits. Native/local capture, full-game VOD notebooks, full-history chat, broad dashboards, public share/export polish, and full replay automation remain later gated capabilities. |
| T-CC-UT-019 | CC | UT | T1 | FR-§19.0-001 | Requirement acceptance: FR-§19.0-001 | Evidence. |
| T-CC-UT-020 | CC | UT | T1 | FR-§19.0-002 | Requirement acceptance: FR-§19.0-002 | Confidence. |
| T-CC-UT-021 | CC | UT | T1 | FR-§19.0-003 | Requirement acceptance: FR-§19.0-003 | Impact level. |
| T-CC-UT-022 | CC | UT | T1 | FR-§19.0-004 | Requirement acceptance: FR-§19.0-004 | Known facts, inferred interpretation, and unknown evidence gaps. |
| T-CC-UT-023 | CC | UT | T1 | FR-§19.0-005 | Requirement acceptance: FR-§19.0-005 | A better play or repeatable behavior. |
| T-CC-UT-024 | CC | UT | T1 | FR-§19.0-006 | Requirement acceptance: FR-§19.0-006 | A practice habit. |
| T-CC-UT-025 | CC | UT | T1 | FR-§19.0-007 | Requirement acceptance: FR-§19.0-007 | A support label and data limitation note when relevant. |
| T-CC-UT-026 | CC | UT | T1 | FR-§19.0-008 | Requirement acceptance: FR-§19.0-008 | Durable finding and claim IDs for traceability. |
| T-CC-SEC-027 | CC | SEC | T2/T3 | FR-§19.0-009 | Requirement acceptance: FR-§19.0-009 | Claim-level evidence refs to non-deleted \`evidence_items\` and validator results for every major match-specific claim. |
| T-CC-IT-005 | CC | IT | T2/T3 | FR-§19.0-010 | Requirement acceptance: FR-§19.0-010 | A traceable source-of-truth path from raw source or derived metric through evidence, claims/findings, report rendering, memory, and any chat chunks. |
| T-CC-UX-014 | CC | UX | T1 | FR-§19.0-011 | Requirement acceptance: FR-§19.0-011 | One reviewed moment. |
| T-CC-UT-027 | CC | UT | T1 | FR-§19.0-012 | Requirement acceptance: FR-§19.0-012 | One coach verdict. |
| T-CC-UT-028 | CC | UT | T1 | FR-§19.0-013 | Requirement acceptance: FR-§19.0-013 | One evidenced or conservative evidence-backed positive behavior for \`pass\`. |
| T-CC-UT-029 | CC | UT | T1 | FR-§19.0-014 | Requirement acceptance: FR-§19.0-014 | One primary next-game habit. |
| T-CC-UX-015 | CC | UX | T1 | FR-§19.0-015 | Requirement acceptance: FR-§19.0-015 | One visible evidence drawer. |
| T-CC-UX-016 | CC | UX | T1 | FR-§19.0-016 | Requirement acceptance: FR-§19.0-016 | One visible data receipt. |
| T-CC-UX-017 | CC | UX | T1 | FR-§19.0-017 | Requirement acceptance: FR-§19.0-017 | A first-screen layout where the next-game cue is identifiable without opening a drawer, scanning a chart, or reading secondary sections. |
| T-CC-UT-030 | CC | UT | T1 | FR-§19.0-018 | Requirement acceptance: FR-§19.0-018 | Claims confirmed by compatible video evidence. |
| T-CC-UT-031 | CC | UT | T1 | FR-§19.0-019 | Requirement acceptance: FR-§19.0-019 | Inferred mistakes from stats/timeline. |
| T-CC-UT-032 | CC | UT | T1 | FR-§19.0-020 | Requirement acceptance: FR-§19.0-020 | Possible issues that need VOD confirmation. |
| T-CC-UT-033 | CC | UT | T1 | FR-§19.0-021 | Requirement acceptance: FR-§19.0-021 | Claims that specifically need player-POV evidence. |
| T-CC-UT-034 | CC | UT | T1 | FR-§19.0-022 | Requirement acceptance: FR-§19.0-022 | Fully passed reports from limited-data reports that are useful but incomplete. |
| T-CC-UX-018 | CC | UX | T1 | FR-§19.0-023 | Requirement acceptance: FR-§19.0-023 | Replay-rendered world/spectator evidence, uploaded player-POV evidence, and fallback uploaded-video evidence. |
| T-CC-UT-035 | CC | UT | T1 | FR-§19.0-024 | Requirement acceptance: FR-§19.0-024 | Video-supported reports from timeline-only reports that lack visual evidence. |
| T-CC-UT-036 | CC | UT | T1 | FR-§19.0-025 | Requirement acceptance: FR-§19.0-025 | Claim-level support labels from finding-level report summaries. |
| T-CC-UT-037 | CC | UT | T1 | FR-§19.0-026 | Requirement acceptance: FR-§19.0-026 | Generic advice. |
| T-CC-UT-038 | CC | UT | T1 | FR-§19.0-027 | Requirement acceptance: FR-§19.0-027 | Overconfident claims from incomplete data. |
| T-CC-CC-020 | CC | CC | T1 | FR-§19.0-028 | Requirement acceptance: FR-§19.0-028 | Any live-match coaching, report preview, chat answer, model call, or retrieval from active/unfinalized local capture sessions. |
| T-CC-SEC-028 | CC | SEC | T2/T3 | FR-§19.0-029 | Requirement acceptance: FR-§19.0-029 | Any report generation, chat retrieval, model context, share-link access, or memory promotion from deleted, disabled, quarantined, failed, or manually unverified sources. |
| T-CC-IT-006 | CC | IT | T2/T3 | FR-§19.0-030 | Requirement acceptance: FR-§19.0-030 | Visual coaching claims when \`.rofl\` rendering failed and no fallback video exists. |
| T-CC-UT-039 | CC | UT | T1 | FR-§19.0-031 | Requirement acceptance: FR-§19.0-031 | Exact game-time claims when only low-alignment or unaligned clip time exists. |
| T-CC-UX-019 | CC | UX | T1 | FR-§19.0-032 | Requirement acceptance: FR-§19.0-032 | Consuming credits or provisional review units before a usable review is published or explicitly accepted. |
| T-CC-UT-040 | CC | UT | T1 | FR-§19.0-033 | Requirement acceptance: FR-§19.0-033 | Judging every death as bad. |
| T-CC-UT-041 | CC | UT | T1 | FR-§19.0-034 | Requirement acceptance: FR-§19.0-034 | Ignoring good plays. |
| T-CC-UT-042 | CC | UT | T1 | FR-§19.0-035 | Requirement acceptance: FR-§19.0-035 | Producing huge reports without priority. |
| T-CC-UX-020 | CC | UX | T1 | FR-§19.0-036 | Requirement acceptance: FR-§19.0-036 | Making the first experience feel like a generic match report instead of a reviewed moment. |
| T-CC-UX-021 | CC | UX | T1 | FR-§19.0-037 | Requirement acceptance: FR-§19.0-037 | Letting visible paywalls or upgrade previews become the first memorable product outcome. |
| T-CC-CC-021 | CC | CC | T1 | FR-§19.0-038 | Requirement acceptance: FR-§19.0-038 | Letting manual Riot ID preview unlock durable ownership-dependent features. |
| T-CC-SEC-029 | CC | SEC | T2/T3 | FR-§19.0-039 | Requirement acceptance: FR-§19.0-039 | Exposing private VODs, local logs, chat, evidence drawers, or mistake memory without user scope and deletion/export controls. |
| T-CC-CC-022 | CC | CC | T1 | FR-§19.0-040 | Requirement acceptance: FR-§19.0-040 | Letting reports, mistake memory, or chat chunks become uncited truth stores that can outlive or outrank their source evidence. |
| T-CC-UX-022 | CC | UX | T1 | FR-§19.0-041 | Requirement acceptance: FR-§19.0-041 | Unsupported certainty: the report claims intent, wave state, camera awareness, enemy pathing, or comms without evidence. Prevention: require known/inferred/unknown fields and downgrade unsupported claims. |
| T-CC-IT-007 | CC | IT | T2/T3 | FR-§19.0-042 | Requirement acceptance: FR-§19.0-042 | Replay-to-POV drift: replay-rendered VOD is treated as if it shows the player's original camera, attention, or cursor. Prevention: evidence scope and camera-perspective compatibility gates. |
| T-CC-UX-023 | CC | UX | T1 | FR-§19.0-043 | Requirement acceptance: FR-§19.0-043 | Render-failure hallucination: report prose implies visual review happened after \`unsupported_patch\`, \`replay_api_unavailable\`, \`alignment_low\`, or another render failure. Prevention: render/VOD status gates, \`vod_confirmed\` label requirements, and time |
| T-CC-CC-023 | CC | CC | T1 | FR-§19.0-044 | Requirement acceptance: FR-§19.0-044 | Alignment overclaim: a clip-time observation is attached to an exact game timestamp when alignment is low or unknown. Prevention: \`alignment_status\`, \`time_citation_mode\`, and report copy rules that cite clip time separately from Riot timeline facts. |
| T-CC-SEC-030 | CC | SEC | T2/T3 | FR-§19.0-045 | Requirement acceptance: FR-§19.0-045 | Credit trust failure: a technical render, upload, analysis, or quality-gate failure consumes a paid credit. Prevention: hold/release/consume states, partial acceptance, and worker/API separation where render workers never decide billing. |
| T-CC-UX-024 | CC | UX | T1 | FR-§19.0-046 | Requirement acceptance: FR-§19.0-046 | Omniscient replay blame: hidden enemy positions visible in post-game replay are used to criticize decisions. Prevention: visibility-to-player labels and hidden-information gates. |
| T-CC-UT-043 | CC | UT | T1 | FR-§19.0-047 | Requirement acceptance: FR-§19.0-047 | Claim-label leakage: a finding with one VOD-supported claim causes all prose to appear \`vod_confirmed\`. Prevention: claim-level support labels and compatibility validators. |
| T-CC-UT-044 | CC | UT | T1 | FR-§19.0-048 | Requirement acceptance: FR-§19.0-048 | Stat-card masquerading as coaching: the report lists metrics without explaining why they mattered or what to practice. Prevention: every major finding needs why-it-mattered, better play, and a measurable habit. |
| T-CC-UT-045 | CC | UT | T1 | FR-§19.0-049 | Requirement acceptance: FR-§19.0-049 | Advice flattening across skill bands: a Silver ADC and Master jungler receive the same coaching shape. Prevention: quality gates check rank band, role, champion, tier, and analysis level. |
| T-CC-UT-046 | CC | UT | T1 | FR-§19.0-050 | Requirement acceptance: FR-§19.0-050 | Pattern overpromotion: unrelated deaths across roles become one fake recurring mistake. Prevention: weighted promotion scoring, role/champion matching, evidence thresholds, and decay. |
| T-CC-UT-047 | CC | UT | T1 | FR-§19.0-051 | Requirement acceptance: FR-§19.0-051 | Hollow positivity: the report praises the player without showing the valuable behavior. Prevention: positive findings need evidence, context, and a repeatable cue. |
| T-CC-PERF-004 | CC | PERF | T4 | FR-§19.0-052 | Requirement acceptance: FR-§19.0-052 | Finding overload: a paid report buries the one useful habit under too many notes. Prevention: report caps are maximums, and every report must name a primary focus before secondary detail. |
| T-CC-UX-025 | CC | UX | T1 | FR-§19.0-053 | Requirement acceptance: FR-§19.0-053 | Hidden cue failure: the user cannot identify the one next-game cue without opening drawers or reading charts. Prevention: Coach Card UX quality gates require the cue above optional detail. |
| T-CC-UX-026 | CC | UX | T1 | FR-§19.0-054 | Requirement acceptance: FR-§19.0-054 | Generic chat answer: Ask-the-Coach answers with League theory instead of the reviewed game. Prevention: retrieve match-specific evidence first and cite it before adding \`knowledge_based\` framing. |
| T-CC-IT-008 | CC | IT | T2/T3 | FR-§19.0-055 | Requirement acceptance: FR-§19.0-055 | Uncited chat claim: Ask-the-Coach says "your second death was avoidable" without a citation. Prevention: citation verifier blocks storage/publication of uncited match-specific claims. |
| T-CC-PERF-005 | CC | PERF | T4 | FR-§19.0-056 | Requirement acceptance: FR-§19.0-056 | Confidence inflation: timeline or stat inference receives a strong confidence label. Prevention: calibration validator caps confidence by support label and claim class. |
| T-CC-UX-027 | CC | UX | T1 | FR-§19.0-057 | Requirement acceptance: FR-§19.0-057 | Better-play impossibility: the report recommends "crash wave then reset" when wave state is unknown. Prevention: better-play validator requires compatible evidence or a conservative alternative. |
| T-CC-UT-048 | CC | UT | T1 | FR-§19.0-058 | Requirement acceptance: FR-§19.0-058 | Role mismatch: an ADC receives jungle pathing correction as the primary habit. Prevention: role/rank validator checks target participant context before publication. |
| T-CC-CC-024 | CC | CC | T1 | FR-§19.0-059 | Requirement acceptance: FR-§19.0-059 | Privacy drift: evidence, VOD clips, logs, chat, or mistake-memory occurrences outlive their source data. Prevention: source-deletion propagation, retrieval disabling, export/delete controls, and private-by-default evidence objects. |
| T-CC-CC-025 | CC | CC | T1 | FR-§19.0-060 | Requirement acceptance: FR-§19.0-060 | Live-boundary drift: optional native capture status grows into live stats, alerts, or soft tactical prompts. Prevention: \`CAPTURING_IN_GAME\` quarantine, forbidden live UX list, active-match lockout, and server-side rejection of analysis/chat/model calls. |
| T-CC-CC-026 | CC | CC | T1 | FR-§19.0-061 | Requirement acceptance: FR-§19.0-061 | Manual-preview ownership leak: a typed Riot ID lookup creates saved ownership, paid account history, private account-history chat, VOD ownership, or shareable profiles. Prevention: \`manual_lookup_sessions\`, unverified \`user_match_subjects\`, and ownership-g |
| T-CC-SEC-031 | CC | SEC | T2/T3 | FR-§19.0-062 | Requirement acceptance: FR-§19.0-062 | Deleted-source drift: old report JSON, chunks, embeddings, generated clips, share links, memory occurrences, or model artifacts remain usable after source deletion. Prevention: synchronous retrieval/share/model-context disablement plus auditable asynchronous c |
| T-CC-UT-049 | CC | UT | T1 | FR-§19.0-063 | Requirement acceptance: FR-§19.0-063 | "This coach saw the game." |
| T-CC-UT-050 | CC | UT | T1 | FR-§19.0-064 | Requirement acceptance: FR-§19.0-064 | "It noticed what mattered." |
| T-CC-UT-051 | CC | UT | T1 | FR-§19.0-065 | Requirement acceptance: FR-§19.0-065 | "It gave me one habit I can actually practice next game." |
| T-CC-UX-028 | CC | UX | T1 | FR-§20.1-001 | Requirement acceptance: FR-§20.1-001 | Build recommendations. |
| T-CC-IT-009 | CC | IT | T2/T3 | FR-§20.1-002 | Requirement acceptance: FR-§20.1-002 | Rune imports. |
| T-CC-UT-052 | CC | UT | T1 | FR-§20.1-003 | Requirement acceptance: FR-§20.1-003 | Champion select scouting. |
| T-CC-UT-053 | CC | UT | T1 | FR-§20.1-004 | Requirement acceptance: FR-§20.1-004 | In-game overlays. |
| T-CC-UT-054 | CC | UT | T1 | FR-§20.1-005 | Requirement acceptance: FR-§20.1-005 | Match history. |
| T-CC-UT-055 | CC | UT | T1 | FR-§20.1-006 | Requirement acceptance: FR-§20.1-006 | Basic post-game stats. |
| T-CC-UT-056 | CC | UT | T1 | FR-§20.1-007 | Requirement acceptance: FR-§20.1-007 | Profile lookup. |
| T-CC-UT-057 | CC | UT | T1 | FR-§20.1-008 | Requirement acceptance: FR-§20.1-008 | Champion stats and tier lists. |
| T-CC-PERF-006 | CC | PERF | T4 | FR-§20.1-009 | Requirement acceptance: FR-§20.1-009 | Generic performance badges. |
| T-CC-UT-058 | CC | UT | T1 | FR-§20.2-001 | Requirement acceptance: FR-§20.2-001 | Find the one moment worth fixing next. |
| T-CC-UX-029 | CC | UX | T1 | FR-§20.2-002 | Requirement acceptance: FR-§20.2-002 | Review games with evidence. |
| T-CC-UT-059 | CC | UT | T1 | FR-§20.2-003 | Requirement acceptance: FR-§20.2-003 | Explain the why behind mistakes. |
| T-CC-UT-060 | CC | UT | T1 | FR-§20.2-004 | Requirement acceptance: FR-§20.2-004 | Highlight positive behaviors. |
| T-CC-UX-030 | CC | UX | T1 | FR-§20.2-005 | Requirement acceptance: FR-§20.2-005 | Require positive behaviors to be evidenced or plainly marked unavailable in limited-data reports. |
| T-CC-UT-061 | CC | UT | T1 | FR-§20.2-006 | Requirement acceptance: FR-§20.2-006 | Remember recurring patterns. |
| T-CC-UT-062 | CC | UT | T1 | FR-§20.2-007 | Requirement acceptance: FR-§20.2-007 | Turn repeated patterns into practice habits. |
| T-CC-UX-031 | CC | UX | T1 | FR-§20.2-008 | Requirement acceptance: FR-§20.2-008 | Let users ask follow-up questions about reviewed games. |
| T-CC-UX-032 | CC | UX | T1 | FR-§20.2-009 | Requirement acceptance: FR-§20.2-009 | Use compatible VOD/player-POV review to validate what stats cannot prove, without treating replay-world footage as player POV. |
| T-CC-UT-063 | CC | UT | T1 | FR-§20.2-010 | Requirement acceptance: FR-§20.2-010 | Be honest about uncertainty. |
| T-CC-UX-033 | CC | UX | T1 | FR-§20.2-011 | Requirement acceptance: FR-§20.2-011 | Ground chat in scoped reviewed evidence before memory or generic knowledge. |
| T-CC-UT-064 | CC | UT | T1 | FR-§20.2-012 | Requirement acceptance: FR-§20.2-012 | Feel closer to a coach's notebook than an analytics dashboard. |
| T-CC-UX-034 | CC | UX | T1 | FR-§20.2-013 | Requirement acceptance: FR-§20.2-013 | Make paid tiers feel like better evidence, continuity, and controlled follow-up, not like withheld basic coaching. |
| T-CC-UX-035 | CC | UX | T1 | FR-§20.2-014 | Requirement acceptance: FR-§20.2-014 | Keep the first habit visible enough that the user can carry it into the next queue without studying a report. |
| T-CC-SEC-032 | CC | SEC | T2/T3 | FR-§20.2-015 | Requirement acceptance: FR-§20.2-015 | Make every early component earn its place by supporting reviewed moments, claim-level evidence, VOD proof, habit memory, privacy/deletion, account ownership, scoped billing, or controlled follow-up. |
| T-CC-UX-036 | CC | UX | T1 | FR-§20.2-016 | Requirement acceptance: FR-§20.2-016 | Treat Current Habit as the post-review home until the next-three-games loop is proven. |
| T-CC-UX-037 | CC | UX | T1 | FR-§20.2-017 | Requirement acceptance: FR-§20.2-017 | Keep dashboard-like progress, broad reports, full-game VOD, and standalone chat secondary until the reviewed-moment habit loop is proven. |
| T-CC-UX-038 | CC | UX | T1 | FR-§20.3-001 | Requirement acceptance: FR-§20.3-001 | Building a generic stats dashboard as the core product. |
| T-CC-UX-039 | CC | UX | T1 | FR-§20.3-002 | Requirement acceptance: FR-§20.3-002 | Competing mainly on rune/build import. |
| T-CC-CC-027 | CC | CC | T1 | FR-§20.3-003 | Requirement acceptance: FR-§20.3-003 | Leading with a live overlay. |
| T-CC-UT-065 | CC | UT | T1 | FR-§20.3-004 | Requirement acceptance: FR-§20.3-004 | Producing long reports users will not act on. |
| T-CC-UT-066 | CC | UT | T1 | FR-§20.3-005 | Requirement acceptance: FR-§20.3-005 | Making unsupported AI claims. |
| T-CC-UT-067 | CC | UT | T1 | FR-§20.3-006 | Requirement acceptance: FR-§20.3-006 | Hiding uncertainty. |
| T-CC-UT-068 | CC | UT | T1 | FR-§20.3-007 | Requirement acceptance: FR-§20.3-007 | Letting \`limited_data\` or weak \`stat_inferred\` findings promote durable active patterns by volume. |
| T-CC-UX-040 | CC | UX | T1 | FR-§20.3-008 | Requirement acceptance: FR-§20.3-008 | Letting chat answer from generic League knowledge before cited reviewed-game evidence. |
| T-CC-UT-069 | CC | UT | T1 | FR-§20.3-009 | Requirement acceptance: FR-§20.3-009 | Asking for payment before the user receives one useful habit. |
| T-CC-UX-041 | CC | UX | T1 | FR-§20.3-010 | Requirement acceptance: FR-§20.3-010 | Treating VOD review as a small add-on instead of the premium differentiator. |
| T-CC-PERF-007 | CC | PERF | T4 | FR-§20.3-011 | Requirement acceptance: FR-§20.3-011 | Delaying all VOD proof until after optional native capture or broad Core features. |
| T-CC-UT-070 | CC | UT | T1 | FR-§20.3-012 | Requirement acceptance: FR-§20.3-012 | Expecting users to manually convert \`.rofl\` replays, record whole games, trim clips, or manage codecs before the product can coach visually. |
| T-CC-UX-042 | CC | UX | T1 | FR-§20.3-013 | Requirement acceptance: FR-§20.3-013 | Treating chat as generic League Q&A instead of reviewed-game coaching. |
| T-CC-CT-002 | CC | CT | T2/T3 | FR-§20.3-014 | Requirement acceptance: FR-§20.3-014 | Selling "unlimited VOD" or vague premium access without clear review credits, failure handling, and partial-result policy. |
| T-CC-UT-071 | CC | UT | T1 | FR-§20.3-015 | Requirement acceptance: FR-§20.3-015 | Making native/local-log benefits look available before their entry criteria are met. |
| T-CC-SEC-033 | CC | SEC | T2/T3 | FR-§20.3-016 | Requirement acceptance: FR-§20.3-016 | Adding services, tables, routes, or UI surfaces in Layers 0-5 that do not directly support the reviewed-moment, evidence, VOD proof, habit, privacy, ownership, or scoped-credit loop. |
| T-CC-UT-072 | CC | UT | T1 | FR-§20.4-001 | Requirement acceptance: FR-§20.4-001 | "It found the mistake I keep making." |
| T-CC-UT-073 | CC | UT | T1 | FR-§20.4-002 | Requirement acceptance: FR-§20.4-002 | "It found the exact moment that tilted the game." |
| T-CC-UT-074 | CC | UT | T1 | FR-§20.4-003 | Requirement acceptance: FR-§20.4-003 | "It showed me the exact clip." |
| T-CC-UT-075 | CC | UT | T1 | FR-§20.4-004 | Requirement acceptance: FR-§20.4-004 | "It explained why the play lost value." |
| T-CC-UT-076 | CC | UT | T1 | FR-§20.4-005 | Requirement acceptance: FR-§20.4-005 | "It told me what to do next game." |
| T-CC-UT-077 | CC | UT | T1 | FR-§20.4-006 | Requirement acceptance: FR-§20.4-006 | "It remembered that I fixed this habit." |
| T-CC-UT-078 | CC | UT | T1 | FR-§20.4-007 | Requirement acceptance: FR-§20.4-007 | "It feels more specific, faster, and more useful than a stat tracker." |
| T-CC-UT-079 | CC | UT | T1 | FR-§20.4-008 | Requirement acceptance: FR-§20.4-008 | The user reaches a published Coach Card from an eligible match. |
| T-CC-IT-010 | CC | IT | T2/T3 | FR-§20.4-009 | Requirement acceptance: FR-§20.4-009 | The user accepts or can restate the next-game cue. |
| T-CC-UT-080 | CC | UT | T1 | FR-§20.4-010 | Requirement acceptance: FR-§20.4-010 | VOD confirmation materially improves trust compared with timeline-only cards. |
| T-CC-IT-011 | CC | IT | T2/T3 | FR-§20.4-011 | Requirement acceptance: FR-§20.4-011 | The user imports at least one later ranked game after committing the habit. |
| T-CC-UT-081 | CC | UT | T1 | FR-§20.4-012 | Requirement acceptance: FR-§20.4-012 | The product classifies the habit attempt as succeeded, repeated, not observed, unclear, or needs VOD. |
| T-CC-UX-043 | CC | UX | T1 | FR-§20.4-013 | Requirement acceptance: FR-§20.4-013 | Upgrade interest appears after users see a real habit and a concrete evidence or continuity gap, not before. |
| T-CC-CC-028 | CC | CC | T1 | FR-CC-005 | Requirement acceptance: FR-CC-005 | FR-§4.2-001 .. FR-§4.2-008; FR-§8.1-042; FR-§8.1-043; FR-§8.1-057; FR-§8.4-036; FR-§9.8-025; FR-§14.1-018; FR-§14.5-016; FR-§16-L1-016; FR-§16-L4-019 |
| T-CC-CC-029 | CC | CC | T1 | FR-CC-008 | Requirement acceptance: FR-CC-008 | FR-§8.2-001 .. FR-§8.2-006; FR-§8.2-044; FR-§9.8-009; FR-ADR-007-004 |
| T-CC-CC-030 | CC | CC | T1 | FR-CC-006 | Requirement acceptance: FR-CC-006 | FR-§1.0-008 .. FR-§1.0-010; FR-§3.5-001 .. FR-§3.5-010; FR-§9.8-026; FR-§9.8-029; FR-§14.6-012 |
| T-CC-CC-031 | CC | CC | T1 | FR-CC-001 | Requirement acceptance: FR-CC-001 | FR-§1.0-008 .. FR-§1.0-010; FR-§3.5-001 .. FR-§3.5-010; FR-§9.9-011; FR-§9.9-013; FR-§10.2-001 .. FR-§10.2-006; FR-§10.3-020 .. FR-§10.3-024; FR-§14.3-025; FR-§14.6-013; FR-§16-L8-010; FR-§16-L8-024; FR-§16-L11-010 |
| T-CC-CC-032 | CC | CC | T1 | FR-CC-002 | Requirement acceptance: FR-CC-002 | FR-§3.2-008; FR-§3.3-005; FR-§3.6-004; FR-§14.2-007; FR-§14.7-010; FR-§16-L8-012 |
| T-CC-CC-033 | CC | CC | T1 | FR-CC-003 | Requirement acceptance: FR-CC-003 | FR-§6.3-002; FR-§7.1-013; FR-§8.1-041; FR-§8.6-016; FR-§8.6-030 .. FR-§8.6-034; FR-§9.8-060; FR-§14.1-017; FR-§14.6-014; FR-§14.7-022 |
| T-CC-CC-034 | CC | CC | T1 | FR-CC-004 | Requirement acceptance: FR-CC-004 | FR-§3.6-008; FR-§3.6-009; FR-§4.6-002; FR-§4.6-003; FR-§7.1-010; FR-§7.1-014; FR-§8.4-044 .. FR-§8.4-046; FR-§9.8-023; FR-§9.8-024; FR-§10.1-020; FR-§14.1-016; FR-§14.4-015; FR-§14.6-022 |
| T-CC-CC-035 | CC | CC | T1 | FR-CC-007 | Requirement acceptance: FR-CC-007 | FR-§7.1-001 .. FR-§7.1-023; FR-§8.2-020; FR-§8.2-035 .. FR-§8.2-043; FR-§9.8-001 .. FR-§9.8-005; FR-§14.3-013; FR-§14.4-012; FR-§14.4-013 |
| T-CC-CC-036 | CC | CC | T1 | FR-CC-009 | Requirement acceptance: FR-CC-009 | FR-§8.3-027; FR-§9.8-051 .. FR-§9.8-065; FR-§9.8-077; FR-§14.3-019; FR-§14.4.2-012 .. FR-§14.4.2-017; FR-ADR-009-001 .. FR-ADR-009-006 |
| T-CC-CC-037 | CC | CC | T1 | FR-CC-010 | Requirement acceptance: FR-CC-010 | FR-§2.0-015; FR-§8.2-015 .. FR-§8.2-017; FR-§8.2-038; FR-§9.8-020; FR-§10.6-045 .. FR-§10.6-048; FR-§13.2-026 .. FR-§13.2-030; FR-§16-L3B-037 |
| T-L0-E2E-001 | L0 | E2E | T4 | FR-§16-L0-001 | L0 vertical slice smoke | Run the user-visible or operator-visible happy path for L0 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L1-E2E-001 | L1 | E2E | T4 | FR-§16-L1-001 | L1 vertical slice smoke | Run the user-visible or operator-visible happy path for L1 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L2-E2E-001 | L2 | E2E | T4 | FR-§16-L2-001 | L2 vertical slice smoke | Run the user-visible or operator-visible happy path for L2 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L2.5-E2E-001 | L2.5 | E2E | T4 | FR-§16-L2.5-001 | L2.5 vertical slice smoke | Run the user-visible or operator-visible happy path for L2.5 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L3A-E2E-002 | L3A | E2E | T4 | FR-§16-L3A-001 | L3A vertical slice smoke | Run the user-visible or operator-visible happy path for L3A and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L3B-E2E-003 | L3B | E2E | T4 | FR-§16-L3B-001 | L3B vertical slice smoke | Run the user-visible or operator-visible happy path for L3B and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L3.5-E2E-001 | L3.5 | E2E | T4 | FR-§16-L3.5-001 | L3.5 vertical slice smoke | Run the user-visible or operator-visible happy path for L3.5 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L4-E2E-001 | L4 | E2E | T4 | FR-§16-L4-001 | L4 vertical slice smoke | Run the user-visible or operator-visible happy path for L4 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L5-E2E-002 | L5 | E2E | T4 | FR-§16-L5-001 | L5 vertical slice smoke | Run the user-visible or operator-visible happy path for L5 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L6-E2E-001 | L6 | E2E | T4 | FR-§16-L6-001 | L6 vertical slice smoke | Run the user-visible or operator-visible happy path for L6 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L7-E2E-001 | L7 | E2E | T4 | FR-§16-L7-001 | L7 vertical slice smoke | Run the user-visible or operator-visible happy path for L7 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L8-E2E-001 | L8 | E2E | T4 | FR-§16-L8-001 | L8 vertical slice smoke | Run the user-visible or operator-visible happy path for L8 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L9-E2E-002 | L9 | E2E | T4 | FR-§16-L9-001 | L9 vertical slice smoke | Run the user-visible or operator-visible happy path for L9 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L10-E2E-001 | L10 | E2E | T4 | FR-§16-L10-001 | L10 vertical slice smoke | Run the user-visible or operator-visible happy path for L10 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L11-E2E-001 | L11 | E2E | T4 | FR-§16-L11-001 | L11 vertical slice smoke | Run the user-visible or operator-visible happy path for L11 and assert the layer goal is achieved without activating later-layer capabilities. |
| T-L0-CC-030 | L0 | CC | T2/T3 | FR-CC-001, FR-§16-L0-001 | FR-CC-001 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-010 | L1 | CC | T2/T3 | FR-CC-001, FR-§16-L1-001 | FR-CC-001 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-022 | L2 | CC | T2/T3 | FR-CC-001, FR-§16-L2-001 | FR-CC-001 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-011 | L3A | CC | T2/T3 | FR-CC-001, FR-§16-L3A-001 | FR-CC-001 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-009 | L3B | CC | T2/T3 | FR-CC-001, FR-§16-L3B-001 | FR-CC-001 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-005 | L4 | CC | T2/T3 | FR-CC-001, FR-§16-L4-001 | FR-CC-001 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-006 | L5 | CC | T2/T3 | FR-CC-001, FR-§16-L5-001 | FR-CC-001 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-014 | L6 | CC | T2/T3 | FR-CC-001, FR-§16-L6-001 | FR-CC-001 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-018 | L8 | CC | T2/T3 | FR-CC-001, FR-§16-L8-001 | FR-CC-001 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-002 | L10 | CC | T2/T3 | FR-CC-001, FR-§16-L10-001 | FR-CC-001 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-001 | L11 | CC | T2/T3 | FR-CC-001, FR-§16-L11-001 | FR-CC-001 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-001, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-031 | L0 | CC | T2/T3 | FR-CC-002, FR-§16-L0-001 | FR-CC-002 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-011 | L1 | CC | T2/T3 | FR-CC-002, FR-§16-L1-001 | FR-CC-002 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-023 | L2 | CC | T2/T3 | FR-CC-002, FR-§16-L2-001 | FR-CC-002 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-012 | L3A | CC | T2/T3 | FR-CC-002, FR-§16-L3A-001 | FR-CC-002 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-010 | L3B | CC | T2/T3 | FR-CC-002, FR-§16-L3B-001 | FR-CC-002 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-006 | L4 | CC | T2/T3 | FR-CC-002, FR-§16-L4-001 | FR-CC-002 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-007 | L5 | CC | T2/T3 | FR-CC-002, FR-§16-L5-001 | FR-CC-002 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-015 | L6 | CC | T2/T3 | FR-CC-002, FR-§16-L6-001 | FR-CC-002 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-019 | L8 | CC | T2/T3 | FR-CC-002, FR-§16-L8-001 | FR-CC-002 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-003 | L10 | CC | T2/T3 | FR-CC-002, FR-§16-L10-001 | FR-CC-002 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-002 | L11 | CC | T2/T3 | FR-CC-002, FR-§16-L11-001 | FR-CC-002 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-002, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-032 | L0 | CC | T2/T3 | FR-CC-003, FR-§16-L0-001 | FR-CC-003 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-012 | L1 | CC | T2/T3 | FR-CC-003, FR-§16-L1-001 | FR-CC-003 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-024 | L2 | CC | T2/T3 | FR-CC-003, FR-§16-L2-001 | FR-CC-003 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-013 | L3A | CC | T2/T3 | FR-CC-003, FR-§16-L3A-001 | FR-CC-003 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-011 | L3B | CC | T2/T3 | FR-CC-003, FR-§16-L3B-001 | FR-CC-003 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-007 | L4 | CC | T2/T3 | FR-CC-003, FR-§16-L4-001 | FR-CC-003 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-008 | L5 | CC | T2/T3 | FR-CC-003, FR-§16-L5-001 | FR-CC-003 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-016 | L6 | CC | T2/T3 | FR-CC-003, FR-§16-L6-001 | FR-CC-003 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-020 | L8 | CC | T2/T3 | FR-CC-003, FR-§16-L8-001 | FR-CC-003 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-004 | L10 | CC | T2/T3 | FR-CC-003, FR-§16-L10-001 | FR-CC-003 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-003 | L11 | CC | T2/T3 | FR-CC-003, FR-§16-L11-001 | FR-CC-003 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-003, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-033 | L0 | CC | T2/T3 | FR-CC-004, FR-§16-L0-001 | FR-CC-004 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-013 | L1 | CC | T2/T3 | FR-CC-004, FR-§16-L1-001 | FR-CC-004 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-025 | L2 | CC | T2/T3 | FR-CC-004, FR-§16-L2-001 | FR-CC-004 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-014 | L3A | CC | T2/T3 | FR-CC-004, FR-§16-L3A-001 | FR-CC-004 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-012 | L3B | CC | T2/T3 | FR-CC-004, FR-§16-L3B-001 | FR-CC-004 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-008 | L4 | CC | T2/T3 | FR-CC-004, FR-§16-L4-001 | FR-CC-004 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-009 | L5 | CC | T2/T3 | FR-CC-004, FR-§16-L5-001 | FR-CC-004 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-017 | L6 | CC | T2/T3 | FR-CC-004, FR-§16-L6-001 | FR-CC-004 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-021 | L8 | CC | T2/T3 | FR-CC-004, FR-§16-L8-001 | FR-CC-004 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-005 | L10 | CC | T2/T3 | FR-CC-004, FR-§16-L10-001 | FR-CC-004 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-004 | L11 | CC | T2/T3 | FR-CC-004, FR-§16-L11-001 | FR-CC-004 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-004, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-034 | L0 | CC | T2/T3 | FR-CC-005, FR-§16-L0-001 | FR-CC-005 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-014 | L1 | CC | T2/T3 | FR-CC-005, FR-§16-L1-001 | FR-CC-005 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-026 | L2 | CC | T2/T3 | FR-CC-005, FR-§16-L2-001 | FR-CC-005 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-015 | L3A | CC | T2/T3 | FR-CC-005, FR-§16-L3A-001 | FR-CC-005 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-013 | L3B | CC | T2/T3 | FR-CC-005, FR-§16-L3B-001 | FR-CC-005 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-009 | L4 | CC | T2/T3 | FR-CC-005, FR-§16-L4-001 | FR-CC-005 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-010 | L5 | CC | T2/T3 | FR-CC-005, FR-§16-L5-001 | FR-CC-005 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-018 | L6 | CC | T2/T3 | FR-CC-005, FR-§16-L6-001 | FR-CC-005 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-022 | L8 | CC | T2/T3 | FR-CC-005, FR-§16-L8-001 | FR-CC-005 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-006 | L10 | CC | T2/T3 | FR-CC-005, FR-§16-L10-001 | FR-CC-005 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-005 | L11 | CC | T2/T3 | FR-CC-005, FR-§16-L11-001 | FR-CC-005 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-005, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-035 | L0 | CC | T2/T3 | FR-CC-006, FR-§16-L0-001 | FR-CC-006 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-015 | L1 | CC | T2/T3 | FR-CC-006, FR-§16-L1-001 | FR-CC-006 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-027 | L2 | CC | T2/T3 | FR-CC-006, FR-§16-L2-001 | FR-CC-006 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-016 | L3A | CC | T2/T3 | FR-CC-006, FR-§16-L3A-001 | FR-CC-006 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-014 | L3B | CC | T2/T3 | FR-CC-006, FR-§16-L3B-001 | FR-CC-006 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-010 | L4 | CC | T2/T3 | FR-CC-006, FR-§16-L4-001 | FR-CC-006 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-011 | L5 | CC | T2/T3 | FR-CC-006, FR-§16-L5-001 | FR-CC-006 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-019 | L6 | CC | T2/T3 | FR-CC-006, FR-§16-L6-001 | FR-CC-006 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-023 | L8 | CC | T2/T3 | FR-CC-006, FR-§16-L8-001 | FR-CC-006 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-007 | L10 | CC | T2/T3 | FR-CC-006, FR-§16-L10-001 | FR-CC-006 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-006 | L11 | CC | T2/T3 | FR-CC-006, FR-§16-L11-001 | FR-CC-006 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-006, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-036 | L0 | CC | T2/T3 | FR-CC-007, FR-§16-L0-001 | FR-CC-007 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-016 | L1 | CC | T2/T3 | FR-CC-007, FR-§16-L1-001 | FR-CC-007 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-028 | L2 | CC | T2/T3 | FR-CC-007, FR-§16-L2-001 | FR-CC-007 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-017 | L3A | CC | T2/T3 | FR-CC-007, FR-§16-L3A-001 | FR-CC-007 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-015 | L3B | CC | T2/T3 | FR-CC-007, FR-§16-L3B-001 | FR-CC-007 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-011 | L4 | CC | T2/T3 | FR-CC-007, FR-§16-L4-001 | FR-CC-007 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-012 | L5 | CC | T2/T3 | FR-CC-007, FR-§16-L5-001 | FR-CC-007 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-020 | L6 | CC | T2/T3 | FR-CC-007, FR-§16-L6-001 | FR-CC-007 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-024 | L8 | CC | T2/T3 | FR-CC-007, FR-§16-L8-001 | FR-CC-007 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-008 | L10 | CC | T2/T3 | FR-CC-007, FR-§16-L10-001 | FR-CC-007 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-007 | L11 | CC | T2/T3 | FR-CC-007, FR-§16-L11-001 | FR-CC-007 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-007, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-037 | L0 | CC | T2/T3 | FR-CC-008, FR-§16-L0-001 | FR-CC-008 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-017 | L1 | CC | T2/T3 | FR-CC-008, FR-§16-L1-001 | FR-CC-008 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-029 | L2 | CC | T2/T3 | FR-CC-008, FR-§16-L2-001 | FR-CC-008 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-018 | L3A | CC | T2/T3 | FR-CC-008, FR-§16-L3A-001 | FR-CC-008 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-016 | L3B | CC | T2/T3 | FR-CC-008, FR-§16-L3B-001 | FR-CC-008 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-012 | L4 | CC | T2/T3 | FR-CC-008, FR-§16-L4-001 | FR-CC-008 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-013 | L5 | CC | T2/T3 | FR-CC-008, FR-§16-L5-001 | FR-CC-008 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-021 | L6 | CC | T2/T3 | FR-CC-008, FR-§16-L6-001 | FR-CC-008 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-025 | L8 | CC | T2/T3 | FR-CC-008, FR-§16-L8-001 | FR-CC-008 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-009 | L10 | CC | T2/T3 | FR-CC-008, FR-§16-L10-001 | FR-CC-008 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-008 | L11 | CC | T2/T3 | FR-CC-008, FR-§16-L11-001 | FR-CC-008 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-008, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-038 | L0 | CC | T2/T3 | FR-CC-009, FR-§16-L0-001 | FR-CC-009 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-018 | L1 | CC | T2/T3 | FR-CC-009, FR-§16-L1-001 | FR-CC-009 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-030 | L2 | CC | T2/T3 | FR-CC-009, FR-§16-L2-001 | FR-CC-009 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-019 | L3A | CC | T2/T3 | FR-CC-009, FR-§16-L3A-001 | FR-CC-009 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-017 | L3B | CC | T2/T3 | FR-CC-009, FR-§16-L3B-001 | FR-CC-009 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-013 | L4 | CC | T2/T3 | FR-CC-009, FR-§16-L4-001 | FR-CC-009 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-014 | L5 | CC | T2/T3 | FR-CC-009, FR-§16-L5-001 | FR-CC-009 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-022 | L6 | CC | T2/T3 | FR-CC-009, FR-§16-L6-001 | FR-CC-009 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-026 | L8 | CC | T2/T3 | FR-CC-009, FR-§16-L8-001 | FR-CC-009 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-010 | L10 | CC | T2/T3 | FR-CC-009, FR-§16-L10-001 | FR-CC-009 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-009 | L11 | CC | T2/T3 | FR-CC-009, FR-§16-L11-001 | FR-CC-009 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-009, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L0-CC-039 | L0 | CC | T2/T3 | FR-CC-010, FR-§16-L0-001 | FR-CC-010 boundary enforcement at L0 | At the L0 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L1-CC-019 | L1 | CC | T2/T3 | FR-CC-010, FR-§16-L1-001 | FR-CC-010 boundary enforcement at L1 | At the L1 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L2-CC-031 | L2 | CC | T2/T3 | FR-CC-010, FR-§16-L2-001 | FR-CC-010 boundary enforcement at L2 | At the L2 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-CC-020 | L3A | CC | T2/T3 | FR-CC-010, FR-§16-L3A-001 | FR-CC-010 boundary enforcement at L3A | At the L3A boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3B-CC-018 | L3B | CC | T2/T3 | FR-CC-010, FR-§16-L3B-001 | FR-CC-010 boundary enforcement at L3B | At the L3B boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L4-CC-014 | L4 | CC | T2/T3 | FR-CC-010, FR-§16-L4-001 | FR-CC-010 boundary enforcement at L4 | At the L4 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L5-CC-015 | L5 | CC | T2/T3 | FR-CC-010, FR-§16-L5-001 | FR-CC-010 boundary enforcement at L5 | At the L5 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L6-CC-023 | L6 | CC | T2/T3 | FR-CC-010, FR-§16-L6-001 | FR-CC-010 boundary enforcement at L6 | At the L6 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L8-CC-027 | L8 | CC | T2/T3 | FR-CC-010, FR-§16-L8-001 | FR-CC-010 boundary enforcement at L8 | At the L8 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L10-CC-011 | L10 | CC | T2/T3 | FR-CC-010, FR-§16-L10-001 | FR-CC-010 boundary enforcement at L10 | At the L10 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L11-CC-010 | L11 | CC | T2/T3 | FR-CC-010, FR-§16-L11-001 | FR-CC-010 boundary enforcement at L11 | At the L11 boundary, seed a violating fixture for FR-CC-010, exercise API/service/worker/UI paths where applicable, and assert the operation blocks or downgrades at service/data level with an auditable quality/check row. |
| T-L3A-IT-042 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-001 replay_assets transition | Drive the replay_assets durable-state machine through created -> upload_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-043 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-002 replay_assets transition | Drive the replay_assets durable-state machine through upload_pending -> uploaded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-044 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-003 replay_assets transition | Drive the replay_assets durable-state machine through uploaded -> checksum_verified; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-045 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-004 replay_assets transition | Drive the replay_assets durable-state machine through checksum_verified -> metadata_extracting; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-046 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-005 replay_assets transition | Drive the replay_assets durable-state machine through metadata_extracting -> metadata_ready; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-047 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-006 replay_assets transition | Drive the replay_assets durable-state machine through metadata_ready -> linked_to_match; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-048 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-007 replay_assets transition | Drive the replay_assets durable-state machine through linked_to_match -> renderable_candidate; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-029 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-001 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through created -> render_planning; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-030 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-002 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through render_planning -> waiting_for_supported_environment; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the sou |
| T-L3B-IT-031 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-003 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through waiting_for_supported_environment -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of tr |
| T-L3B-IT-032 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-004 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through queued -> leased; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-033 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-005 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through leased -> worker_preflight; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-034 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-006 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through worker_preflight -> rendering; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-035 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-007 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through rendering -> artifact_uploading; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3B-IT-036 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-008 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through artifact_uploading -> artifact_verifying; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth |
| T-L3B-IT-037 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-009 replay_render_jobs transition | Drive the replay_render_jobs durable-state machine through artifact_verifying -> completed; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-049 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-001 vod_assets transition | Drive the vod_assets durable-state machine through created -> upload_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-050 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-002 vod_assets transition | Drive the vod_assets durable-state machine through upload_pending -> uploaded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-051 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-003 vod_assets transition | Drive the vod_assets durable-state machine through uploaded -> checksum_verified; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-052 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-004 vod_assets transition | Drive the vod_assets durable-state machine through checksum_verified -> probing; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-053 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-005 vod_assets transition | Drive the vod_assets durable-state machine through probing -> ready_for_analysis; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-054 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-006 vod_assets transition | Drive the vod_assets durable-state machine through ready_for_analysis -> analysis_linked; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-055 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-007 vod_assets transition | Drive the vod_assets durable-state machine through analysis_linked -> archived; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-056 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-001 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through created -> credit_hold_pending; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-057 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-002 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through credit_hold_pending -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-058 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-003 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through queued -> selecting_segments; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-059 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-004 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through selecting_segments -> analyzing_segments; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-060 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-005 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through analyzing_segments -> merging_observations; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of trut |
| T-L3A-IT-061 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-006 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through merging_observations -> generating_findings; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of tru |
| T-L3A-IT-062 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-007 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through generating_findings -> quality_checking; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-063 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-008 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through quality_checking -> awaiting_user_acceptance_for_partial; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the  |
| T-L3A-IT-064 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-009 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through awaiting_user_acceptance_for_partial -> publishing; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source |
| T-L3A-IT-065 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-010 vod_analysis_jobs transition | Drive the vod_analysis_jobs durable-state machine through publishing -> completed; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-066 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-SEG-001 vod_segments transition | Drive the vod_segments durable-state machine through candidate -> selected; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-067 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-SEG-002 vod_segments transition | Drive the vod_segments durable-state machine through selected -> queued; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-068 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-SEG-003 vod_segments transition | Drive the vod_segments durable-state machine through queued -> running; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L3A-IT-069 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-SEG-004 vod_segments transition | Drive the vod_segments durable-state machine through running -> succeeded; assert allowed transition succeeds, illegal predecessor transition fails, audit/event row is written, and queued worker state never becomes the source of truth. |
| T-L2-CC-032 | L2 | CC | T2/T3 | FR-§9.8-066, FR-CC-009 | Quality gate class: source_eligibility | Inject a fixture that violates only source_eligibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-033 | L2 | CC | T2/T3 | FR-§9.8-067, FR-CC-009 | Quality gate class: evidence_normalization | Inject a fixture that violates only evidence_normalization; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-034 | L2 | CC | T2/T3 | FR-§9.8-068, FR-CC-009 | Quality gate class: candidate_claim_generation | Inject a fixture that violates only candidate_claim_generation; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-035 | L2 | CC | T2/T3 | FR-§9.8-069, FR-CC-009 | Quality gate class: model_structured_output | Inject a fixture that violates only model_structured_output; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-036 | L2 | CC | T2/T3 | FR-§9.8-070, FR-CC-009 | Quality gate class: claim_evidence_compatibility | Inject a fixture that violates only claim_evidence_compatibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-037 | L2 | CC | T2/T3 | FR-§9.8-071, FR-CC-009 | Quality gate class: timestamp_alignment | Inject a fixture that violates only timestamp_alignment; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-038 | L2 | CC | T2/T3 | FR-§9.8-072, FR-CC-009 | Quality gate class: role_rank_fit | Inject a fixture that violates only role_rank_fit; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-039 | L2 | CC | T2/T3 | FR-§9.8-073, FR-CC-009 | Quality gate class: actionability | Inject a fixture that violates only actionability; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-040 | L2 | CC | T2/T3 | FR-§9.8-074, FR-CC-009 | Quality gate class: positive_evidence | Inject a fixture that violates only positive_evidence; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-041 | L2 | CC | T2/T3 | FR-§9.8-075, FR-CC-009 | Quality gate class: prioritization | Inject a fixture that violates only prioritization; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-042 | L2 | CC | T2/T3 | FR-§9.8-076, FR-CC-009 | Quality gate class: final_prose | Inject a fixture that violates only final_prose; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-043 | L2 | CC | T2/T3 | FR-§9.8-077, FR-CC-009 | Quality gate class: publication | Inject a fixture that violates only publication; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-044 | L2 | CC | T2/T3 | FR-§9.8-078, FR-CC-009 | Quality gate class: memory_eligibility | Inject a fixture that violates only memory_eligibility; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-045 | L2 | CC | T2/T3 | FR-§9.8-079, FR-CC-009 | Quality gate class: chat_retrieval | Inject a fixture that violates only chat_retrieval; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-046 | L2 | CC | T2/T3 | FR-§9.8-080, FR-CC-009 | Quality gate class: chat_answer | Inject a fixture that violates only chat_answer; assert the gate records a blocking or downgrade result and downstream publication/memory/chat behavior follows the gate semantics. |
| T-L2-CC-047 | L2 | CC | T2/T3 | FR-§9.8-066, FR-§9.8-067, FR-§9.8-068, FR-§9.8-069, FR-§9.8-070, FR-§9.8-071, FR-§9.8-072, FR-§9.8-073, FR-§9.8-074, FR-§9.8-075, FR-§9.8-076, FR-§9.8-077, FR-§9.8-078, FR-§9.8-079, FR-§9.8-080, FR-CC-009 | Quality gate order is deterministic | Run a report generation trace and assert the validator order is source_eligibility -> evidence_normalization -> candidate_claim_generation -> model_structured_output -> claim/evidence_compatibility -> timestamp_alignment -> role/rank_fit -> actionability -> po |
| T-L0-IT-066 | L0 | IT | T2/T3 | FR-§8.1-056 | Migration boundary: L0 Production migrations | SQL-introspect Postgres and schema packages for `users`, tenant primitives, consent/export/deletion requests, source lifecycle, storage objects, analysis jobs, support-label enums, minimal model attempts; assert production migrations exist only for production  |
| T-L0-IT-067 | L0 | IT | T2/T3 | FR-§8.1-056 | Migration boundary: L0 Shared schema stubs only | SQL-introspect Postgres and schema packages for report/finding/claim/evidence JSON schemas plus VOD/chat/habit citation shapes; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate en |
| T-L0-IT-068 | L0 | IT | T2/T3 | FR-§8.1-056 | Migration boundary: L0 Must not migrate yet | SQL-introspect Postgres and schema packages for VOD assets, chat messages, practice habits, paid credits; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L1-IT-008 | L1 | IT | T2/T3 | FR-§8.1-057 | Migration boundary: L1 Production migrations | SQL-introspect Postgres and schema packages for Riot profiles/links, manual lookup, matches, raw snapshots, participants, `user_match_subjects`, derived metrics, initial evidence, review windows; assert production migrations exist only for production entries,  |
| T-L1-IT-009 | L1 | IT | T2/T3 | FR-§8.1-057 | Migration boundary: L1 Shared schema stubs only | SQL-introspect Postgres and schema packages for habit, chat, and VOD target schemas; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L1-IT-010 | L1 | IT | T2/T3 | FR-§8.1-057 | Migration boundary: L1 Must not migrate yet | SQL-introspect Postgres and schema packages for durable memory, private history chat, account-linked paid history from manual lookup; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migr |
| T-L2-IT-025 | L2 | IT | T2/T3 | FR-§8.1-058 | Migration boundary: L2 Production migrations | SQL-introspect Postgres and schema packages for reports, reviewed moments, findings, claims, claim evidence refs, optional summary refs, quality checks; assert production migrations exist only for production entries, shared stubs exist only as schema contracts |
| T-L2-IT-026 | L2 | IT | T2/T3 | FR-§8.1-058 | Migration boundary: L2 Shared schema stubs only | SQL-introspect Postgres and schema packages for chat answer schema and VOD observation schema; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L2-IT-027 | L2 | IT | T2/T3 | FR-§8.1-058 | Migration boundary: L2 Must not migrate yet | SQL-introspect Postgres and schema packages for `coach_knowledge_chunks`, `coach_chat_messages`, VOD assets; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L2.5-IT-006 | L2.5 | IT | T2/T3 | FR-§8.1-059 | Migration boundary: L2.5 Production migrations | SQL-introspect Postgres and schema packages for subscription entitlements, usage events, report entitlement snapshots; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are |
| T-L2.5-IT-007 | L2.5 | IT | T2/T3 | FR-§8.1-059 | Migration boundary: L2.5 Shared schema stubs only | SQL-introspect Postgres and schema packages for credit ledger schema, billing event schema, share-link schema; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L2.5-IT-008 | L2.5 | IT | T2/T3 | FR-§8.1-059 | Migration boundary: L2.5 Must not migrate yet | SQL-introspect Postgres and schema packages for Stripe billing records, VOD credit ledger, chat, share links unless sharing explicitly ships; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must- |
| T-L3A-IT-070 | L3A | IT | T2/T3 | FR-§8.1-060 | Migration boundary: L3 Production migrations | SQL-introspect Postgres and schema packages for replay assets, replay render jobs, VOD assets/jobs/segments, render environment/worker health if needed, VOD consent fields; assert production migrations exist only for production entries, shared stubs exist only |
| T-L3A-IT-071 | L3A | IT | T2/T3 | FR-§8.1-060 | Migration boundary: L3 Shared schema stubs only | SQL-introspect Postgres and schema packages for full-game VOD schema and native local logs; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L3A-IT-072 | L3A | IT | T2/T3 | FR-§8.1-060 | Migration boundary: L3 Must not migrate yet | SQL-introspect Postgres and schema packages for persistent memory writes unless Layer 4 active; broad chat chunks; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are abs |
| T-L4-IT-011 | L4 | IT | T2/T3 | FR-§8.1-061 | Migration boundary: L4 Production migrations | SQL-introspect Postgres and schema packages for mistake patterns, mistake occurrences, practice habits, habit attempts, user finding feedback; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must |
| T-L4-IT-012 | L4 | IT | T2/T3 | FR-§8.1-061 | Migration boundary: L4 Shared schema stubs only | SQL-introspect Postgres and schema packages for chat memory citations; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L4-IT-013 | L4 | IT | T2/T3 | FR-§8.1-061 | Migration boundary: L4 Must not migrate yet | SQL-introspect Postgres and schema packages for paid credits unless Layer 5 active; native local capture; assert production migrations exist only for production entries, shared stubs exist only as schema contracts, and must-not-migrate entries are absent. |
| T-L1-IT-011 | L1 | IT | T2/T3 | FR-§8.1-057 | Layer 1 practice_habits absence audit | After Layer 1 migrations, introspect Postgres and assert practice_habits, habit_attempts, mistake_patterns, and coach_chat_messages do not exist. |
| T-L4-IT-014 | L4 | IT | T2/T3 | FR-§8.1-061, FR-§16-L4-008 | Layer 4 practice_habits presence audit | After Layer 4 migrations, introspect Postgres and assert practice_habits exists with cue, target_window, success_metric, evidence_requirement, status, created_at, and completed_at columns. |
| T-L3B-CT-011 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: invalid_replay | Mock render worker returns invalid_replay; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-012 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_hash_mismatch | Mock render worker returns replay_hash_mismatch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-013 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_upload_incomplete | Mock render worker returns replay_upload_incomplete; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-014 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_metadata_unreadable | Mock render worker returns replay_metadata_unreadable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-015 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: match_link_failed | Mock render worker returns match_link_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-016 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: target_participant_not_found | Mock render worker returns target_participant_not_found; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-017 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: unsupported_patch | Mock render worker returns unsupported_patch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-018 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: patch_environment_missing | Mock render worker returns patch_environment_missing; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-019 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: client_install_unavailable | Mock render worker returns client_install_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-020 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: client_launch_failed | Mock render worker returns client_launch_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-021 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: client_auth_required | Mock render worker returns client_auth_required; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-022 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: client_terms_or_update_blocked | Mock render worker returns client_terms_or_update_blocked; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-023 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: client_update_in_progress | Mock render worker returns client_update_in_progress; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-024 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: anti_cheat_or_policy_blocked | Mock render worker returns anti_cheat_or_policy_blocked; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-025 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_api_disabled | Mock render worker returns replay_api_disabled; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-026 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_api_unavailable | Mock render worker returns replay_api_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-027 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_api_schema_changed | Mock render worker returns replay_api_schema_changed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-028 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_load_failed | Mock render worker returns replay_load_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-029 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: replay_seek_failed | Mock render worker returns replay_seek_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-030 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: recording_start_failed | Mock render worker returns recording_start_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-031 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: recording_poll_timeout | Mock render worker returns recording_poll_timeout; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-032 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: recording_output_missing | Mock render worker returns recording_output_missing; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-033 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: recording_codec_unsupported | Mock render worker returns recording_codec_unsupported; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-034 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: render_output_corrupt | Mock render worker returns render_output_corrupt; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-035 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: render_output_too_large | Mock render worker returns render_output_too_large; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-036 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: upload_failed | Mock render worker returns upload_failed; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-037 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: checksum_mismatch | Mock render worker returns checksum_mismatch; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-038 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: alignment_low | Mock render worker returns alignment_low; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-039 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: capacity_unavailable | Mock render worker returns capacity_unavailable; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-040 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: worker_preempted | Mock render worker returns worker_preempted; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-041 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: worker_unhealthy | Mock render worker returns worker_unhealthy; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-042 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: budget_exceeded | Mock render worker returns budget_exceeded; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-043 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: user_cancelled | Mock render worker returns user_cancelled; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-CT-044 | L3B | CT | T2/T3 | FR-§10.3-013, FR-§10.3-014, FR-§10.3-015, FR-§10.3-016, FR-§10.3-017, FR-§10.3-018, FR-§10.3-019, FR-§14.4.1-013, FR-§16-L3B-033, FR-§16-L3B-034 | Render failure enum: source_deleted | Mock render worker returns source_deleted; assert API persists the exact enum, maps the user-visible message and next actions, preserves/refunds review unit semantics, and never fabricates VOD evidence. |
| T-L3B-E2E-004 | L3B | E2E | T4 | FR-§16-L3B-025, FR-§16-L3B-040, FR-§10.3-013 | Patch rollover render canary | In a gated real render environment, run one current-patch successful render, roll the environment to the next patch, submit the old replay, and assert status becomes unsupported_patch with review-unit restoration and fallback options. |
| T-L3B-IT-038 | L3B | IT | T3 | FR-§16-L3B-014, FR-§13.2-026, FR-§13.2-027, FR-§13.2-028, FR-§13.2-029, FR-§13.2-030 | Rendered output integrity gates vod_confirmed | Persist a rendered asset with checksums and alignment confidence below and above threshold; assert only the above-threshold visible clip can create vod_confirmed claim evidence. |
| T-L4-UT-140 | L4 | UT | T1 | FR-§8.4-039, FR-§8.4-040, FR-§8.4-041, FR-ADR-008-001 | Mistake memory promotion threshold table | Parametrize watchlist 1.40, active 2.20, and current_focus highest-priority cluster histories; assert exact state transitions and caps for stat_inferred and limited_data contributions. |
| T-L4-UT-141 | L4 | UT | T1 | FR-§8.4-033, FR-§8.4-035, FR-§8.4-047, FR-§8.4-048 | Occurrence weight table by support label | Feed N=10 same-pattern synthetic findings across vod_confirmed, local_log_supported, timeline_supported, stat_inferred, limited_data, knowledge_only, wrong, and needs_video; assert promotion scores match the base/capped weights. |
| T-L2-UX-086 | L2 | UX | T4 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | 90-second readability viewport 320 | Playwright renders the Coach Card at 320px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| T-L2-UX-087 | L2 | UX | T4 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | 90-second readability viewport 768 | Playwright renders the Coach Card at 768px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| T-L2-UX-088 | L2 | UX | T4 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | 90-second readability viewport 1280 | Playwright renders the Coach Card at 1280px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| T-L2-UX-089 | L2 | UX | T4 | FR-§9.8-032, FR-§9.8-033, FR-§9.8-034, FR-§9.8-035, FR-§9.8-036, FR-§16-L2-002 | 90-second readability viewport 1920 | Playwright renders the Coach Card at 1920px width; assert verdict, primary habit, and positive behavior are in the first viewport before charts, tabs, filters, or upgrade copy. |
| T-L2-UX-090 | L2 | UX | T4 | FR-§9.8-032, FR-§12.4-001 | Coach Card keyboard order | Tab through the report page and assert focus order reaches verdict, habit, positive, and evidence affordance before charts, filters, or secondary shelves. |
| T-CC-SEC-034 | CC | SEC | T3 | FR-CC-004, FR-§4.6-002, FR-§4.6-003, FR-§7.1-014 | Source deletion five-layer soak | Insert source -> snapshot -> derived metric -> evidence -> claim -> finding -> report -> chat chunk -> memory occurrence; delete the source and immediately assert retrieval_allowed=false or signed_url_allowed=false for every descendant before async hard deleti |
| T-CC-IT-012 | CC | IT | T2/T3 | FR-CC-007, FR-§9.8-001, FR-§9.8-002, FR-§9.8-003, FR-§9.8-004 | Evidence spine property invariant | Property-based generator creates findings/claims/evidence refs; assert no published finding has zero claims and no claim has zero primary evidence unless support_label=limited_data with a limitation claim. |
| T-CC-IT-013 | CC | IT | T2/T3 | FR-CC-004, FR-CC-007, FR-§9.8-023, FR-§9.8-024 | Deleted source report render fail | Render a report whose finding/claim/evidence references a deleted source; assert service-layer render fails or retracts/downgrades before UI receives payload. |
| T-CC-CC-038 | CC | CC | T2/T3 | FR-CC-001, FR-CC-006, FR-§9.8-026, FR-§14.3-025, FR-§14.6-013 | Active source session API and worker lockout | For source_session.state in created, ingesting, and unfinalized, hit report, chat, evidence, and job-scheduling paths; assert API rejects and workers do not claim jobs. |
| T-L6-IT-006 | L6 | IT | T2/T3 | FR-CC-006, FR-§8.6-015, FR-§8.6-032, FR-§14.6-013 | Active chat retrieval gate with real Postgres | Seed active source session and eligible-looking chunks in Postgres; assert chat retrieval query returns zero chunks and records active_match_lockout boundary claim. |
| T-L3A-IT-073 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-RA-TERMINAL replay_assets terminal states | Drive replay_assets into upload_expired, invalid_replay, match_link_failed, and deleted terminal states; assert no invalid recovery transition succeeds and lifecycle effects are durable. |
| T-L3B-IT-039 | L3B | IT | T3 | FR-§10.0-008 | ST-§10.0-RRJ-TERMINAL replay_render_jobs terminal states | Drive replay_render_jobs into each alternate/terminal state; assert retryability, fallback, credit action, cancellation, and source-deletion behavior match the state. |
| T-L3A-IT-074 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VA-TERMINAL vod_assets terminal states | Drive vod_assets into upload_expired, invalid_file, probe_failed, and deleted terminal states; assert signed URLs and analysis eligibility are revoked. |
| T-L3A-IT-075 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-VAJ-TERMINAL vod_analysis_jobs terminal states | Drive vod_analysis_jobs into completed_partial, limited_data, needs_more_context, failed_retryable, failed_final, cancel_requested, cancelled, and source_deleted states; assert publication and review-unit semantics are correct. |
| T-L3A-IT-076 | L3A | IT | T3 | FR-§10.0-008 | ST-§10.0-SEG-TERMINAL vod_segments terminal states | Drive vod_segments into skipped_budget, skipped_duplicate, failed_retryable, and failed_final terminal states; assert failed segments cannot create evidence or claims. |
| T-L3B-CC-900 | L3B | CC | T2/T3 | FR-CC-010, FR-§2.0-015, FR-§8.2-015, FR-§8.2-017, FR-§8.2-038, FR-§9.8-020, FR-§10.6-045, FR-§10.6-046, FR-§13.2-026, FR-§13.2-030, FR-§16-L3B-037 | Replay-world VOD is not player POV | Insert camera-awareness/cursor/screen-attention claim with replay_world_vod evidence and assert vod_confirmed is downgraded; repeat with uploaded_player_pov_vod and assert vod_confirmed is upheld. |
| T-L4-IT-900 | L4 | IT | T2/T3 | FR-CC-005, FR-§8.1-042, FR-§8.1-043, FR-§8.4-036, FR-§9.8-025, FR-§14.1-018, FR-§14.5-016, FR-§16-L1-016, FR-§16-L4-019 | Manual-preview durable-feature DB/service gate | Attempt manual-preview inserts for mistake_pattern_occurrences, coach_chat_threads, share_links, and account-linked paid history; assert DB constraint violation or service-layer reject plus no durable row. |
| T-L4-UT-142 | L4 | UT | T1 | FR-§8.4-031, FR-§8.4-039, FR-§8.4-040, FR-§8.4-041, FR-§8.4-042, FR-§8.4-043, FR-§8.4-047, FR-§8.4-048, FR-§9.7-018, FR-§9.7-019, FR-§9.7-022 | Ten-history promotion matrix | Parametrize 10 hand-authored occurrence histories across timeline, VOD, local-log, stat, limited-data, wrong, needs-video, and positive cases; assert exact scores, caps, and promoted states. |
| T-L4-IT-901 | L4 | IT | T2/T3 | FR-§8.4-044, FR-§8.4-045, FR-§8.4-046, FR-§9.7-023, FR-CC-004 | Promotion persistence and recalculation | Persist promotion histories in real Postgres, delete a source, and assert pattern scores, active/current-focus state, retrieval eligibility, and occurrence audit rows recalculate before reports/chat cite memory. |
| T-L3A-IT-900 | L3A | IT | T3 | FR-§10.0-008, FR-§10.1-024, FR-§10.1-025, FR-§16-L3B-038 | Completed partial without limited data | One optional/supporting window fails while required completed window is strong; assert completed_partial=true, limited_data=false, no failed-window claims, and partial-result credit policy. |
| T-L3A-IT-901 | L3A | IT | T3 | FR-§10.0-008, FR-§10.1-024, FR-§10.3-018, FR-§16-L3B-038 | Limited data without completed partial | All windows complete but evidence/alignment is weak; assert completed_partial=false, limited_data=true, decisive claims downgrade/block, and copy explains weak evidence. |
| T-L3A-IT-902 | L3A | IT | T3 | FR-§10.0-008, FR-§10.1-024, FR-§10.1-025, FR-§16-L3B-038 | Completed partial plus limited data | Some windows fail and completed evidence is weak; assert both conditions are represented independently and credits consume only after explicit user acceptance. |
| T-L5-IT-900 | L5 | IT | T2/T3 | FR-§16.0-025, FR-§16.0-026, FR-§16.0-027, FR-§16.0-028, FR-§18.0-014 | Layer 0-5 coherence gate | At L5, introspect migrations/routes/flags and assert native/local capture, full-game VOD/replay automation, full-history chat, and broad dashboard production paths are absent or disabled while the all-role/rank selected-window depth track is represented. |
| T-L5-UT-900 | L5 | UT | T1 | FR-§9.2-015, FR-§5.1-010, FR-§5.1-030, FR-§5.1-031 | Free report cap | Generate Free Coach Memo with many candidates; assert exactly one primary finding, one positive behavior, one habit, and no competing secondary material. |
| T-L5-UT-901 | L5 | UT | T1 | FR-§9.2-016, FR-§5.2-039, FR-§5.2-043, FR-§5.2-044 | Core report cap | Generate Core report with enough evidence for more findings; assert 3-6 findings at most and one primary habit stays dominant. |
| T-L5-UT-902 | L5 | UT | T1 | FR-§9.2-018, FR-§5.3-002, FR-§5.3-017, FR-§5.3-020 | Selected-moment Pro/VOD cap | Generate selected-moment Pro/VOD review; assert one primary clip-linked Coach Card plus supporting notes tied to the same habit, with no full-game expansion. |
| T-L9-UT-900 | L9 | UT | T1 | FR-§9.2-019, FR-§10.6-001, FR-§10.6-009, FR-§16-L9-012 | Full-game Pro/VOD cap | Generate Layer 9 full-game VOD notebook; assert 10-25 grouped findings and one first-screen habit with evidence-backed major findings. |
| T-L9-CC-900 | L9 | CC | T2/T3 | FR-CC-009, FR-§9.2-019, FR-§9.8-051, FR-§9.8-054, FR-§9.8-065 | Pro/VOD weak-evidence failure despite cap | Feed 25 weak/unsupported candidate findings; assert report fails or downgrades instead of publishing to fill the cap. |
| T-L3A-CT-900 | L3A | CT | T2/T3 | FR-§6.1-017, FR-§14.4.2-001, FR-§14.4.2-002, FR-ADR-013-010 | OpenAI Responses Structured Outputs contract | Use OpenAI Responses API mock/cassette to assert structured-output wire compatibility, enum/evidence validation, and prompt/model/generator version persistence. |
| T-L3A-IT-903 | L3A | IT | T2/T3 | FR-§8.1-055, FR-ADR-012-007, FR-§14.4.2-006 | Report regeneration creates revision | Regenerate same input_digest with newer generator_version; assert new report row with supersedes_report_id and old published row not mutated. |
| T-CC-CT-900 | CC | CT | T2/T3 | FR-CC-009 | Test ID append-only audit | Compare current registry to previous committed snapshot; assert existing test IDs are not renumbered or reused and deprecated tests remain with replacement pointers. |
| T-L0-CT-900 | L0 | CT | T2/T3 | FR-§6.1-001, FR-§6.1-002, FR-§16-L0-002 | Layer 0 pnpm scaffold install | From a clean checkout, run pnpm install at repo root; assert pnpm workspace and single lockfile policy. |
| T-L0-CT-901 | L0 | CT | T2/T3 | FR-§6.1-005, FR-§6.1-008, FR-§6.1-009, FR-§16-L0-002 | Layer 0 uv service sync | Run uv sync in services/api, services/workers, and services/replay-renderer; assert service pyproject files are valid and no competing Python package manager appears. |
| T-L0-IT-900 | L0 | IT | T2/T3 | FR-§6.1-006, FR-§6.1-013, FR-§8.1-056, FR-§16-L0-008 | Layer 0 empty migration gate | Apply Alembic from empty Postgres to L0 head; assert L0 schema exists and future-layer production tables do not. |
| T-L0-E2E-900 | L0 | E2E | T4 | FR-§6.1-003, FR-§12.1-001, FR-§16-L0-003 | Layer 0 web shell smoke | Start the Next.js shell and assert the placeholder product surface renders without dashboard/native-capture affordances. |
| T-L0-IT-901 | L0 | IT | T2/T3 | FR-§6.1-005, FR-§14.1-001, FR-§16-L0-004 | Layer 0 API health smoke | Start FastAPI and assert /health returns HTTP 200 with safe dependency status and no secrets. |
| T-L0-IT-902 | L0 | IT | T2/T3 | FR-§6.1-014, FR-§6.3-003, FR-ADR-013-006 | Layer 0 pgvector deferral gate | Assert pgvector is absent or inert before retrieval layers and enabled with tenant/source metadata at Layer 6. |
| T-L0-CT-902 | L0 | CT | T2/T3 | FR-§6.1-007, FR-§7.1-017, FR-§8.2-001, FR-§8.2-044, FR-§16-L0-009 | Layer 0 coaching schema export gate | Build packages/coaching-schema and assert TS exports, JSON Schema emission, canonical support-label acceptance, and legacy-label rejection. |
| T-L0-IT-903 | L0 | IT | T2/T3 | FR-§6.1-013, FR-§6.1-014, FR-§6.1-016, FR-§14.7-017 | Layer 0 docker compose contract | Bring up infra/docker/docker-compose.yml and assert Postgres, Redis, MinIO, and optional mock-render-worker health checks pass with documented ports and volumes. |
| T-CC-CC-900 | CC | CC | T2/T3 | FR-CC-001, FR-CC-006, FR-§1.0-008, FR-§1.0-009, FR-§3.5-004, FR-§9.8-060, FR-§9.9-023, FR-§14.3-025, FR-§14.6-013 | Exhaustive not-yet-post-game compliance matrix | For created, ingesting, and unfinalized source sessions, every coaching-capable API, worker, chat, memory, share/export, and model-context path rejects with error_code=not_yet_post_game and claims zero jobs/chunks. |
| T-L2-IT-900 | L2 | IT | T2/T3 | FR-§9.8-055, FR-§9.8-070, FR-§9.8-077, FR-CC-007, FR-CC-009 | Missing evidence retry/downgrade flow | Run the quality pipeline against a candidate claim missing evidence refs; assert retry attachment, persisted quality attempts, and downgrade/removal before publication. |
| T-L2-IT-901 | L2 | IT | T2/T3 | FR-§9.8-056, FR-§9.8-074, FR-CC-009 | Missing positive retry/limited-data flow | Search same-match positives when a positive observation is missing; assert evidenced strength selection or limited_data without invented praise. |
| T-L2-IT-902 | L2 | IT | T2/T3 | FR-§9.8-057, FR-§9.8-072, FR-CC-009 | Unsupported role/rank retry flow | Regenerate only the affected module with stricter role/rank context and prevent invalid prose from publishing. |
| T-L2-IT-903 | L2 | IT | T2/T3 | FR-§9.8-058, FR-§9.8-075, FR-§9.8-076 | Overlong report rerank/collapse flow | Rerank and collapse low-impact findings before publication while keeping one primary habit dominant. |
| T-L2-IT-904 | L2 | IT | T2/T3 | FR-§9.8-059, FR-§9.8-060, FR-CC-001, FR-CC-006, FR-CC-009 | Live-advice fail-closed flow | Fail reports with live advice, hidden information, cross-user evidence, deleted-source evidence, or alternate-MMR language until prompt/schema correction metadata exists. |
| T-L2-IT-905 | L2 | IT | T2/T3 | FR-§9.8-007, FR-§9.8-077, FR-CC-009 | Primary habit publication constraint | Reject zero or multiple primary habits with transaction rollback, quality-check failure row, and no published report revision. |
| T-L3B-IT-900 | L3B | IT | T3 | FR-§10.0-008, FR-§10.3-004, FR-§10.3-005, FR-§10.3-014, FR-§16-L3B-034 | Replay render alternate transition matrix | Parametrize retryable/final lease failure, supported-environment routing, fallback-video routing, and cancellation paths for replay_render_jobs. |
| T-L3A-IT-904 | L3A | IT | T3 | FR-CC-004, FR-§7.1-014, FR-§10.0-008, FR-§10.1-034 | Source-deleted transition from every state | Delete the source from every non-terminal state in all five VOD/replay machines; assert retrieval disablement, lease cancellation, signed URL revocation, and write suppression. |
| T-L3A-IT-905 | L3A | IT | T3 | FR-§10.0-008 | State transition manifest sync | Compare the implementation transition manifest to PLAN.md §10.0 and assert every transition has a TDD test ID. |
| T-L2-PERF-900 | L2 | PERF | T4 | FR-§1.4-008, FR-§9.8-049, FR-§16-L2-001 | Coach Card generation latency | Generate timeline-supported Coach Cards under cassette replay and assert configured interactive-beta P50/P95 budgets. |
| T-L2-UX-900 | L2 | UX | T4 | FR-§12.4-018, FR-§16-L2-002 | Warm report page LCP | Run Playwright against a warm report page and assert LCP < 2s with verdict, positive behavior, and habit visible. |
| T-L2-UX-901 | L2 | UX | T4 | FR-§9.8-007, FR-§9.8-032, FR-§16-L2-002 | Primary habit first viewport | Render report page at mobile and desktop widths; assert the primary next-game habit appears with verdict and positive behavior before secondary material. |
| T-L1-IT-900 | L1 | IT | T2/T3 | FR-§4.2-004, FR-§14.2-006, FR-§16-L1-006 | Riot 429 retry/idempotency | Mock Riot 429 retry headers and assert backoff, idempotency, and no duplicate snapshots/metrics/windows. |
| T-L3A-PERF-900 | L3A | PERF | T4 | FR-§10.0-004, FR-§10.0-005, FR-§10.0-006, FR-§10.1-025, FR-§14.4-007 | VOD worker crash/resume | Kill and restart the VOD worker mid-job; assert deterministic segment reuse, no double cost, and correct partial/limited status. |
| T-L6-PERF-900 | L6 | PERF | T4 | FR-§9.9-017, FR-§9.9-020, FR-§9.9-023, FR-§16-L6-010 | Cited scoped chat latency | Assert chat filters tenant/source before ranking, excludes active chunks, cites reviewed evidence, and meets configured beta latency budget. |
| T-L8-PERF-900 | L8 | PERF | T4 | FR-§16-L8-017, FR-§16-L8-018, FR-§16-L8-019, FR-§16-L8-020, FR-§16-L8-021, FR-§16-L8-022, FR-§16-L8-023, FR-§16-L8-024, FR-§16-L8-025 | Layer 8 readiness gate | CI meta-test checks all nine L8 entry criteria, writes tests/shared/manifests/layer_8_readiness.yaml, and blocks L8 work until every criterion passes. |

## Downstream Consumption Rules

- Strategy SOT #3 must cite test IDs from this document as phase gates.
- Beads must embed the relevant FR IDs and test IDs, not prose-only summaries.
- Completion audits must verify every implemented test has the same setup, execution, assertion, and cleanup intent described here.
- Any spec change must update PLAN.md first, regenerate or manually update this coverage matrix, and re-run the drift checks from the bootstrap document.
