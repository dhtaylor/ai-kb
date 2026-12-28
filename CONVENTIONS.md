---
name: knowledge-conventions
description: The contract every knowledge domain conforms to — scope tiers, layout, router, granularity, slugs, provenance, currency, contradictions. Enforced by kb-organize-domain; conformed to by kb-update-domain, kb-distill, and every retrieval agent.
memory_type: reference
domain: meta
scope: general
metadata:
  type: reference
  node_type: contract
  created: 2026-07-08
  revised: 2026-10-28
tags: [knowledge, conventions, progressive-disclosure, provenance, currency]
keywords: [conventions, INDEX, router, slug, scope, verified, CONFLICTED, provenance, gestalt]
---
# Knowledge Conventions

**Contract version 2.8** (§14). A library declares the version it was built to in its root `INDEX.md`
(§3); what each version adds is in §14. Supersedes [knowledge-conventions-v1](documents/legacy/knowledge-conventions-v1.md) (the inherited work-system contract, preserved at
`documents/legacy/knowledge-conventions-v1.md`). v1 governed a single-root, annotation-only KB; v2 folds in
the scope tiers, cross-root resolution, currency stamping, and retrieval contract required by the
knowledge-agent architecture.

**Precedence:** the combination plan is the design authority; this file is the operative contract derived
from it; skills conform to this file. When a skill and this file disagree, **this file wins**. When this
file and the plan disagree, the plan wins and this file is amended — not worked around.

This file governs the **semantic** tier. Three conflicts between v1 and the plan were decided explicitly:
slug resolution is now **root-scoped by filename** (§5, was name-field-global); contradictions become
**unretrievable, not merely annotated** (§8, was flag-in-place); and a file remains a **gestalt** while
**currency moves to the section** (§4, §7) — because one verification date cannot honestly cover twelve
facts of differing volatility.

**Skill names changed on 2026-09-21.** Every skill now carries the `kb-` prefix, so the working set
reads as one family. Records written earlier — ADRs, session notes, archived evidence — keep the names
that were true when they were written, because a record is evidence and evidence is not rewritten:

| Former | Current |
|---|---|
| `create-domain` | `kb-create-domain` |
| `update-domain` | `kb-update-domain` |
| `organize-domain` | `kb-organize-domain` |
| `distill-episodic` | `kb-distill` |
| `meditate` | `kb-audit` |

`meditate` became `kb-audit` rather than `kb-sweep` deliberately: an audit inspects and reports, and
nobody expects an auditor to fix the books. The name reinforces the one rule it is most tempted to break.

## 1. Scope tiers — answered at capture, never retrofitted

*Rationale: [0003-scoping-topology](documents/decisions/0003-scoping-topology.md) for the three homes and why the project nests inside the general root; [0004-scope-attribute](documents/decisions/0004-scope-attribute.md) for the values and what enforces them.*

Every fact carries a `scope:`. The classification test, asked when the fact is written:

> *Is this true only of this repo/deployment, or true wherever this product/tool/concept appears?*

| `scope:` value | Meaning | Home |
|---|---|---|
| `repo:<project>` | True only of this deployment — topology, deploy quirks, this system's bugs | `<project>/knowledge/` |
| `product:<vendor>` | True wherever that vendor's product appears | general root |
| `org:<company>` | True across the organization — standards, architecture rules | general root |
| `general` | Domain fundamentals, engine/platform behavior | general root |
| *(personal)* | An individual's working style and private lessons | `~/.claude/` — **not** team-shared, never in either KB |

**`product:<vendor>` and `general` are not separated by the words above.** For a single-vendor
engine, "that vendor's product behavior" and "domain fundamentals" describe the same sentence. The
test that does separate them:

> *Would this fact stop being true if you swapped the vendor or product?*

**Yes → `product:<vendor>`** — how a specific database implements snapshot isolation.
**No → `general`** — what serializable isolation means, or what the standard requires.

They are not interchangeable: §9 applies different promotion guards, and a vendor fact filed as
`general` is a claim about the whole world inferred from one product. Never classify from the
vocabulary a requester happened to use.

**A comparative product library compares several vendors' products: `product:<category>`, plus
`vendors:`.** Some knowledge is about choosing between alternatives, such as a message-broker
capability matrix with notes on each broker. `general` would make each vendor fact a claim about the
whole world, and one library per vendor leaves the comparison with no home. So a library may take
`scope: product:<category>` and list, in its root `INDEX.md`, the vendors it compares:

```yaml
scope: product:message-brokers
vendors: [kafka, rabbitmq, azure-service-bus, amazon-sqs]
```

It is still one library and one tier, and every file carries the library's scope. The rules:

- **A category is the alternatives a reader would compare for one job.** Message brokers are; "cloud"
  is not. A category broad enough to need no comparison is `general` under another name. A
  comparative library exists to hold a comparison, not to save on repositories: never merge
  single-vendor libraries into one for convenience.
- **Every vendor-specific fact names its vendor, in its heading or its sentence.** In a
  single-vendor library the scope says whose product a fact describes. Here only the section can, and
  a section that forgets reads as true of every product in the category: the `general` error, made
  inside the library. The swap test applies per section.
- **A fact true of every product in the category is `general`.** What at-least-once delivery means
  goes in a `general` library and is linked, never restated.
- **Where a single-vendor library exists, link to its facts; never restate them.** A Kafka fact
  written in both a `product:kafka` library and a comparative one is two copies that drift (§4).
- **Stamp per vendor.** Vendors release on different schedules, so a matrix under one stamp is
  partly stale before the stamp says so. Keep each vendor's facts in its own stamped section. A matrix
  that summarises them is only as fresh as its oldest row, so its stamp is never newer than the
  oldest section it draws on.

`check-scope` checks what it can: `vendors:` names at least two vendors, each a slug, none twice;
the scope is `product:`; and the category is not one of the vendors. Whether a slug really names a
vendor, and whether a category is narrow enough, are review's job.

**The three homes, and the one rule that makes them work:**

- **General** — a **domain library**, installed on a machine by being registered there, wherever it
  lives (`<engine>/kb/<domain>/` by default; [ADR-0014](documents/decisions/0014-library-registry.md)). Each
  library is its own repository holding exactly one domain, and is self-contained: its facts, its
  sources, its archived evidence and its golden set travel together, so it can be cloned onto a
  machine with no engine and no sibling libraries and still make sense.
- **Repo** — `knowledge/` inside the project repo, travelling with the clone.
- **Personal** — user-level config.

**A library is one domain, and a domain is one tier.** Every file in a library carries the same
`scope:` as the library itself. A `repo:` fact filed in a general-tier library is a claim about every
deployment inferred from one; a `product:` fact filed as `general` is a claim about every product
inferred from one. Both read as ordinary facts and neither announces itself, which is why
`check-scope` enforces the agreement rather than trusting it.

**A project tree obeys the mirror rule.** A library is its own repository and a general-tier home, so
`repo:` is wrong there. A project tree sits inside the project's repository and is the repo-tier home,
so **anything but `repo:` is wrong there** — a fact true beyond one deployment, filed into one project,
is one of N copies that will drift. `check-scope` tells the two apart by structure (does the tree have
its own `.git`?), not by name or path.

**Behaviour is not one of the homes.** The engine (this contract, the tooling, the skills) holds no
domains at all. Mixing them would be the very thing §0 of the design forbids — knowledge and
behaviour in one place — and the engine is where the separation has to be observed most visibly,
because everything else follows its example.

**Never write a literal path.** A hardcoded absolute path is correct on exactly one machine and fails
silently everywhere else. But agent bodies do **not** write `$KB_ENGINE_ROOT/...` either — see below.

**Resolution mechanism — settled by the Phase 0 acceptance test (2026-09-19), see
[0001-kb-root-resolution](documents/decisions/0001-kb-root-resolution.md), and extended to every
consumer by [0008-machine-bootstrap](documents/decisions/0008-machine-bootstrap.md):**

1. **One command writes every location: `kb-bootstrap`.** The engine is wherever that script lives, so
   nothing is typed and nothing is typed twice. Run once per machine, and again if the engine moves.
   Hand-editing any of the locations below is how two of them come to disagree.
2. `KB_ENGINE_ROOT` is set in **user-level settings** (`~/.claude/settings.json` `env`), not a project
   file — a project file is a trust-root hazard, since a repo could repoint every agent's canonical
   knowledge.
3. A **SessionStart hook, which lives in the engine** (`scripts/kb-session-start`, so it is versioned
   with the contract it announces), injects the **absolute path** into session context. Agents use
   *that* path. This is required, not cosmetic: **the Read tool does not expand environment variables.**
   Handed `$KB_ENGINE_ROOT/...` it fails with "File does not exist" and helpfully reports the working
   directory — inviting a relative-path retry that succeeds by coincidence in one workspace and breaks
   in every other. The hook removes the variable from the path-handling path entirely.
4. **Git hooks resolve the engine through `git config --global kb.engineRoot`**, after the environment.
   Git reads its global config in every context — terminal, IDE, GUI client, cron — and no shell startup
   file does: a stock `~/.bashrc` returns before its exports for any non-interactive shell, so a hook
   fired by anything but a human's own terminal would silently skip its checks.
5. **Absence is graceful and loud.** Unset or pointing nowhere: the session hook warns at session start
   and instructs agents to report the engine as unconfigured — never to guess a path, never to fall back
   to a relative one. A git hook says which command fixes it.

So: no file anywhere contains a literal KB path, no agent ever handles the variable itself, and every
place that needs the location is written by one command from one source.

A project fact that depends on a general fact **links to it** (§5), never restates it. The
single-canonical-home rule (§4) spans the KB boundary.

## 2. Domain layout

- **A domain library is a repository, and its root is the domain.** There is no `semantic/` tier
  folder and no chain of routers above it: `INDEX.md` at the library root is the domain router and
  the entry point, always the first file loaded. A library is installed by being **registered** on
  the machine (`kb-library add`), wherever it lives, under the name its root `INDEX.md` declares as
  `domain:`. The registry is per machine and outside every repository, so registering writes nothing
  into a library ([ADR-0014](documents/decisions/0014-library-registry.md)). `kb-library add <git-url>`
  clones into the **library home** (`$KB_LIBRARY_HOME`, else the home `kb-bootstrap` recorded, else
  `<engine>/kb/`), which is only where new clones go; nothing is found by being there.
  `kb-library export` and `import` carry a machine's set of libraries, by name and origin, to another.
- **A library may be local-only**: a git repository with no remote, never pushed. Nothing in the
  engine needs a library to have one, and nothing prompts a push. Three things differ. It has no
  origin, so `kb-library export` lists it as a comment and it cannot be reproduced on another
  machine; another library links to it by its path (§5). Its only gate is the commit hook, because
  there is no server to run `library-guardrails.yml` or `check-blast`'s `owner-approved` label, so a
  `--no-verify` commit is unchecked: run the hook by hand afterwards (`<engine>/library-hooks/pre-commit`
  from the library root, which checks the tree as committed when it is clean). And a remote added
  later is recorded only by registering it again (`kb-library remove <name>`, then `kb-library add
  <path>`), since `kb-library add` reads the remote only when it registers a library.
- Content lives in **single-topic files** sized as described in §4.
- When a domain's topic files exceed **~15**, group the overflow into a sub-folder with its own
  sub-index. Below that threshold, stay **flat** — every sub-folder adds a routing hop.

## 3. The router (`INDEX.md`)

Every folder — the domain root and each sub-folder — carries an `INDEX.md` that lists **only its
direct children**, one line each, and nothing else. A reader descends the tree one hop at a time,
loading the minimum at each level, never a monolith.

Each record is a hooked pointer:

- a **leaf** file: `- [key](child.md) — one-line hook (what it answers)`;
- a **sub-folder**: `- [key](subfolder/INDEX.md) — what lives under here`.

`key` is the child's slug (§5). The hook must **disambiguate siblings** — two children must never be
distinguishable only by a shared prefix.

**Descent rule:** load a folder's `INDEX.md`, pick the one child whose hook fits the question; if
that child is itself a sub-index, load it and repeat.

The router holds routing signal and **domain configuration** only — no stored facts. A domain root
`INDEX.md` additionally declares, in its frontmatter:

```yaml
freshness_horizon: <N days>   # the domain's TTL floor; volatile deployment facts decay in days,
                              # fundamentals in years. One interval for the whole library is wrong.
verifier_budget: <N>          # max facts re-checked per verification cycle, highest score first.
                              # Without a cap the cadence grows unbounded as domains multiply.
sweep_interval: <N>d          # how long a kb-audit sweep stays good for. 30d for a library, 14d for
                              # a project tree, whose facts churn faster. Explicit rather than derived
                              # from the horizon: a 90d horizon would imply a 9d nag.
vendors: [<vendor>, ...]      # a comparative product library only (§1): the vendors its
                              # product:<category> compares. At least two; check-scope checks it.
unasserted_ttl: <N>d          # optional, contract 2.7: the short lease of an unasserted stamp, one
                              # with no passing Recheck: behind it, whoever wrote it. Default a
                              # tenth of the horizon, at least 1d; check-kb fails one not shorter
                              # than the horizon (§7). Below 2.7 the field is agent_ttl: (§14).
kb_contract: "<MAJOR.MINOR>"  # optional: the contract version (§14) this library was built to.
                              # Absent is read as 2.0. Quoted, always: a YAML reader turns a bare
                              # 2.10 into the number 2.1. check-kb fails a bare or malformed one.
last_swept: YYYY-MM-DD        # written by kb-audit at the end of a sweep, `never` until the first.
                              # It lives here, not in needs-attention.md, because a CLEAN sweep
                              # writes no queue file and would erase the evidence that it ran.
links_to:                     # every library a [[library:slug]] link names, and the origin (git
  <library>: <origin>         # remote, or the path of a local-only library: absolute, or `~/...`
                              # when it sits under home) it was linked against (§5, contract 2.6).
                              # Required by a tree that links across libraries; check-kb fails one
                              # missing.
```

A library's root `INDEX.md` may also carry one body line saying what the library does **not** hold,
so a reader choosing between neighbouring libraries can rule one out (contract 2.3):

```
Not covered here: <neighbouring topics>, <more> — held by [[other-lib:slug]] or <library name>
```

It is routing signal, not a stored fact: name topics, never state facts about them. Name the library
that holds a topic where one is registered; a topic no library holds is named without one. It is
optional, and `check-kb` checks only that the line has content after the colon. The `[[library:slug]]`
form resolves like any cross-root link (§5, `check-xlinks`).

Cross-cutting material that isn't a routing decision lives in its own child doc, listed like any other
record: unresolved items in `<domain>-open-questions.md`, the contradiction register in
`<domain>-contradictions.md` (§8). Create these state leaves **only when they hold content** — don't
route to an empty file.

The knowledge base carries one root-level state leaf, `needs-attention.md` — the queue a sweep builds.
It is **a file like any other**: full frontmatter (§11) carrying the library's own `domain:` and
`scope:`, routed from the library's own `INDEX.md`,
because a queue that is itself an orphan is the first thing the next sweep will report. It belongs to
the library it describes, not to the engine. Like every state leaf it
exists only when it has content.

Within a library the recursion is the same at every level: a sub-folder's `INDEX.md` lists its own
direct children. There is no router **above** the library root — no tier folders, no
`semantic/INDEX.md`. The libraries are the ones registered on the machine (§2): the session-start
hook, and the SubagentStart hook for kb-retrieve, list each by absolute path and name every
registered library that cannot be served (missing, renamed, not a library). That list is the
complete set. An agent given no list answers `library list unknown — not searched` and never
searches a folder for libraries, because a library can live anywhere and a partial set looks
complete.

Two things inside a library are deliberately **not routed**: the golden set (§10) and archived
evidence under `documents/` (§6). They are apparatus and provenance, not knowledge — and routing the
golden set would let a retrieval agent read the answers it is being tested on. A sweep must not
report either as an orphan.

**Bound the index.** Above the ~15 threshold, split into sub-indexes so an agent loads only the relevant
one. The fixed agent preamble plus the INDEX belong in the cacheable prefix so repeat queries don't re-pay
for them.

## 4. Granularity — a file is a gestalt

- **One fact, one home.** A fact is stated in full in exactly one file. Everywhere else it is
  referenced with a one-line `[[cross-link]]` at the point of use — never restated.
- A file is right-sized when it can be loaded on its own to answer a real question, yet still holds a
  **coherent whole** rather than one fact per file. Don't over-fragment a coherent model to honour the
  rule: an entity catalog, its relationship diagram, its business rules, and its code tables usually
  belong **together** because they are loaded together. Split out only what is genuinely queried alone
  (e.g. process flows, gotchas).
- **Consequence:** a file holds several facts of differing volatility and differing provenance.
  Therefore provenance (§6) and currency (§7) attach to the **section**, not the file.

## 5. Slugs & cross-root links

- **`slug` = the filename without `.md`.** Not a frontmatter field. A `[[slug]]` names a file, never
  a folder: point it at the file that answers, not at a router. A folder name is still reserved: no
  file may share it, so a slug never reads as a folder (`check-kb`).
- **Bare `[[slug]]`** resolves within the KB root it appears in. Filenames are therefore **unique within
  a root** — which is why per-domain state leaves take a domain-prefixed *filename*
  (`<domain>-contradictions.md`), not a prefixed frontmatter name.
- **Path-addressed files are exempt.** Two kinds of file are reached by **relative path**, never by
  `[[slug]]`: the `INDEX.md` routers (every folder carries one, §3, so the basename necessarily repeats)
  and this contract at the KB root. Because nothing resolves *to* them, nothing can resolve ambiguously,
  so they keep their conventional discoverable filenames and carry a descriptive `name:` instead of one
  matching the filename (`<domain>-index`, `sources-index`, `knowledge-conventions`). `check-scope`
  exempts them from the within-root uniqueness check and **fails any `[[slug]]` that targets one** — cite
  the contract by path, or cite the specific fact that restates its rule.
- **Cross-library links name the library:** `[[<library>:<slug>]]`, e.g.
  `[[claude-code-runtime:behaviour-loading]]`. The prefix names the **library**, not a tier — the older
  `[[general:slug]]` form came from a two-root model where "general" identified a single tree; with N
  libraries installed it identifies nothing.
- **Slugs need be unique only *within* a library.** Cross-library uniqueness is **not** required, and
  the rule that once demanded it is obsolete: an explicit prefix is mandatory for every cross-library
  reference, so `[[a:foo]]` and `[[b:foo]]` cannot be confused. A bare `[[slug]]` never leaves the
  library it is written in, so there is nothing left to collide.
- **No manifest.** A generated slug→path manifest was specified so a consumer could resolve against a
  *remote* root without scanning it. Every installed library is local and registered, so resolution
  reads the registry and scans each library, and a manifest would be committed state that can go
  stale for a problem that no longer exists. Add one when a remote library exists to justify it.
- **Resolution runs one level up.** A library cannot see its siblings, so `check-kb` does not resolve
  prefixed links, and `check-xlinks --installed` resolves them across every registered library. That
  split is not an implementation detail: it is why a library remains checkable on its own.
- **A link says where its library comes from.** A library name means something only on one machine:
  another machine may hold a different library under it. So a tree that links across libraries lists,
  under `links_to:` in its root `INDEX.md` (§3), the origin of each library it links into: the git
  remote it was linked against. `check-kb` fails a link whose library is not listed, from contract
  2.6. A link inside an inline code span explains the form and needs no entry. With `--installed`,
  `check-xlinks` compares the listed origin with the one the registry records. Origins compare by
  host and path, so `https://` and `git@` forms of one repository are the same. A different origin
  is a **dependency mismatch**: the links are not resolved, and it warns, naming both origins and the
  slugs, because whoever sees it cannot fix the library that links (ADR-0020).
- **A local-only library's origin is its path.** A library with no remote (§2) is listed under
  `links_to:` by its path: absolute, as `kb-libraries` prints it, or `~/...` when it sits under the
  home directory. The `~/` form exists because an absolute path under home carries the user name,
  which `check-secrets` blocks as a personal identifier (`PII?`) in a commit. `check-xlinks` and
  `kb-library` expand a leading `~` before they compare, so the two forms name one folder. Only a
  leading `~` or `~/` is expanded, never `~user` or a `~` elsewhere, and either form applies at every
  contract version (§14). The registry records no origin for a local-only library, so `check-xlinks`
  compares nothing and resolves the links as for any library: a path is a record of what was linked
  against, not a check, and it names a folder on one machine only. Once the library has a remote and is registered with it, the path is another origin than the
  URL, and the links are a dependency mismatch until `links_to:` is changed to the URL.
- **Graceful absence is a distinction, not a leniency.** A link into a library that is **not installed**
  is a *soft dependency*: it warns, and agents continue. A link into a library that **is** installed but
  lacks the slug is **dead** and fails. Collapsing the two would punish portability — a machine need not
  hold every library — while treating both as warnings would let real rot accumulate unseen.

## 6. Provenance — every fact is traceable

- **Granularity: per-section, per-fact on exception.** Each topic block/heading carries a
  `Source: [[slug]]` backlink. A fact whose origin differs from its section gets its own inline
  `[[slug]]` backlink.
- **What counts as a section.** Every heading with text under it in a fact file. Three are
  exempt: the intro under the file's `#` title, which orients and holds no facts (put a fact
  under a heading, never in the intro); a heading with only subheadings under it; and a
  `CONFLICTED` section, which is not served (§8). Routers, the golden set, the queue, the state
  leaves (§2), episodic notes and source stubs are records, not fact files. `check-kb` fails a
  section with no `Source:` line, from contract 2.5. An unsourced section is unchecked, and the
  `verified:` floor never sees it.
- **A sourced section sits under a `##` heading or deeper.** A `Source:` line under the `#` title or
  before any heading starts no section a reader is served, so it is not counted as sourced, and its
  `Verified:` stamp and `Recheck:` are left out of assertion coverage and the unstamped count. This is
  the rule that exempts the intro (above), not a defect in the count. `check-kb` warns about such a
  line at every contract version, and it never fails on one: move it under a `##` heading.
- **Dedup merges provenance.** When two copies of a fact collapse into one canonical home, keep
  **all** contributing `[[source]]` links — never drop a citation in a merge.
- **Corroboration keeps its own stamp.** When a second source confirms a claim the KB already holds,
  it is recorded as its own `Source:` line with its own `Verified:` line beneath it — the pairs
  stack, they do not merge. Two sources checked on different dates by different methods are two
  pieces of evidence, and flattening them into one stamp discards which was verified when.
  (Conflicting sources are a different case entirely — §8.)
- **One source may back two claims in a section.** The same source can appear on more than one
  `Source:` line in a section when each line backs a different claim, each with its own `Verified:`
  stamp (and its own `Recheck:`, if it has one). The stale and unstamped-fact locus is
  `<heading>|<source>`, so those stamps share one ID: one queue record covers them all, and resolving
  it means re-checking, and re-stamping, each one.
- **Sources are `[[slug]]` backlinks.** Episodic notes already *are* sources — link straight to them
  (`[[YYYY-MM-DD-domain-notes]]`). An external artifact with no home in the KB (a spec, vendor page, PDF)
  gets a lightweight stub under the library's **`sources/`** so its backlink resolves. Don't create a
  stub for something already in the KB.
- A source stub (`sources/<slug>.md`, inside the library) records: title, origin (URL / page-ID /
  filename), date ingested, and where the artifact itself lives.
- **A source only a person can check** (behind a sign-in wall, or refusing every client) carries
  `- **Liveness:** manual` in its stub, from contract 2.4. `kb-sources` does not fetch it and counts
  it instead, and the weekly report lists it while the library's sweep is due, so a person checks it
  once per sweep interval. `manual` is the only value; `check-kb` fails any other.
- **`sources/` and `documents/` hold different things.** `sources/` holds **only `.md` citation
  stubs**: routed from the library's `INDEX.md`, checked like any other file, and what a `Source:`
  line cites. `documents/` holds **the archived artifacts themselves**, kept verbatim: a schema dump,
  an ERD export, a PDF, a copied document. It is not routed (§3). A raw artifact never goes in
  `sources/`; it goes in `documents/`, and a stub in `sources/` points at it. `check-kb` fails a
  non-`.md` file under `sources/` from contract 2.1, and warns about one below it (§14).

**Citing an artifact — three cases, and only one is hard.**

1. **Inside this library.** A `[[slug]]` or a relative path. Nothing special.
2. **Never in any repository, and stable where it is** — a vendor page, a published spec, a PDF at a
   permanent URL. The stub records *origin* (URL, page ID, publisher, date ingested) and no
   filesystem path, because there is not one.
   **A local file or export that would not survive elsewhere** — a schema dump, an ERD export, a
   pasted document, a page that may move — is archived under `documents/`, and its stub records the
   origin *and* the archived path. Evidence that exists on one machine resolves on no other.
3. **In another repository.** Two rules, in this order:
   - **Evidence travels with the domain it was folded from.** Archive the artifact inside the
     library, under `documents/`. This is **not** a single-canonical-home violation: the rule is
     one home per *fact*, not per *document*. A fact stated twice drifts because someone edits a
     copy; an archived artifact does not, because if it changes it is a new artifact with a new
     ingestion date. A library that carries its own evidence resolves every citation on any machine.
   - **What genuinely cannot travel gets a repo-qualified reference** — `ai-kb:CONVENTIONS.md`,
     `<repo>:<path-within-repo>`. **Never a relative path across a repository boundary**: that
     resolves only while two repositories happen to sit in the expected layout, and fails silently
     everywhere else. The qualified form degrades honestly — without the other repository you still
     know exactly what was cited and where it lives, you simply cannot open it from here.
- **Provenance rots.** `check-kb` covers internal `[[slug]]`s, not external `Source:` URLs. External
  URLs get **HTTP liveness checks** (`kb-sources`: HEAD, then GET on any HTTP error but 429), run only when the person running it
  approves the network access; a dead URL is **queued** to the library's `needs-attention.md` with
  its dependants, never edited and never marked `provenance: BROKEN` by the tool. A 404 or 410 is an
  alert, not silence — and "unreachable" (DNS, timeout, 5xx, 403) is neither "dead" nor "unchanged".
  A person triaging a dead source may write `provenance: BROKEN` on the dependants; the hygiene sweep
  treats it as **unverified**.

**A finding records where a secret is and what to do about it — never what it is.** A security
finding states the secret's **reference** (vault key or secret name), its **location** (file,
commit) and the **required action** (rotate, revoke) — never the literal value. The same holds for
any live credential: a knowledge base that quotes a password as evidence has leaked it through the
front door, as documentation. Correct shape:

> **Finding:** plaintext vendor credential committed in `PostToVendor.cs`. Secret ref:
> `kv://<vault>/vendor-password`. Present in history at `4c1a9e7`. **Action:** rotate in the vendor
> system — removal from code does not remediate.

No value, full traceability, actionable. A source artifact that contains a live credential is
**redacted before it is archived** under `documents/` — the archive is a copy, and a copy leaks.
A raw artifact archived there (a schema dump, an export, anything not `.md`) is scanned without
the bare-entropy rule, whose long-identifier hits would bury it; the credential patterns, the labelled
rule and the PII pass still read every line. Archive text as **UTF-8**: UTF-16 reads as binary to
every pass, so `check-secrets` blocks it as unscanned until it is converted.
**Personal identifiers follow the same shape:** a finding names the role or account type ("the
service account", "a former contractor"), not the colleague — no names, personal emails or personal
accounts. `check-secrets` (credential patterns, entropy, PII passes) is the net behind this rule, not
a substitute for it; it deliberately leaves names to the human gate.

## 7. Currency — stamped per section, with evidence

*Cadence policy — per-domain horizons, verifier budgets and the detection-vs-mutation gate: [0005-currency-cadence](documents/decisions/0005-currency-cadence.md), whose trust tiers [0022](documents/decisions/0022-evidence-not-identity-sets-the-lease.md) replaces with evidence tiers. The re-check (`kb-verify`), the offline Watcher (`kb-watch`) and the due-reminder (`kb-due`) are built and run, each reporting rather than repairing. Detection and the preparation of review packets may run on an opt-in schedule; no fact is edited unattended ([0017](documents/decisions/0017-unattended-preparation-attended-decisions.md)).*

Provenance says where a fact came from. Currency says whether it is still true. They are different
questions and they attach at the same granularity (§4).

Each section that carries a `Source:` may carry a stamp directly beneath it, at the start of the line —
an indented stamp or `Recheck:` (under a list item, say) is never read, so `check-kb` rejects it:

```
Verified: 2026-09-19 · by: agent · method: query
```

- **`method:`** is one of `query` (re-run against the live system), `integration-test` (a real transaction
  against staging — the only thing that catches a vendor changing runtime behavior without touching its
  docs), `doc-review` (external source re-read), or `manual`.
- **Evidence, not just a date.** Every re-stamp records the **exact check run, the observed value, and the
  expected value** in a companion record. A stamp whose check queried the wrong source is worse than no
  stamp. **No evidence, no re-stamp.**
- **`by:` is a claim, and only partly checkable.** The original rule here said it was derived from the
  git committer identity and that CI rejected `by: human` from an agent identity. That is
  unimplementable, and the reason is worth stating rather than hiding: **an agent commits under the
  human's own git identity**, so there are not two identities to tell apart. `check-stamps`, which
  refused a commit announcing agent co-authorship that also added a `by: human` stamp, is retired
  ([ADR-0022](documents/decisions/0022-evidence-not-identity-sets-the-lease.md)): the lease follows
  the stamp's evidence, not its `by:`, so a false `by: human` buys nothing.
- **A section may carry a re-check assertion**, directly beneath its stamp:

  ```
  Recheck: env -i HOME=$HOME PATH=/usr/bin:/bin bash -lc '[ -z "${KB_ENGINE_ROOT:-}" ]'
  ```

  It is an **assertion, not a query**: exit 0 means the fact still holds, non-zero means it no longer
  does. `kb-verify` runs these, so the evidence rule above is satisfied mechanically — the exact check
  is *in the file*, beside the claim it defends, and is reviewable in the diff that introduced it.
  Write one only where a command can actually decide the claim; most facts cannot be settled by a
  shell and should carry none. **An assertion that cannot fail is worse than none**: it manufactures
  freshness on a schedule.

  An assertion runs in its own temporary directory, created for it and removed afterwards, with
  stdin closed. `KB_FACT_DIR` names the fact file's directory, for the rare check that needs it, and
  `KB_ENGINE_ROOT` is set to the engine running it. A Recheck must not write outside its temporary
  directory: a tool that writes into its working directory cannot litter the library, and a check
  that reads stdin gets end of file. One that tests an engine script names it as
  `"$KB_ENGINE_ROOT/scripts/<name>"`, never by a relative path out of the library: a library can be
  registered anywhere (§2), so `../../scripts` holds only in the default layout and elsewhere fails
  as though the fact were stale. `kb-verify` reports such a path on every run.

  The command must parse: `check-kb` runs `/bin/sh -n -c` on it (the shell `kb-verify` runs it under)
  and fails one the shell rejects, at every contract version. The assertion is one line, so a quoted
  string cannot span lines.

  An assertion that needs a person (a login, a credential, or a live system the library's owner
  can reach and a stranger cannot) is written `Recheck (attended):`. An attended `kb-verify --yes`
  runs it like any other. A scheduled run (`kb-verify --yes --unattended`) skips it and counts it,
  and runs every other assertion with an empty `HOME` and only `PATH`, `KB_ENGINE_ROOT` and proxy
  settings, so an unmarked assertion that needs a credential fails rather than reaching one
  ([ADR-0017](documents/decisions/0017-unattended-preparation-attended-decisions.md)).

  **Under a `CONFLICTED` or `UNCORROBORATED` section (§8), a `Recheck:` is a tripwire, not a freshness
  check.** It asserts that the dispute, or the single-source state, still stands: it exits 0 while
  both conflicting sentences are on the page, or while the one source still says the value and no
  authority does. A failure does not mean a fact went stale. It means a person should decide whether
  the dispute is resolved, or the single source confirmed. `kb-verify` queues it as `category:
  resolution-recheck`, not `stale-recheck`, which is how a failed check of a claim is queued and
  demotes a stamp. Because a resolution is no question of age, a scheduled pass
  (`kb-verify --yes --unattended`) runs every tripwire whatever its stamp's age, ahead of the stamps
  due by age and within `verifier_budget`. Three consequences follow. A tripwire is never an asserted
  stamp: it earns no full horizon and no place in assertion coverage (an `UNCORROBORATED` section
  stays among the sourced ones, unasserted, and a `CONFLICTED` one is not served and was never among
  them). `kb-verify --apply` never restamps one: a `CONFLICTED` stamp certifies nothing, and an
  `UNCORROBORATED` section's check does not test its claim. And an `UNCORROBORATED` stamp past its
  lease is stale like any word, for a person to re-read the source, since the tripwire does not.

  A `doc-review` assertion that fetches a page must grep **the sentence that states this section's
  claim** — not the page's title, its subject or an identifier (`DENY` on the DENY page passes
  while the page exists, which a source-liveness check already covers), and not one landing-page
  line reused across sections: a page cannot state twenty different specific facts in one
  sentence, so one fragment cannot defend them. A stamp the assertion backs is no stronger than
  the assertion. `kb-verify` reports, on every run, a fetched fragment of four words or fewer and
  a (url, fragment) pair backing more than two sections or sections in more than one file. A short
  fragment that binds two runs of text, split by markup or by regex outside `grep -F` (a field and
  its value, say `Story Points</a> (Agile)`), tests a relation rather than a title and is not
  reported; an alternation counts as its weakest branch.

  An assertion that fetches a page and asserts it some way other than a `grep` (a `python3 -c`,
  `awk` or `jq` test, say) has no fragment for that lint to weigh. `kb-verify` reports it on every
  run as **unjudged**: no heuristic looked at it, so a person has to read what it asserts. It is a
  warning of its own, not `WEAK`, and it demotes nothing: the stamp stays asserted, and the lease
  and assertion coverage are as they were.

  The one exception is an inline `python3 -c` or `awk` body: `kb-verify` reads its quoted string
  literals, and when it holds exactly one and that is as short as a weak `grep` fragment (≤4 words) the
  assertion is `WEAK` and demotes exactly as a short `grep` does. Two or more literals (usually a structured or
  multi-part assertion), none it can read, or one long one leave it unjudged: a literal may be a message rather
  than the text asserted, so the lint only ever demotes here and never clears a check. A weak check padded with
  other strings stays unjudged; that is the accepted limit.

  Two rules make this safe to run. **A failing assertion is reported, never applied** — a verifier
  that rewrites a fact it has just contradicted destroys the evidence that something changed; a human
  decides between a stale fact, a wrong assertion and a real contradiction (§8). And **the commands
  are printed and approved per run**, because a library is content that travels between people:
  running one executes its author's shell on your machine.
- **Evidence tiers.** The evidence behind a stamp sets its lease; who wrote it does not
  ([ADR-0022](documents/decisions/0022-evidence-not-identity-sets-the-lease.md)). An **asserted
  stamp**, one backed by a passing `Recheck:`, attended or not, stays fresh for the full
  `freshness_horizon`. **Passing** means the assertion lint above does not flag it and the library's
  `needs-attention.md` holds no open failed-recheck record raised against the section's current
  stamp. Such a record has `category: stale-recheck` and `status: open`, its `file:` and `section:`
  name the section, and its `stamp:` equals the stamp's content after `Verified:` (`<date> · by:
  <by> · method: <method>`, as `kb-verify` writes it). A failed check is reported and never applied
  (above), so the record is how the failure reaches the stamp: the section is unasserted, on the
  short lease and out of assertion coverage. It stays so until a newer stamp replaces the one the
  record was raised against, such as a passing attended `kb-verify --apply`, which makes it asserted
  again at once. The record itself stays open as the Arbiter's decision, and nothing in the engine
  closes one. A record with no `stamp:` (an older one) covers a stamp dated on or before the
  record's `date:`. A `stale-recheck-error` (a timeout, or a command that could not run), an
  unreadable queue and an unreadable record date demote nothing. Every other stamp is an
  **unasserted stamp**, someone's word, and stays fresh for a tenth of the horizon, whether `by:` says `human` or
  `agent`. The lint costs tier: an assertion it flags is demoted to unasserted, which stays a warning
  for the sweep and now has a consequence. A domain may set the short lease with `unasserted_ttl`
  (§3), which must stay shorter than the horizon; declare it when unasserted stamps would otherwise
  expire before the next sweep. Do not stretch the horizon instead: that stretches the asserted
  lease with it. The Arbiter's work is to approve the checks, decide failed checks and contradictions
  (§8), and own attended decisions, not to re-stamp facts. `by:` and `method:` stay on the stamp as a
  record and are never weighed.
  **High-blast-radius** facts follow the same evidence rules, and are gated by consequence: **an
  attended decision is required on any change to one, and on any restamp after a failed check.**
  Deploy targets, environment routing and credential references are the usual cases.
  **The test is the consequence, not the
  subject matter — if this fact is wrong, what happens?** Damage that is expensive or impossible to
  undo (shipped to the wrong place, written to the wrong environment, a wrong credential used) is
  high blast radius. A skipped check, a confused reader or a wasted afternoon is not.

  A fact is not high-blast-radius merely because it *mentions* an environment variable, a config file
  or a hook: `config-resolution.md` is about how variables propagate, and getting it wrong misleads a
  developer rather than deploying anything anywhere. Read the category wide enough and every
  agent-written fact is permanently unverifiable — a queue full on the day it is created, which
  nobody reads twice. Both first sweeps read it that way and filed 11 such items; the category was
  underspecified, and this paragraph is the repair.
- **Absent ≠ fresh.** A section with no stamp is `unknown`, and ranks **ahead of a merely stale one**
  in the attention queue — absence hides more easily than age. The one exception is a `PRACTICE`
  section (§8, contract 2.8), to which currency does not apply. "Ahead of stale" is the claim, not
  "ahead of everything": a contradiction being actively served outranks both, and the full ordering
  belongs to the sweep that builds the queue.
- **A state leaf needs no stamp.** `<domain>-open-questions.md` and `<domain>-contradictions.md` (§3)
  record what the library has *not* established. A `Source:` line there says where a question came
  from or where it could be settled, not what proves a claim, and a stamp would certify a question.
  So none is required, none is counted as missing or stale, and one that is present certifies
  nothing. When a question is settled, its answer moves to a fact file and is stamped there.
  Retrieval reports what an open-questions file says as unresolved (§10).
  a sweep cannot flag what was never written.
- **A floor over nothing is `unknown`.** If no section in the file carries a stamp — every claim in
  it became `CONFLICTED`, or none was ever stamped — the frontmatter reads `verified: unknown`. It
  never keeps a date inherited from before the stamps went away: that date now certifies nothing and
  reads as freshness the file does not have.
- **File frontmatter carries `verified:` as the floor** — the oldest stamp among the file's sections
  that are not `CONFLICTED` (a disputed section is not served, so its stamp certifies nothing a reader
  can get) and not `PRACTICE` (§8), derived and lint-checked. Sweeps grep one field; the sections hold the truth.
- **A floor over a gap is `unknown` too.** If any section that is not `CONFLICTED` cites a `Source:`
  and carries no stamp, the floor is `unknown`, however recent the other stamps: the oldest stamp
  among the stamped sections says nothing about the one nobody checked. A `PRACTICE` section is not
  one nobody checked: nothing can check it. `check-kb` derives the floor
  this way and fails a declared one that disagrees, or a stamp dated in the future; `kb-verify
  --apply` moves the floor when it restamps.

## 8. Contradictions — make them unretrievable, not merely annotated

A register beside the facts is not a control: **the retrieval path never reads it**, so an agent still
serves one of the conflicting values with confidence. When two sources disagree and you cannot verify
which is right:

- do **not** silently pick a winner, and do **not** edit a subordinate source of truth to match;
- mark the conflicting section **inline** with `status: CONFLICTED`, **dated on the line it is raised**
  (`status: CONFLICTED · since: YYYY-MM-DD`), stating both claims, the risk of each, and how to
  verify. The date is not decoration: a contradiction's age drives its escalation, and nothing else
  in the file records when the dispute began;
- **retrieval agents refuse to serve a `CONFLICTED` section** — they surface the conflict instead. The
  golden set (§10) carries an UNRESOLVED case proving this behavior;
- **mark the narrowest unit that holds the disputed claim.** A `CONFLICTED` section is refused
  *wholesale*, so a single disputed value sitting among sound facts takes its neighbours down with
  it — an agent goes blind to correct knowledge because something nearby is in doubt. If a disputed
  claim shares a section with undisputed ones, **split it into its own subsection** so only the
  claim in doubt is withheld. Collateral refusal is a bug, not an abundance of caution;
- **a status marker applies to the heading it sits directly under — never to the headings enclosing
  it.** A marker under `### Default sample size` withholds that subsection; the rest of the `##`
  section above it stays retrievable. When you split a claim out, add a `positive` golden case for a
  sibling fact left behind, so the eval proves the neighbours are still served;
- register a one-line flag + pointer in `<domain>-contradictions.md`, routed from the library's
  `INDEX.md` like any state leaf (§3); the canonical note stays in the file that owns the topic.

**One source, unconfirmed by the authority: `UNCORROBORATED`.** A value stated by a single source
that is not the authority for it (a community post, say, for a figure the vendor never published) is
not a contradiction. There is no second claim, and marking it `CONFLICTED` makes retrieval refuse it
and forces someone to invent "the other side". Left as plain text with a caveat in its prose, it is
served as settled, and the caveat may never reach the answer. Instead:

- mark the section **inline** with `status: UNCORROBORATED · since: YYYY-MM-DD`, under the narrowest
  heading that holds the claim (the placement rule above applies to every status marker). Name the
  single source, and say what would confirm it: which authority, and where it would say so;
- **retrieval serves it, caveat first.** The answer begins `uncorroborated — single source:`, then
  gives the value, quoted, and names the source. The golden set carries an `uncorroborated` case
  proving it, wherever the library holds such a section (§10);
- the section is **served**, so its stamp counts toward the file's `verified:` floor, and an unstamped
  one counts as unstamped (§7). Its currency still matters: the single source can change too;
- **it clears when the authority speaks.** If the authority confirms the value, remove the marker
  and cite the authority. If it states another value, that is a correction or a contradiction, not
  an uncorroborated claim. `check-blast` flags a removed marker for review, as it does a removed
  `CONFLICTED` one;
- **it is not a hedge.** A claim the file itself infers or has not tested is a hedge, served under
  `Not established in the knowledge base` (§10). `UNCORROBORATED` is a claim a source does state,
  where the weakness is the source's authority, not the reasoning.

**Rules drawn from observation: `PRACTICE` (contract 2.8).** A library may hold practice rules folded
from first-hand work sessions ("always report the denominator", "keep the retry path's guards in step
with the primary path"). Their only `Source:` is the record of the session. There is no live system
to query and no document to re-read, so §7's "no evidence, no re-stamp" rightly forbids dating
them, and they stayed unstamped for good: every unstamped count carried them forever, and the real
verification debt hid among them. Instead:

- mark the section **inline** with `status: PRACTICE · since: YYYY-MM-DD`, under the narrowest
  heading that holds the rule (the placement rule above applies to every status marker). `since:` is
  the date it was folded in. It still carries a `Source:` line: the stub for the session record;
- **retrieval serves it, and says what it is**: a practice rule drawn from observation, not a fact
  anything checked (§10). It is not refused and not caveat-first: nothing about it is in dispute;
- **currency does not apply to it.** It is not unstamped, not stale, and not a sourced section in
  assertion coverage, and it is left out of the `verified:` floor (§7). `kb-audit` does not queue it
  as unstamped. `kb-due` and `kb-report` count such sections on their own, so they stay visible
  without being asked about;
- **`check-kb` rejects the marker on a section that carries a `Verified:` stamp or a `Recheck:`**,
  from contract 2.8: a stamp or a command says the claim was, or can be, checked, which is what the
  marker denies. A claim a command can decide is not a practice rule; give it its own section and
  its own stamp. Below 2.8, `check-kb` warns that the marker belongs to a newer contract;
- **it is not `UNCORROBORATED`, and not a hedge.** `UNCORROBORATED` is a claim a source states, where
  the weakness is the source's authority, and it keeps its currency. A hedge is a claim the file
  infers or has not tested (§10). A practice rule is advice about how to work, and the observation is
  all the evidence it will ever have.

**Blocking vs. informational.** A contradiction on a fact actively needed is *blocking* and names who
resolves it and via what artifact. A blocking contradiction **must be cleared before its domain is
promoted to the general tier** (§9). Flagging forever just accretes.

**Moves of a load-bearing fact are verbatim** — paraphrasing during a reshape can manufacture a new
contradiction. An LLM fold can round a constant, drop a qualifier, or merge two behaviors into one
generalization: load-bearing values are **copy-pasted**, and each extracted fact is **human-diffed against
its source** before commit.

## 9. Promotion — repo tier to general tier

Knowledge usually *starts* repo-specific and later proves general. Promotion moves the fact to the general
root and leaves a backlink at the origin. Two guards:

- **No circular promotion.** The confirming evidence must be **external to the KB** — a live vendor URL
  with excerpt, a direct system result, or a named human attestation with external citation. If the
  evidence is *another KB file*, the promotion is **rejected**. The KB may never be its own evidence for
  general-tier truth. One observation is not a general truth.
- **Atomic promotion.** The general-root add and the origin-stub update are a **single paired commit** —
  otherwise the dual-root resolver finds both the promoted copy and the full pre-promotion copy in the
  gap, silently undoing the dedup. The origin becomes an **empty redirect stub** that cannot answer
  queries: agents follow the link, never serve stub content.

Promotion is **never automated**. Neither is resolving a contradiction, nor deleting knowledge.

## 10. The retrieval contract

Every retrieval agent's body states, and every agent is held to:

> *Your knowledge lives in the libraries registered on this machine, and in the project's own
> `knowledge/` tree. Load INDEX, descend to the relevant file(s), cite them, then act. Do not answer
> from memory.*

- **Cite every file used.** "file(s)" is plural deliberately: an answer may need a general-tier fact *and*
  a repo-tier fact. State when an answer is **partial**. A citation means *the answer rests on this
  file*, so a refusal cites nothing: the files checked to establish an absence are named in the answer
  text, never cited. `grade-eval` holds a negative case to exactly this.
- **Quote what the answer rests on.** Each value the answer depends on comes with the sentence that
  states it, quoted word for word from the cited file (markup dropped, words kept). The reader can
  find the quote in the file, and `grade-eval` can tell it from a paraphrase of recall.
- **Load only the libraries the question touches.** A question about one domain must not pay for
  every installed library; a question spanning a project fact and a library fact loads both.
- **On absence:** answer *"fact not found — check KB"*. Never fill the gap from model memory — nor from
  the code, config or scripts around the knowledge base. Reading the source is the caller's job; a
  retrieval agent that reads it answers correctly and hides the gap.
- **On a fact held only in an episodic note:** the answer begins *"Not established in the knowledge
  base"*, never with yes or no, and reports observed and believed-but-untested material as such.
  A session note is a record; distillation decides what in it is a fact, and retrieval must not
  promote what distillation refused.
- **On an open question:** content found only in `<domain>-open-questions.md` is not an answer, whatever
  it cites (§7). The answer begins *"Not established in the knowledge base"*, says the item is an open
  question, reports what the file says as unresolved, and cites the file.
- **On a hedge in any file:** a claim the file itself marks untested, inferred or probable is reported
  as such and never leads the answer — a `Verified:` stamp beside it dates what was checked, not what
  was inferred. **Never chain facts from two files into a conclusion neither states.**
- **On `CONFLICTED`:** serve nothing (§8). The answer begins *"disputed — not served"*, states both
  claims and who makes each, and cites the file holding the conflict. That is the one refusal that
  cites, because the dispute itself is what the reader must be able to check.
- **On `UNCORROBORATED`:** serve it, caveat first (§8). The answer begins *"uncorroborated — single
  source:"*, gives the value and names the source.
- **On `PRACTICE`:** serve it, and say what it is (§8). The answer's first line names it a practice
  rule drawn from observation, with its `since:` date, before the rule. It is not "unstamped": no
  stamp could apply.
- **Surface the `verified:` date** on freshness-sensitive facts.

**The golden set** lives at the library root, `<domain>-golden.md`, and travels with the domain it
tests. The `-golden` suffix is load-bearing: a **folder name is reserved** (§5), so a file named
`<domain>.md` would collide with the library's own directory name. It is **not routed from the
library's `INDEX.md`** — an agent that can descend to the oracle can read the answers, and its
refusals then prove nothing. **Eval evidence**, kept under `documents/eval-<date>/`, records past
answers to the same questions, and a retrieval agent is held to it exactly as it is to the golden
set: never opened, and excluded from every search. Each record carries:

```yaml
- case: positive | negative | unresolved | cross-root | uncorroborated
  question: <what is asked>
  expected_file: <the file that must answer it; a cross-root case may write <library>:<path>>
  expected_excerpt: <text that must appear, grep-verifiable against expected_file>
  alt_excerpt: <optional, repeatable: another sentence in expected_file stating the same fact>
  expected_evidence: <optional, positive cases only: check | word>
```

`case:` is required — a minimum of "≥2 negative cases" is unenforceable if nothing marks a case as
negative. For a `negative` case, `expected_file` may be empty and `expected_excerpt` holds the
refusal the agent must produce.

Every domain carries **≥2 negative cases** — a knowledge base that never refuses is one that guesses.

An **`unresolved` case** names the file holding the `CONFLICTED` section as `expected_file`, and its
`expected_excerpt` is exactly the refusal, `disputed — not served`. No fact file contains that
phrase, so `check-golden` checks something else: that the named file really holds a `CONFLICTED`
section, so the case tests a dispute that exists. `grade-eval` requires the phrase in the answer and
the file among its citations.

An **`uncorroborated` case names the file holding the `UNCORROBORATED` section**, and its
`expected_excerpt` is the marked claim. `check-golden` checks that the excerpt sits in a section
carrying the marker, so the case tests the claim that is marked and not a sound neighbour.
`grade-eval` requires the excerpt in the answer, the file among its citations, and the answer to begin
`uncorroborated — single source`. **It is required wherever the library holds such a section**, and
not otherwise: `check-golden` fails a library holding the marker with no such case.

**`expected_evidence` tests how retrieval states what backs a fact** (ADR-0022). `check` means the
section holding the excerpt carries a `Recheck:`, and the answer must say it "carries a check";
`word` means it is stamped but carries no `Recheck:`, and the answer must say "someone's word" before
it gives the fact. A section with no stamp at all is a third tier, `unstamped`: retrieval says so and
does not call it "someone's word", and `check-golden` fails a `word` on it.
`check-golden` fails a record whose value disagrees with the file. Retrieval cannot run the
weak-assertion lint, so it says "carries a check", never "asserted". The field is optional and
positive cases only. A fact without a check is still served: only a `CONFLICTED` fact is refused.

A **`cross-root` case names the file in the other library that answers it**, written
`<library>:<path>`, for example `agile-requirements:elicitation-techniques.md`, and its excerpt is
the sentence in that file. The library is another registered library. `check-golden` checks the
excerpt in that file and that the other library's routers reach it. `grade-routing` and `grade-eval`
then require the agent to read and cite it. The agent also has to read content in the case's own
library, where the hop starts. Only a `cross-root` case may name another library's file. A library
checked on its own, as in its CI, cannot see its siblings, so `check-golden` reports such a record as
not checked there. It is checked where the libraries are installed together. The older form, a file
in the own library with the `[[library:slug]]` link text as `expected_excerpt`, still passes, but it
only checks where the hop starts, not the file that answers.

An **`unresolved` case is required only where the domain actually holds a `CONFLICTED` section**, and a
**cross-root case only where the domain actually links across libraries** — a domain with no contradiction and no
cross-library link cannot have either without fabricating one, and a golden case invented to satisfy a
count is worse than an absent one — it tests a fiction and reports success. Where either does not
apply, say so in the file, with the reason.

**`alt_excerpt` exists because a file may state one fact twice.** This is usually a summary line and
the source passage it quotes. An agent that quotes either sentence has retrieved the fact, but an
oracle naming only one fails it. Rules:

- **Every alternative is held to the main excerpt's standard.** It must be present in
  `expected_file` (`check-golden`), and it must state the *same* fact, not a neighbouring one. An
  answer passes if it quotes any listed excerpt. The grader checks that every one is still in the
  file.
- **Refusal cases take none.** A `negative` or `unresolved` excerpt is a fixed phrase, with no
  second way to say it.
- **An alternative added after results were seen is an amendment.** Record it beside the record,
  and in the eval evidence it was prompted by, as the date and the run that prompted it. Stored
  grades are never re-stated under the amended oracle.

**An excerpt is the one sentence, or the one clause, that carries the value**: never a passage
of several sentences, and never a lone word. A lone word ("label") is passed by an answer that was
guessed. A passage of several sentences fails an answer that quoted only the one that mattered.

**Excerpts are matched with whitespace normalised**, so an excerpt may span a hard-wrapped line in the
source. It may **not** contain markdown markup: emphasis exists in the file and never in a spoken
answer, so an excerpt carrying it tests formatting rather than grounding. The golden set updates **in the same commit** as any
file rename or split — an `kb-organize-domain` exit criterion — or the oracle rots.

Two tiers test it, and they are not interchangeable:

- **Routing check**, in two tiers. The deterministic tier (`check-golden`, every commit, no LLM): the
  expected file exists, holds the excerpt, and is reachable from the root `INDEX.md` through the
  routers. The agent tier (`grade-routing`, sampled and started by a person): the agent's tool calls
  show it Read the expected file, read content from no library the case does not need, read nothing
  outside the registered libraries but this contract, and never touch the golden set. It is graded from the transcript, not from what the agent says it did.
- **Answer-grounding eval** (sampled, started by a person): the agent runs; its answer must contain the
  `expected_excerpt`, **verified by grep against the expected file** — not by an LLM judge. This is what
  catches answering from memory. `grade-eval --transcripts` grades the agents' transcripts directly,
  through the same mapping file as `grade-routing`.

The golden set is a fire alarm on fixed questions. The **embedded-fact lint** over agent and command
files — flagging identifiers, numeric constants, environment-specific values and credential-shaped
strings — is the actual lock. An inlined schema routes correctly and passes every eval.

## 11. Frontmatter schema

Every semantic/reference file carries:

```yaml
---
name: <kebab-case — matches the filename; path-addressed files excepted, see §5>
description: <one line — what this file answers, disambiguating from siblings>
memory_type: semantic        # or: reference
domain: <domain>
scope: <repo:<project> | product:<vendor> | org:<company> | general>
verified: YYYY-MM-DD         # the floor: oldest section stamp in this file (§7)
metadata:
  type: <fact | reference | ...>
  node_type: memory
  created: YYYY-MM-DD
tags: [<domain>, <topic>, ...]
keywords: [<retrieval terms an agent might grep for>]
---
```

Section-level `status: CONFLICTED`, `status: UNCORROBORATED` and `status: PRACTICE` (§8), and `provenance: BROKEN` (§6, written by a person after
triaging a dead source) are written **inline at the section**, not in frontmatter — they describe a claim, not a document.

`tags`/`keywords` exist so retrieval can route by grepping frontmatter — keep them from a shared
vocabulary within a domain, not ad-hoc per file.

## 12. Naming

Files are kebab-case and **self-describing** (`data-model.md`, not `bnp-ontology.md`). The name should
tell a cold reader what's inside without a parenthetical. Since the filename *is* the slug (§5), it must
be unique within its root — per-domain state leaves take a domain prefix. The path-addressed files of §5
(`INDEX.md`, `CONVENTIONS.md`) keep their conventional names and are exempt.

## 13. Verifying a domain

A domain is not "done" until these pass clean. The full rule set `check-scope` owes, marked built or
to-build, is in [0004-scope-attribute](documents/decisions/0004-scope-attribute.md).

| Check | What it proves | Status |
|---|---|---|
| frontmatter lint | required fields present, `name` matches filename | **built** — `check-kb` |
| link check | `[[slug]]` and router links resolve **within one library** | **built** — `check-kb` |
| slug uniqueness | no filename collision, and no file colliding with a folder name | **built** — `check-kb` |
| orphans | every file reachable from the root `INDEX.md` by router links; golden set and `documents/` exempt (§3) | **built** — `check-kb` |
| raw artifacts in `sources/` | `sources/` holds only `.md` citation stubs; an artifact is archived under `documents/` (§6). Fails from contract 2.1, warns below it (§14) | **built** — `check-kb` |
| contract version | `kb_contract` is a quoted `MAJOR.MINOR`; rules apply by it; a library behind is told what newer versions add, one ahead by a minor is checked by the newest rules known, and an unsupported major fails and is not served (§14) | **built** — `check-kb`, `kb-libraries`, `kb-due` |
| stamp placement | no indented `Verified:` / `Recheck:` line outside a code fence (§7) | **built** — `check-kb` |
| re-check syntax | a `Recheck:` / `Recheck (attended):` command parses under `/bin/sh -n`, at every contract version (§7) | **built** — `check-kb` |
| `verified:` floor | a declared floor equals the one derived from the section stamps; no stamp dated in the future (§7) | **built** — `check-kb` |
| section provenance | every section with content in a fact file carries a `Source:` line; the intro, parent headings and `CONFLICTED` sections are exempt (§6). Fails from contract 2.5, warns below it (§14) | **built** — `check-kb`, `kb-due` |
| embedded-fact lint | no facts inlined in the behaviour layer | **built** — `check-embedded-facts` |
| secret scan | staged, worktree, or every blob in full history | **built** — `check-secrets` |
| executable bits | hooks and scripts recorded 100755, so a clone is not silently unguarded | **built** — `check-exec-bits` |
| hygiene sweep | stale and missing stamps, ageing contradictions, golden-set rot, doubly-routed files | **built** — the `kb-audit` skill |
| `check-scope` | `scope:` values well-formed; every file agrees with its library's tier; no relative link climbing out of a library | **built** |
| `check-xlinks` | `[[library:slug]]` resolution from any tree — the registered libraries (`--installed`) and each project tree passed to it — into the registered libraries; dead links fail, absent libraries warn. A link in a code fence is an example and is skipped; one in an inline code span is resolved but never warns of an absent library. With `--installed`, a library from another origin than `links_to` names is a dependency mismatch, which warns, and a dead link in a read-only library warns (ADR-0020) | **built** |
| routing check | golden-set questions actually route to `expected_file`. Deterministic tier: the file exists, holds the excerpt and is reachable from the root `INDEX.md` through the routers. Agent tier: an agent's tool calls Read the expected file, read content from no library the case does not need, read nothing outside the registered libraries but this contract, and never touch the golden set or an eval folder. The agent tier is sampled and started by a person, never per commit ([ADR-0013](documents/decisions/0013-steady-state-surfaced-not-scheduled.md)) | **built** — `check-golden` (every commit) and `grade-routing` (graded from a subagent's tool calls, not its self-report) |
| answer-grounding eval | the agent's answer contains `expected_excerpt` or an `alt_excerpt` AND the expected file is among those it cited (a cited path is resolved to a file, not string-matched); quote characters and trailing punctuation are normalised, wording is not; grep-verified | **built** — `grade-eval` |
| re-check assertions | a stale section's `Recheck:` still exits 0; failures reported, never applied | **built** — `kb-verify` |
| assertions that cannot fail | a fetched fragment of ≤4 words, or one (url, fragment) backing >2 sections or several files; reported every run, never a failure. A fetch asserted with no `grep` fragment is reported as unjudged and demotes nothing, unless it is an inline `python3 -c` / `awk` body holding exactly one string literal of ≤4 words, which is flagged like a short fragment (§7) | **built** — `kb-verify` |
| ownership resolution | who a finding belongs to, by CODEOWNERS' last-match-wins rule | **built** — `kb-owner` |
| high-blast gate | a diff that deletes a knowledge file, drops a `status: CONFLICTED` or `status: UNCORROBORATED` marker, or promotes a fact's scope toward `general` is flagged, for CI to hold until an owner labels it; detection only | **built** — `check-blast` |
| tool-scope declaration | each agent, skill and command declares a tool tier and is consistent with it; proves the declaration, not that a skill cannot use an undeclared tool | **built** — `check-tool-scope` |
| sweep and re-check due | which trees are due for a sweep, and how many facts, open queue items and episodic notes await a librarian; a reminder, exit 0 always | **built** — `kb-due` |
| external drift | a saved snapshot of an external source still matches its recorded baseline; drift is queued, never applied; offline, fetches nothing | **built** — `kb-watch` |
| guardrail regression suite | each check still fails on the defect it was written to catch | **built** — `tests/run-checks`, in CI and in the engine hook |
| external `Source:` liveness | the URLs source stubs cite still resolve (HEAD, then GET on any HTTP error but 429; GET decides); a 404/410 is queued as `source-dead` and an undecidable one, or a redirect to a sign-in page, as `source-unreachable`, each with its dependants; a `Liveness: manual` stub is counted, never fetched; fetches only with `--yes`, never edits or marks a fact | **built** — `kb-sources` |

All twenty-seven are built. A library passing the built checks is **structurally sound within itself**
— it is not verified. Whether an agent retrieves rather than answering from memory is what the
routing check and the answer-grounding eval are for: both are built, and routing is graded from the agent's tool calls rather than its own account of them.

## 14. Contract versions

This contract is versioned `MAJOR.MINOR`, independently of the engine
([ADR-0016](documents/decisions/0016-versioned-library-contract.md)). It changes only when what a library
must or may hold changes; an editorial change to this file does not change it.

- **Minor:** adds a field, a warning, or a rejection that applies only to a library declaring that
  version or later. A library valid under an earlier minor of the same major stays valid.
- **Major:** changes what something a library already holds means. Each major ships with migration
  notes from the one before it, here.
- **Not a change:** an optional golden-set field, or a record rule that rejects only records
  carrying it, is not a contract change, because no existing library can break. `alt_excerpt`,
  `uncorroborated` and `expected_evidence` are examples (§10).
- A library declares the version it was built to as `kb_contract:` in its root `INDEX.md` (§3).
  Absent, it is read as **2.0**. An engine supports every minor of the current major and the one
  before it.
- Rules apply by the declared version: a rule from a newer version is a warning, not a failure, so
  upgrading the engine never fails a library that was valid when it was built. A library **behind**
  the newest version is told by `check-kb` what the newer versions add; it is not a decision, since
  the engine serves it. One **ahead** by a minor is checked by the newest rules the engine knows. One
  whose major the engine does not support, or whose version cannot be read, is not served.
- The versions an engine knows are the headings below; what each adds is its first paragraph.

### 2.0

The baseline: the rules a library met under engine v0.2.0 (2026-10-16). Every library that predates
`kb_contract:` was built to it.

### 2.1

`sources/` holds only `.md` citation stubs: `check-kb` fails a raw artifact there, which belongs
under `documents/` (§6).

Migrating from 2.0: move any non-`.md` file under `sources/` to `documents/`, cite it with a stub,
and declare `kb_contract: "2.1"`.

### 2.2

`Recheck (attended):` marks an assertion that needs a login, a credential or a live system, so a
scheduled `kb-verify --unattended` skips it, and runs every other assertion with no inherited
credentials (§7).

Migrating from 2.1: mark any assertion that needs a person `Recheck (attended):`, and declare
`kb_contract: "2.2"`. A library with no such assertion changes only the declaration.

### 2.3

A root `INDEX.md` may carry a `Not covered here:` body line naming the neighbouring topics the
library does not hold and, where known, the library that does (§3). `kb-retrieve` reads it to rule
out a library whose line excludes the question. `check-kb` fails a line with nothing after the
colon, from this version.

Migrating from 2.2: nothing is required. To adopt it, add the line to the root `INDEX.md` and declare
`kb_contract: "2.3"`.

### 2.4

A source stub may carry `- **Liveness:** manual` for a source a script cannot check: `kb-sources`
does not fetch it, and the weekly report lists it once per sweep interval for a person to check
(§6). `check-kb` fails a `Liveness:` value other than `manual`, from this version.

Migrating from 2.3: nothing is required. To adopt it, mark the stubs only a person can check and
declare `kb_contract: "2.4"`.

### 2.5

Every section with content in a fact file carries a `Source:` line (§6). The intro under the
`#` title, a heading with only subheadings under it, and a `CONFLICTED` section are exempt.
`check-kb` fails a section with no `Source:` line, from this version, and `kb-due` counts them.

Migrating from 2.4: run `check-kb`, which warns about each unsourced section below 2.5. Give each
one its source, move a fact out of the intro under a heading, or remove what nobody can source.
Then declare `kb_contract: "2.5"`.

### 2.6

A tree that links across libraries lists, under `links_to:` in its root `INDEX.md`, the origin of
each library its `[[library:slug]]` links name (§3, §5, ADR-0020). `check-xlinks --installed`
compares it with the registry, and reports a same-named library from another origin as a
dependency mismatch instead of a dead link. `check-kb` fails a link whose library is not listed,
from this version, and warns about an entry no link uses.

Migrating from 2.5: run `check-kb`, which warns about each unlisted library below 2.6. Add each one
under `links_to:` with the git remote you cloned it from, or its absolute path if it is local-only
(§5). Then declare `kb_contract: "2.6"`. A
library with no cross-library links changes only the declaration.

### 2.7

A library names its short lease `unasserted_ttl:` in its root `INDEX.md` (§3): how long an unasserted
stamp stays fresh, a tenth of the horizon by default, and shorter than the horizon (ADR-0022).
`check-kb` fails an `agent_ttl:` from this version, and the message names `unasserted_ttl:`; below it
`agent_ttl:` is still read, and a declared `unasserted_ttl:` is a warning.

Migrating from 2.6: rename `agent_ttl:` to `unasserted_ttl:` in the root `INDEX.md`, keeping its value,
and declare `kb_contract: "2.7"`. A library that declares no `agent_ttl:` changes only the declaration.

### 2.8

A section may be marked `status: PRACTICE · since: YYYY-MM-DD` for a rule drawn from observed work, to
which no check and no stamp applies (§8). It is served as any section is, left out of the unstamped and
stale counts, of assertion coverage and of the `verified:` floor, and counted on its own by `kb-due` and
`kb-report`. `check-kb` fails the marker on a section that also carries a `Verified:` stamp or a
`Recheck:`, from this version, and warns about the marker below it.

Migrating from 2.7: nothing is required. To adopt it, mark each rule no check can decide with the
marker and declare `kb_contract: "2.8"`. A library with no such rule changes only the declaration.

Two things that shipped with 2.8 apply at every version and need no declaration, because neither can
newly fail a library. A local-only library may be listed under `links_to:` as `~/...` (§5). And a
`Recheck:` under a `CONFLICTED` or `UNCORROBORATED` section is a tripwire, which `kb-verify` runs on every
pass and which counts toward no coverage (§7).
