# Damage that only shows up in aggregate

A separate lens from the defect checklist. Nothing here is a bug: every item compiles, passes its
tests, and reads acceptably in isolation. What they have in common is that the cost lands on the
codebase rather than on this change — and that they are what a fast writer, human or otherwise,
produces when the incentive is to have done something rather than to have done the right thing,
including when the right thing was nothing.

Read this pass with one question: *if fifty more changes like this land, what does this repository
look like?*

---

## Structural — flag these, they block

One of these merged badly shapes a hundred files afterwards.

### A new file with a name that means nothing

`utils/helpers`, `lib/common`, `services/manager`, `core/util`. A name with no domain in it is an
invitation: the next person with a homeless function puts it there too, and in six months it is two
thousand lines nobody can navigate.

Name it after what it does — `token-bucket-rate-limit`, not `rate-limit-helper` — or, better, move
the function into the one file that calls it. Most helpers extracted "for reuse" have exactly one
caller forever.

### A second implementation of something the repo already has

Another date formatter, another slugify, another retry wrapper. The two drift, the bug gets fixed in
one, and which one a given call site uses becomes a matter of when it was written.

Search before accepting any new utility. If the existing one does not quite fit, the change is to
extend it, not to fork it.

### An abstraction with one implementation

An interface, a factory and an adapter for a thing that has one concrete type and two call sites.
The cost — indirection, extra test surface, one more hop for every future reader — is paid now; the
benefit arrives if a second implementation ever exists.

Count the implementations. One means inline it and add the abstraction when the second appears.

### A flag for something that should be a decision

`ENABLE_NEW_X`, `USE_V2_Y`. Ask plainly: would anyone ever set this to the other value in
production? If not, it is not configuration, it is an unmade decision — and it doubles the number of
states the system can be in, forever, including the ones nobody tests.

### A contract change with no migration path

A column that is now non-null, a renamed field, a changed response shape, a new required parameter.
Somewhere there is deployed code or stored data that assumes the old shape.

Any diff touching schema, public types, API responses or a persisted format needs the migration, the
compatibility shim, or an explicit statement that nothing depends on the old form — and that
statement needs evidence.

### A file that doubled

A 180-line module leaving the diff at 450. Whatever convention the repository holds about size, this
is where it gets abandoned, and the next change has even less room to be clean.

### A dependency the diff barely uses

A new package added for one call that the standard library already covers, or added and not imported
at all. The install size, the transitive tree and the supply-chain surface are permanent; the
convenience was one line.

---

## Small things, individually — flag as suggestions

None of these is worth blocking. All of them together are what makes a codebase tiring to work in.

| Pattern | What to do |
|---|---|
| a `try`/`catch` around code that cannot throw; a null check on a value the type says cannot be null | delete it — a defensive check everywhere means the types are trusted nowhere |
| `catch` that logs and continues, or returns null | handle it or let it propagate; swallowing converts a failure into a wrong answer later, somewhere else |
| a comment restating the line below it | delete; comments are for *why*, and a comment that narrates goes stale silently |
| `throw new Error("Failed")`, "Something went wrong" | name the operation, the input and the failure — an error message is read exactly once, in the worst circumstances |
| a one-line function that only forwards to a field or another function | inline it |
| a hand-written `chunk`, `groupBy`, `debounce`, `deepEqual` | use the standard library; if it is genuinely absent, say so |
| a suppression added to quiet a warning — a widened type, an ignore comment, a disabled rule | resolve the warning, or keep the suppression **with the reason written beside it** |
| a test asserting something that is always true, or asserting that a mock was called | assert the behavior: the value, the stored state, the effect |
| a test where most of the setup is mocking and the assertions check the mocks | mock at the boundary only; a test of mocks passes when the code is deleted |
| a new import, export, parameter or variable that nothing references | delete it |
| a bare number with meaning — a retry count, a timeout, a status code | name it |
| new code in a different style from the file it sits in | match the file; style should cost the reviewer no attention at all |

---

## When not to flag

This lens is easy to overapply, and overapplied it becomes the noise it was meant to catch.

- The pattern was already there and this change only followed it. That is a separate conversation
  about the codebase, not a finding against this author.
- The abstraction has a second implementation coming in a change already written. Ask before
  assuming it does not.
- The "duplicate" utility differs in a way that matters. Read both before claiming they are the same.
- The file is long because the domain is, and splitting it would only scatter one thing across three
  files.
- It is a prototype, a spike, or explicitly throwaway, and everyone knows it.

The honest test for any item here: can you say what it will cost, concretely, and roughly when? If
not, it is taste, and taste goes in a conversation rather than a review.
