---
id: F03-S01
feature: F3
title: Collect the network values and change tickets from Mitsui
tier: integrate
executor: human
owner: Mike
repo: planning
status: blocked
sow: D2
due: 2026-11-18
blocked_by: [DEP-07, DEP-04]
depends_on_stories: [F01-S01]
params: [vpc_cidr, onprem_cidrs, palo_alto_public_ip, palo_alto_routing_type, sql_server_endpoints]
human_gates: [Matt Schiefelbein completes the Appendix C network sheet, Mitsui confirms CAB ticket numbers]
---

## Story

As Mike (project manager), I want every network value from the Appendix C sheet recorded as a parameter, so that the VPC and VPN code can switch from placeholders to real values with a config change.

## Context

Task list Wed Nov 18 (Solution Architect requests the Palo Alto details, items 3.1 and 3.2). Mitsui's side is due Fri Nov 20. Mike chases. Soma reviews the values. Changes to VPN, firewall and SQL may need CAB tickets (DEP-04).

## Acceptance criteria

1. Given the Appendix C sheet, when Matt returns it, then the Palo Alto model and PAN-OS version, public IP, routing type (and ASN for BGP), VPC CIDR, on-prem CIDRs (SQL Server subnets only), and the IP, instance and fixed port of each SQL Server are filled in.
   - gate: Matt Schiefelbein returns the sheet. Saved in `evidence/F03/appendix-c.md`.
2. Given the returned values, when they are entered in `config/parameters.md`, then `vpc_cidr`, `onprem_cidrs`, `palo_alto_public_ip`, `palo_alto_routing_type` and `sql_server_endpoints` have status `set`, and the VPC CIDR does not overlap the on-prem CIDRs.
   - verify: `scripts/check-network-params.sh` exits 0. Script is created by this story.
3. Given the change calendar, when VPN, firewall and SQL changes need a CAB ticket, then each ticket number and approved date is in the RAID log.
   - gate: Mitsui confirms the ticket numbers or that no ticket is needed.
4. Given the DNS question (item 3.4), when Mitsui answers, then the decision (IP addresses or on-prem DNS servers) is recorded.
   - gate: Matt confirms. Recorded in the RAID log.

## Dependencies

| ID | Type | What the story needs | Placeholder used until resolved |
|---|---|---|---|
| DEP-07 | A+D | VPN details, IP plan, DNS, firewall rules | `TBD` values in `config/parameters.md` |
| DEP-04 | C | CAB rules and change-freeze dates | None. |

## Evidence

`evidence/F03/appendix-c.md` and the RAID log entries.

## Inputs received from Matt Schiefelbein (2026-12-01 call and Teams chat)

Confirmed by Matt. Values with a parameter are recorded in `config/parameters.md`.

| Item | Value | Parameter |
|---|---|---|
| Palo Alto public IP | `64.125.72.210` | `palo_alto_public_ip` (set) |
| Palo Alto model and PAN-OS | PA-1410, PAN-OS 11.2.10-h7 | `palo_alto_device_model` (set) |
| Routing | static (no BGP ASN needed) | `palo_alto_routing_type` (set) |
| AWS VPC CIDR | `10.201.0.0/23` | `vpc_cidr` (set) |
| On-prem SQL subnet | `172.18.0.0/22` | `onprem_cidrs` (set) |
| SQL Server IP and port | `172.18.1.245`, TCP 1433 (port confirmed by email, 2026-12-01) | `sql_server_endpoints` (set) |
| SQL instance | MEPWELL, SDEDBPROD and MEPS_ARIES are on the same SQL instance in the same data center | `sql_server_endpoints` |
| Tunnel initiation | AWS may initiate the VPN tunnels | none (story note) |
| Configuration sharing | Matt will create a restricted OneDrive folder for configuration sharing | none (story note) |
| Change control | A change request is required. Matt can expedite it outside the normal CAB schedule | none (story note, DEP-04) |

The VPC CIDR `10.201.0.0/23` does not overlap the on-prem subnet `172.18.0.0/22`, and the
SQL Server IP is inside that subnet.

**Still pending (F03-S01 stays blocked):**
- SQL Server port: Matt Schiefelbein confirmed TCP 1433 by email on 2026-12-01.
  Fixed-port configuration and connectivity have not been tested.
- ~~The final agreed IKE/IPsec settings.~~ Set by Mitsui on 2026-12-03 (InfoSec Q4): IKEv2, AES-256-GCM, SHA2-384, DH group 20, phase 1 lifetime 8 hours, phase 2 lifetime 1 hour (`vpn_*` in `config/parameters.md`).
- Explicit confirmation that the public IP `64.125.72.210` is statically assigned.
- The OneDrive folder and its link.
- The change-request number and the approved change window.
- The DNS decision (criterion 4): Matt supplied an IP address, but no explicit decision on
  IP addresses versus on-prem DNS servers is recorded.
- The Appendix C sheet (criterion 1): these values came from the call and Teams chat, not
  from a returned sheet. `evidence/F03/appendix-c.md` is not created.

**Next step.** The agreed VPN follow-up is on Thursday, 2026-12-03, at 2 PM Eastern. A
calendar invitation is not confirmed, and no deployment date is agreed. Deployment is not
approved.

## Status log
- 2026-11-19: created
- 2026-12-01: recorded Matt Schiefelbein's network inputs from the 2026-12-01 call and Teams chat (public IP, model and PAN-OS, static routing, VPC CIDR, on-prem SQL subnet, SQL Server IP and shared instance, AWS-initiated tunnels, OneDrive sharing, expedited change request). SQL port, final IKE/IPsec settings, static-IP confirmation, the OneDrive link and the change window are pending. VPN follow-up set for 2026-12-03, 2 PM Eastern; no invitation or deployment date confirmed. Still blocked.
- 2026-12-01: Matt Schiefelbein confirmed TCP 1433 by email on 2026-12-01. Fixed-port configuration and connectivity have not been tested. Other items stay pending; still blocked.
- 2026-12-03: IKE/IPsec settings received (InfoSec Q4) and recorded as `vpn_*` parameters. Still pending: static-IP confirmation, OneDrive link, change-request number and window, DNS decision. Story stays blocked.
