---
layout: page
title: "OpenShield: turning scattered network alerts into actions you can undo"
permalink: /en/articles/openshield/
lang: en
en_only: false
nav: false
description: "How a self-hosted dashboard groups network alerts into incidents and applies temporary blocks with a time limit and a way back."
---

A garage camera starts opening connections to an unusual port on the internet. The intrusion detector sees the connections. A threat feed knows the address on the other side. The router can block the camera. In a home or a small office, those are three tools with three screens, and nobody is watching any of them.

OpenShield connects them. It is a self-hosted dashboard that collects events from the network tools you already run, groups related ones into incidents, and can apply a temporary block on the DNS server or the router. Every block has a time limit and a way back.

This article explains how it was built, how an alert becomes an incident, and what stands between an incident and your firewall.

## The short version

![Events flow from network tools through adapters and a correlator into incidents, and a policy gate sends temporary rules back](/assets/img/articles/openshield/architecture.svg)

1. Adapters read each tool through the API it already has, or tools push events to OpenShield.
2. A correlator with fixed rules groups events into incidents and scores them.
3. An AI model can explain an incident. It cannot act on it.
4. A person starts an action, and a policy gate decides how far it may go.

The React interface runs on a local Node.js/Express/TypeScript BFF with SQLite persistence. A separate Python/FastAPI ingestion service also maintains SQLite persistence and communicates through a versioned API contract. Docker Compose orchestrates both services.

## Sixteen templates, three kinds of connection

| Group | Tools | What OpenShield can do |
|---|---|---|
| DNS | Pi-hole v6, AdGuard Home, Technitium | Read activity, block and unblock domains |
| Router and firewall | OpenWrt, OPNsense | Read status, block and unblock addresses |
| Detection | Suricata, Zeek, Wazuh, CrowdSec | Receive alerts |
| Home and monitoring | Home Assistant, Uptime Kuma, Netdata | Read status |
| Other | WireGuard, Nginx Proxy Manager, Ollama, any JSON endpoint | Read status, or run the local AI model |

The last column matters. A long list of integrations can suggest that everything is equally connected, and it is not. Only the first two groups can change the network. Suricata and Zeek write log files, so they need a small forwarder that sends their alerts to OpenShield.

A standard OpenWrt router with its web interface needs no extra agent to be read. Blocking needs one more step: permission for the OpenShield account to run the firewall command.

Each integration is either simulated or real, and every event and action carries that label. You can load a demo network and try every screen without owning any of these tools. A simulated block is labelled as simulated.

## From alert to incident

Tools describe the same device in different ways, so every event is converted to one format first. Then three rules apply:

- **Unknown sources are refused.** An event must name an integration that is already registered. Anything else gets an error and an entry in the audit log.
- **Repeats do not count twice.** An event ID that is already stored is answered as a duplicate.
- **Related events join.** An event from a device that already has an open incident is added to it, and the score rises. Low-severity events are stored but normally open nothing.

![A Suricata alert opens an incident with score 78, a Zeek record raises it to 84, and a repeated record changes nothing](/assets/img/articles/openshield/correlation.svg)

The score is plain arithmetic. A high-severity event opens an incident at 78, and a later one adds 6, 12 or 20 points depending on its severity, up to 99. Anyone can work out why an incident says 84. The score orders your attention. It is not a probability of attack.

## Where AI fits, and where it does not

By the time a model is involved, the incident already exists. The model receives the evidence and returns three separate lists: observed facts, hypotheses and recommended steps.

The default is a model on your own network, through Ollama. Gemini is available as a second opinion, but it is off until someone turns it on. Before anything goes to Gemini, the code replaces private IPv4 addresses, MAC addresses, the affected device's name and anything that looks like a password or token. Public addresses and domain names stay, because they are the evidence.

There is another risk: the evidence itself. An attacker can choose a domain name, and a domain name can contain text written for an AI model. So the evidence is marked as untrusted data in the prompt. That helps, but the stronger protection is in the structure. The model's answer is text on a screen, and no code path turns it into a firewall rule.

## Every block has an end

Blocking the wrong device is also an incident. If the office printer disappears from the network, people will switch the tool off and not switch it on again. So the design question was how to make a block easy to undo.

![An action passes through the autonomy ceiling, becomes a dry run, a temporary rule or a request for approval, and ends by time limit, rollback or emergency stop](/assets/img/articles/openshield/action-lifecycle.svg)

Four levels describe how much is allowed:

| Level | What happens when a person starts an action |
|---|---|
| L0, Observe | It is simulated and recorded. This is the default |
| L1, Low impact | A DNS block is applied with a time limit |
| L2, Bounded containment | A firewall block is applied with a time limit |
| L3, Human approval | Nothing is applied until an administrator approves |

Each policy has its own level, and the whole system has a ceiling. The lower one wins. With the ceiling at L0, every policy is a dry run.

![The policies screen, with the four autonomy levels, the execution simulator and the three policies](/assets/img/articles/openshield/policies.png)

*The real screen with the demo network. The demo data and the policy names are in Portuguese. The execution on the left is marked "Simulated (No Live Gateway)".*

The emergency stop is always in the top corner. It ends every active action, sets the ceiling to L0 and refuses new actions until someone releases it. Releasing it does not restore the old level.

### What a block looks like on the router

On OpenWrt, OpenShield creates its own firewall table and never edits the router's. For the garage camera, the rule is equivalent to this:

```
nft add rule inet openshield forward ip saddr 192.168.10.44 counter drop comment "openshield_act-a10ba610"
```

The comment carries the action's ID. After adding the rule, the code lists the table and looks for that comment. If the rule is not there, the action fails instead of reporting success. Undoing it uses the same comment to find and delete exactly that rule.

By default these rules live in the router's memory, so a restart clears them. At the next sync, OpenShield notices that a rule is missing and adds it again if its time has not run out.

## How it was built

The project started from a Google AI Studio scaffold and grew in small steps: 38 commits between 13 and 17 November 2026. The order shows the priorities. Notifications, languages and the network map came first. Real firewall rules came next, and then login, roles and the first automated tests.

That order left a useful document. The [roadmap](https://github.com/squassina/OpenShield/blob/master/PLAN.md) lists the weaknesses found after the first real firewall integration: no tests, roles that were only simulated, rules lost when the router restarts, and only the first gateway receiving a block. The next commit addressed all four, although the file still lists them as pending.

Validation includes automated tests and integration checks with OpenWrt 25.12.6 in a disposable virtual machine, Pi-hole FTL 6.9, and AdGuard Home containers. These tests cover the stated environments; they are not a certification of physical routers or traffic enforcement in production networks.

| Layer | Technology |
|---|---|
| Interface and BFF | React 19, Vite, Node.js 22, Express, TypeScript |
| Ingestion service | Python, FastAPI, versioned API contract |
| Persistence | SQLite WAL in the BFF and SQLite in the ingestion service |
| Integrations | OpenWrt LuCI/ubus, Pi-hole, AdGuard Home, and additional adapters |
| AI | Ollama on the local network, optional Gemini |

## Validation and operational boundaries

The OpenWrt integration was checked against OpenWrt 25.12.6 in a virtual machine, both with and without UCI persistence. DNS integrations were exercised with Pi-hole FTL 6.9 and AdGuard Home v1.0.1 containers. In AdGuard Home, a change took up to two seconds to propagate to DNS responses.

These results demonstrate the documented test scenarios; they are not equivalent to validation on physical routers or real traffic enforcement in a production network. A real OPNsense deployment is also outside the stated validation scope.

The product targets residential networks and small offices. The Node service is bound to the host by default and must not be exposed directly to the Internet. In the residential profile, administrative authentication is optional; there are no user accounts, tenant isolation, or enterprise RBAC. Corporate deployment requires appropriate access controls, ACLs, and operational validation.

## What we learned

Connecting the tools was mostly patient work with their APIs. The harder part was deciding what the system may do alone, and the answer became a set of limits: a ceiling, a timer, a way back and a stop button. The limits are ordinary code with fixed rules, so they can be read and tested. The open points above were found that way, by running the code and comparing it with what the screen promises.

---

**Try it:** open the [live demo](https://ricardo.squassina.ia.br/OpenShield/), which is read-only and uses fictional data. To install it, follow the [README](https://github.com/squassina/OpenShield#readme) and start with the demo network in Settings. **Go deeper:** [firewall adapter](https://github.com/squassina/OpenShield/blob/master/server/adapters/firewallAdapter.ts), [correlator](https://github.com/squassina/OpenShield/blob/master/server/correlator.ts) and [roadmap](https://github.com/squassina/OpenShield/blob/master/PLAN.md).

**Data:** the devices, addresses and incidents shown are demo data. This article reflects the repository and documented tests reviewed on 13 December 2026.
