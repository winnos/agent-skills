# Defect checklist

Load this when reviewing a diff, after the four questions in the body have a target. Two passes:
the first blocks a merge, the second does not. Cite `file:line` for every finding; a category name
with no line is not a finding.

Apply the base list always. Apply an overlay when the diff shows the trigger for it.

---

## Pass 1 — blocking

### Injection and untrusted input

- A query built by string interpolation. Type-casting the value first does not make it safe — the
  question is whether the value can change the *shape* of the statement.
- User-controlled data reaching an HTML sink: `innerHTML`, `dangerouslySetInnerHTML`, `html_safe`,
  `raw()`, a `| safe` filter, or a template that marks its output trusted.
- A shell command assembled by concatenation. Arguments belong in a list, not in a string.
- A user-supplied path used in a file operation without being resolved and checked against a root.
- Model or LLM output written to a database, a query, or a command without validation. It is
  untrusted input that happens to arrive from your own system.

### Concurrency

- Read, decide, then write — without the decision and the write being one atomic operation. The
  correct shape is a conditional update (`UPDATE … WHERE status = <old>`), not `if` then `set`.
- Find-or-create with no unique constraint underneath. Two concurrent callers create two rows, and
  the failure shows up later as duplicate data nobody can explain.
- Shared mutable state reached from more than one request, worker or thread with nothing guarding it.

### Authentication and authorization

- A new route with no authentication.
- Authenticated but not authorized: the caller is known, and nothing checks the record belongs to
  them. Any identifier taken from a request and used to fetch a record deserves this question.
- An administrative operation reachable by a normal caller.
- A per-item check missing on a bulk or batch endpoint — the single-item version is checked, the
  batch version loops past it.
- A token or session compared with `==` where a constant-time comparison is required.

### Exposure

- A secret in a log line, an error response, a client bundle, or the diff itself.
- Internal error detail returned to a caller: stack traces, driver messages, schema names.
- A response carrying fields nobody asked for — password hashes, internal identifiers, other users'
  data included by a broad serializer.

### Overlay — HTTP APIs

*Trigger: route definitions, an OpenAPI document, a GraphQL schema, controller directories.*

- A request body accepted with no schema validation.
- Mass assignment: the whole body spread into a model, so a caller can set fields the form never
  showed.
- File upload with no size or type limit; array input with no length limit. Both are memory
  exhaustion with a friendly interface.
- No rate limit on an endpoint that authenticates, registers, or sends anything (login, signup,
  password reset, invitation, OTP).
- A token or key passed in the URL query string, where it lands in logs and referrers. It belongs in
  a header.

### Overlay — browser front end

*Trigger: a front-end framework in the manifest, component or page directories, markup in the diff.*

- A URL from user input used as a link target with no scheme check — `javascript:` is a URL.
- A state-changing request with cookie-based auth and no CSRF defence, or a session cookie with no
  `SameSite`.
- User content rendered server-side without entity encoding.

---

## Pass 2 — worth saying, does not block

### The branch that forgot half its job

A condition sets one thing and not the other thing that was supposed to accompany it — the status
changes but the timestamp does not, the record is marked sent but nothing sends it. Related: a log
line that announces an action which the branch above it skipped.

### Coupling that no tool will catch

- A bare number appearing in more than one file. Name it once.
- An error message string used as a filter or a comparison somewhere else. Grep the literal before
  changing its wording.
- A value crossing a system boundary where its type can change — a numeric id serialized as a
  string, a hash computed over inputs that were not normalized first. These produce mismatches that
  are extremely hard to attribute later.

### Dead weight

Assigned and never read; imported and never used; a comment describing behavior the diff just
changed. Stale comments are worse than absent ones — the next reader believes them.

### Test gaps

- Only the happy path. No test for the validation failure, the error branch, the empty result.
- Assertions on shape but not on effect: the response is 200 and nothing checks that the email was
  queued, the row was written, the event was emitted.
- A security boundary added with no test that it actually refuses. Auth, rate limiting and access
  control need a test proving the negative case fails.

### Performance

- A query inside a loop; associations loaded per row rather than eagerly. The list is short in
  development and long in production.
- A list endpoint or query with no limit. "It only returns a few" is a statement about today's data.
- A linear search inside a loop over the same collection — a map lookup is one line away.

---

## Do not report these

Every one of these has a cost: it trains the author to skim, and the real finding gets skimmed too.

- Anything the diff already handles. Read the whole diff before writing findings — a fix three
  hunks down makes an earlier "problem" imaginary.
- Style and formatting. That is a linter's job, and if the repo has no linter, that is one finding,
  not thirty.
- "Consider X instead of Y" where Y is fine. Preference is not a finding.
- Redundancy that helps a reader — a check that is technically implied by the one above it.
- "Add a comment explaining this threshold." Thresholds change and comments do not follow them.
- "This assertion could be stronger" when the assertion already covers the behavior under test.
- A change made only for consistency with an unrelated part of the file.
- A harmless no-op — a filter that never matches, a guard for a case that cannot occur — unless its
  presence implies a misunderstanding that will bite elsewhere.

When unsure whether something belongs here, ask what the author does with it. If the honest answer
is "notes it and changes nothing", it was not worth their read.
