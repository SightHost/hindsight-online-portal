# Moving the Hindsight Online website to AWS (af-south-1): recommendations

Status: recommendations, 2026-12-05, from a read-only survey of this repo. Nothing in the code was changed. Owner: Hindsight Consulting (Pty) Ltd.

Master plan for all products: `C:\dev\lusika\docs\plansws-group-rollout.md` (lessons from the Lusika move; research with sources in `aws-group-rollout-research.md`). Lusika's as-built set-up to copy: `C:\dev\lusika\infraws-staging\` and `C:\dev\lusika\scriptsws\`.


### Hindsight Online website (`hindsight-online-portal`)

Astro 5 static site, https://hindsightonline.co.za (`astro.config.mjs`). Remote `KingSlice47/hindsight-online-portal`, last commit 2026-08-13. Hosted on **Cloudflare Pages** (README §Deployment; `.github/workflows/deploy.yml`).

- **Function:** `functions/api/contact.js` is the only one. It handles `POST /api/contact`, validates the payload, checks a honeypot, and sends through **Resend** (`https://api.resend.com/emails`) from `noreply@hindsightonline.co.za` to `info@hindsightonline.co.za`, with the enquirer in `reply_to`. Env names: `RESEND_API_KEY`, `CONTACT_TO_EMAIL`, `CONTACT_FROM_EMAIL` (`.dev.vars.example`). It stores nothing and has no database.
- **No privacy page** in `src/pages/` (applications, contact, index, pricing, products). The form collects name, email and message, so POPIA s18 notice is missing.
- **Action: email+DNS only.** Add an SES identity for `hindsightonline.co.za`, swap Resend for the relay binding, add Turnstile, delete the Resend key and domain, and add a short privacy notice naming Cloudflare and SES (af-south-1). Optional: move from Pages to Workers static assets to match the standard. Effort about 2–3 h. **Priority: high** (Hindsight's own brand; Resend must go).

### The SES contact-form pattern for static sites

The company site sends its form email through Resend today. Lusika's `send-email` Edge Function does not apply here because these sites have no Supabase. Suggested pattern:

1. S: In `hindsight-email` (af-south-1), add one SES domain identity per sending domain, with Easy DKIM (3 CNAMEs), a custom MAIL FROM of `bounce.<domain>` (MX plus SPF TXT), and the shared configuration set with suppression. Add `include:amazonses.com` to SPF only if mail is sent from the apex rather than from MAIL FROM. Turn on DMARC at `p=none` through Cloudflare DMARC Management (section 1, Email).
2. C: Build **one shared Worker, `hindsight-contact-relay`**. It holds a single IAM access key (a user in `hindsight-email` whose policy allows `ses:SendEmail` only for the listed identities, with a `ses:FromAddress` condition) as a Worker secret. It signs with `aws4fetch` and calls SES v2 `https://email.af-south-1.amazonaws.com`. Each site reaches it through a **service binding**, so no site holds AWS keys and there are no SMTP passwords. Add **Cloudflare Turnstile** to every form; no form has it today, and only honeypots are in place.
3. SES sends mail; it does not host mailboxes. `info@…` inboxes stay where they are (cPanel/Google). Only the outbound "from" moves.

---

---

# Appendix: the group standard, lessons and research changes (copied from the master plan, 2026-12-05)

## 1. The target setup every product conforms to

| Layer            | Standard (as built for Lusika, 2026-12-05)                                                                                                                                                                                                                                                                                                                                            |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AWS accounts     | One AWS Organization owned by Hindsight. Per product a `<product>-prod` account (af-south-1); a shared `platform-staging` account; a `backups` account; `hindsight-email` for SES. Region locked by SCP (`RegionFloor`): af-south-1, plus us-east-1 for global services only.                                                                                                         |
| Backend          | Self-hosted Supabase (docker, pinned release, today self-hosted/v0.8.6) on EC2 in af-south-1, behind Caddy with TLS, on `api.<domain>`. Only `/auth/v1`, `/rest/v1`, `/realtime/v1`, `/storage/v1`, `/functions/v1` and `/healthz` are public. Studio and the database pooler bind to 127.0.0.1. Production moves to RDS at go-live (Lusika D-6); staging stays on the shared server. |
| Secrets          | SSM Parameter Store SecureStrings under `/<product>-<env>/…`; the server reads them at configure time; never in the repo. Scripts read the service key from Parameter Store.                                                                                                                                                                                                          |
| Email            | Auth emails through the Supabase **Send Email hook** → a `send-email` Edge Function → **Amazon SES af-south-1** in `hindsight-email`, one domain identity per domain (DKIM, custom MAIL FROM `bounce.<domain>`, configuration set with suppression). No Resend, no SMTP passwords. DMARC starts at `p=none` with Cloudflare DMARC Management.                                         |
| Front end        | Static build on a **Cloudflare Worker** (SPA fallback), env-specific `wrangler` envs; staging behind **Cloudflare Access**; CSP `connect-src` lists `https://api.<domain>` and `wss://api.<domain>`.                                                                                                                                                                                  |
| Developer access | `npm run db:tunnel` (SSM port forward; database never on the internet), `npm run db:aws -- test                                                                                                                                                                                                                                                                                       | migrations | push [--apply]`, `npm run functions:deploy:aws`. Shared helpers: `scripts/aws/aws-common.mjs` in Lusika. |
| Operations       | DLM disk snapshots (7), S3 backups (put-only server role, SSE, versioned, 30-day lifecycle), CloudWatch alarms to SNS (api-down via an uptime Lambda, hardware recover, unresponsive reboot, CPU, disk 80 %, backup-missing).                                                                                                                                                         |
| Legal            | Privacy notice, POPIA register and operator list say AWS Cape Town + SES + Cloudflare; any old provider copy listed until deleted.                                                                                                                                                                                                                                                    |

## 2. Lessons learned from the Lusika move (2026-12-03 → 05)

Each one cost time once; the per-repo plans below assume them.

**Accounts and Regions**

1. AWS "projects" sign-up places South African accounts in **Stockholm** and hides opt-in Regions. Upgrade to the paid plan, use AWS Organizations, and allow af-south-1 in the Region SCP before creating product accounts.
2. The SCP allows global services only in **us-east-1**, but not everything there: SNS topics in us-east-1 and Route 53 health checks were refused. Uptime checks are a small **Lambda in af-south-1** instead.

**Restoring a Supabase Cloud database onto self-hosted** 3. `pg_dump`/`pg_restore` of the cloud project does **not** carry everything. After restore we had to:

- copy the cloud's **grants and default privileges** for role `postgres` and the API roles in `public` (403 "permission denied" otherwise; PUBLIC renders as `-` in ACL dumps);
- recreate the **`on_auth_user_created` trigger** on `auth.users` (auth schema objects are Supabase-owned and skipped);
- recreate **`storage.objects` policies**;
- give `postgres` ownership of **`supabase_migrations`** (else `db push --apply` fails with "permission denied for table schema_migrations").
  Lusika's scripts: `infra/aws-staging/restore/supabase-owned-objects.sql`, `restore/copy-grants.mjs`.

4. `pg_cron` errors during a side restore are expected; schedule jobs again after restore.
5. Prove parity before cutover: a fingerprint (row counts per table, grants, policies, functions) on both sides, plus **role smoke tests** (anon, authenticated per role) against RLS. The pgTAP suite is the best check: run it on both and compare.

**Auth settings** 6. Cloud dashboard settings are not in the dump. Set them explicitly as `GOTRUE_*` env in a `docker-compose.override.yml`: OTP length and expiry, password length, MFA TOTP, refresh-token rotation, email rate limit, `SITE_URL`, `ADDITIONAL_REDIRECT_URLS` (every front-end host plus localhost), and the send-email hook. 7. Edge Functions' own settings (APP_URL, PORTAL_URL, SES keys) go in the same override, read from `.env`, which `configure.sh` fills from Parameter Store.

**Network and security** 8. The official compose publishes the pooler (5432/6543) on all interfaces: override with `ports: !override` bound to 127.0.0.1. Never publish Studio. 9. Keep the public API to the listed paths in Caddy; add `/healthz` → `auth:9999/health` for uptime checks.

**Developer tooling (Windows + Git Bash)** 10. Git Bash rewrites `/supabase-staging/...` arguments: use `MSYS_NO_PATHCONV=1`. The AWS CLI can crash printing non-ASCII on Windows: keep outputs ASCII. 11. SSM `send-command` documents are capped at ~97 KB: send files in ~60 KB chunks (functions deploy is a tarball over SSM). 12. The Supabase CLI isn't always in `node_modules`, and `--db-url` is deprecated: run `npx-cli.js` with node and `--remote=<url>`; SSL off through the tunnel (`sslmode=disable`). 13. Every script that read `.env.local` silently kept using the **old cloud** after the move (demo seeding, perf tests, `db:test`). Give scripts an explicit target (default AWS) and say which target they hit.

**Cutover and after** 14. Cut over in this order: freeze writes → final dump → restore → parity → switch front-end env (GitHub variables, `.env.production.local`, CSP) → deploy → smoke test → **pause** the cloud project (restorable 90 days). Record undo steps first. 15. The paused cloud project still holds a full copy of personal data abroad: put a deletion date on the go-live checklist and list it in the privacy notice until then (POPIA s72, s14). 16. Update the documents the same day: AGENTS.md (agents read it first), PRD, plans, privacy notice, POPIA register. Our review found ~27 stale statements in the plans and 98 in the legal documents a day later. 17. Owner decisions worth copying: backups built but paused until real data (switch on at go-live), RDS deferred to go-live, staging shares one server, org two-factor switched on before real users.

## 3. What the research changes (web research, 2026-12-05)

Full report with sources: `docs/plans/aws-group-rollout-research.md`. Evidence marked thin there is not repeated here as fact.

**Corrections to section 2**

- **Lesson 3:** Supabase's official path is `supabase db dump` (roles, schema, data). By design it leaves out custom auth and storage triggers and policies, login-role passwords, **Vault secrets and their root key**, **storage files**, database webhooks and OAuth redirect settings. Export all of these **before** pausing the cloud project.
- **Lesson 8:** Supavisor has no prepared statements. ORMs (Prisma) use the PgBouncer overlay or the direct port.
- **Lesson 15:** pausing is not deleting. The copy stays a cross-border transfer (s72) until the project is **deleted**. Then ask Supabase in writing to confirm deletion, including backups, and keep the reply (s14). Do the same for Resend, Netlify and any SMTP provider.

**New lessons** 18. **No SES SMTP in af-south-1.** Every nodemailer or SMTP app must use the **SESv2 API** (aws4fetch in Workers and Edge Functions, or the nodemailer SESv2 transport in Node). The only SMTP option in the Region is Mail Manager, at about $50 a month per endpoint. 19. **SES set-up:** - use the af-south-1 DKIM zone (`dkim.af-south-1.amazonses.com`); - leaving the sandbox is per Region and can take up to 96 hours; - new accounts start on the Essentials plan; - Gmail has rejected non-aligned mail since November 2025, so SPF, DKIM and DMARC must align before cutover; - one **SES tenant per product** keeps one product's complaints off the others. 20. **Self-hosted Supabase:** - v0.8.6 is still the latest release. - Since 0.8.4 the gateway adds no CORS headers to Edge Functions, so each function handles CORS itself. - Since 0.8.5, Storage, REST and Functions responses carry a CSP. - Storage, Realtime and Logflare upgrades are one-way. Before each upgrade, take a snapshot and a dump, and try it on staging first. - The new `sb_` keys need all four key variables, and there is one publishable and one secret key per instance. 21. **Self-hosted switches off per-function `verify_jwt` globally** (found in SightHost). Every function that relied on `verify_jwt=true` must check the JWT in code. 22. **RDS is not a drop-in for Supabase:** - it has no pg_net, pg_graphql, supabase_vault or pgsodium, and no superuser; - Realtime needs `rds.logical_replication=1` and the `rds_replication` grant; - apps whose pg_cron jobs call functions through pg_net with Vault keys (ComplianceDesk, SightHost, Sight Business Solutions) need those jobs re-planned before RDS. - Lusika uses pg_cron only (pg_net appears in a comment), so D-6 stays workable. Try it on a staging RDS first. 23. **Netlify to Workers:** `_redirects` defaults to 302 and has no query, country or external-proxy rules, and `_headers` doesn't apply to responses from Worker code. 24. **Capacitor apps:** ship the build with the new address first, and keep the old API reachable until users have updated. A domain change also means new deep-link files (AASA and assetlinks) and a store build. CORS must allow `capacitor://localhost` and `https://localhost`. 25. **Prisma:** RDS Proxy pins every Prisma session, so it brings no pooling benefit. Use PgBouncer 1.21+, or a direct connection with `connection_limit`. 26. **Hard-coded project refs** live outside the main repo too. For example, `hindsight-pdf-worker` reads Sight Business Solutions' login from a localStorage key named after its cloud project. Search every repo for the old ref before cutover. 27. **Close every old processor** (Supabase, Resend, Netlify, SMTP hosts): export what the law requires, delete, get written confirmation, and update the POPIA register. The Information Regulator's s72 guidance note isn't published yet, so re-check when it is.

## 6. Suggested order

| Step | What                                                                                                                                                                                                          | Why this order                                                                                                                         |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| 0    | **SES identities** in `hindsight-email` for compliancedesk.co.za, hindsight.africa, hindsightonline.co.za and sighthost.online (af-south-1 DKIM, MAIL FROM, DMARC `p=none` + reports), one tenant per product | Cheap, and every later step needs email                                                                                                |
| 1    | **ComplianceDesk** onto `platform-staging`, then `compliancedesk-prod`                                                                                                                                        | Smallest real Supabase app with no live customers. It rehearses the template's new parts: Vault, cron, storage files, CORS, verify_jwt |
| 2    | **Sight Business Solutions** (+ `hindsight-pdf-worker`, then Netlify→Workers)                                                                                                                                 | Most valuable data, weakest protection today. Rebuild migration history first                                                          |
| 3    | **SightHost**                                                                                                                                                                                                 | Largest; settle PayFast, inbound email and its AWS account first                                                                       |
| 4    | **Company site** form email to SES                                                                                                                                                                            | Small; any time after step 0                                                                                                           |
| 5    | **Lusika D-6 RDS spike** on staging RDS, then production at go-live                                                                                                                                           | Lesson 22                                                                                                                              |

The plan for each product, with steps (S/C), Auth settings, cutover and undo, risks and effort, is in section 8. These are the surveys as written, read-only, on 2026-12-05.
