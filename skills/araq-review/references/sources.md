# Reading Araq's public reviews

These are paraphrases of selected public statements through December 2026.
Use them to choose questions. An inline review concerns the diff at that
time, which may have changed before merge. Check the current contract
before turning a preference into a finding.

## What makes a convincing objection?

| Review habit | Examples from the discussions |
|---|---|
| Name the first place that has the information | In [Nim #26679](https://github.com/nim-lang/Nim/pull/26679#discussion_r4555252652) a `nil` argument should leave `T` available for the next argument to bind. In [Nimony #3625](https://github.com/nim-lang/nimony/pull/3625#issuecomment-7993949834) the register planner already has the opportunity to demote a local before emission. |
| Use the contract visible to this phase | [Nim #26624](https://github.com/nim-lang/Nim/pull/26624#discussion_r4493316297) questions reading callee bodies to determine raising behavior. [Nimony #3516](https://github.com/nim-lang/nimony/pull/3516#discussion_r4946413513) objects to teaching destruction about continuations. |
| Store the invariant once | [Nim #26279](https://github.com/nim-lang/Nim/pull/26279#discussion_r4102194625) proposes preserving order in the data structure. [Nimony #3501](https://github.com/nim-lang/nimony/pull/3501#discussion_r4929222346) suggests collecting reads and writes together. [Nimony #3685](https://github.com/nim-lang/nimony/pull/3685#discussion_r5061410190) asks to fold a check into the existing traversal. |
| Try the adjacent case | A `distinct` array raises the question of [a distinct string](https://github.com/nim-lang/Nim/pull/26988#discussion_r4938106829). A fix involving `uint` meets [a 64-bit element on a 32-bit target](https://github.com/nim-lang/nimony/pull/3705#discussion_r5068507420). A parser change also has to account for [other control transfers](https://github.com/nim-lang/Nim/pull/26995#discussion_r4938087708). |
| Ask for the rule behind a list of exceptions | [Nimony #3784](https://github.com/nim-lang/nimony/pull/3784#discussion_r5101837722) asks which expressions actually denote mutable locations. [Nim #27044](https://github.com/nim-lang/Nim/pull/27044#issuecomment-7870617654) extends a proposed inference shortcut by one term to expose its limits. |
| Make the cost visible | [Nimony #3651](https://github.com/nim-lang/nimony/pull/3651#discussion_r5086518543) asks who pays when hot reload is off. [Nimony #3728](https://github.com/nim-lang/nimony/pull/3728#discussion_r5076041199) keeps an iteration bound where termination is uncertain. [Nim #26939](https://github.com/nim-lang/Nim/issues/26939#issuecomment-7579558482) distinguishes a performance expectation from a documented guarantee. |
| Show the caller's choice | [Nim #26890](https://github.com/nim-lang/Nim/pull/26890#issuecomment-7445206463) considers the lasting choice between two time types. [Nimony #3773](https://github.com/nim-lang/nimony/pull/3773#discussion_r5101105017) asks how to explain when to use a new I/O API. The merged fix changed the existing `readBuffer` contract. [Nimony #3638](https://github.com/nim-lang/nimony/issues/3638#issuecomment-8131185388) accepts an approach that respects binary data. |
| Justify expansion and name binding | [Nim #26226](https://github.com/nim-lang/Nim/pull/26226#discussion_r4008293349) suggests moving a large template body into a procedure. [Nimony #2970](https://github.com/nim-lang/nimony/pull/2970#discussion_r4538996766) points out that open `len` and indexing can make custom collections work. |
| Keep the change reviewable | [Nimony #3666](https://github.com/nim-lang/nimony/pull/3666#issuecomment-8180716084) calls for separate fixes in critical compiler code. [Nim #26881](https://github.com/nim-lang/Nim/pull/26881#issuecomment-7460720944) and [Nimony #3568](https://github.com/nim-lang/nimony/pull/3568#discussion_r5012795213) ask for focused regression tests to limit CI time. |

## Where a short comment needs context

- **Question the whole mechanism first.** [Nim #26196](https://github.com/nim-lang/Nim/pull/26196#discussion_r3977730434) asks whether serialization could preserve insertion order. [Nimony #3303](https://github.com/nim-lang/nimony/pull/3303#discussion_r4776656302) questions why generic substitution needs to recognize an enum's generated `$`. Both objections would change where the work happens.
- **Reuse the project's representation.** In [Nimony #3651](https://github.com/nim-lang/nimony/pull/3651#discussion_r5064866972) Araq asks for NIF in place of a custom syntax. Check the existing reader and writer before suggesting a new format.
- **A proposal can change.** In [issue #3591](https://github.com/nim-lang/nimony/issues/3591#issuecomment-8152947773) Araq considered removing a string conversion. His [follow-up](https://github.com/nim-lang/nimony/pull/3724#issuecomment-8153974570) locates write access in the type. The [merged change](https://github.com/nim-lang/nimony/pull/3725) retains read-only string views. Check what actually shipped.
- **A local objection can coexist with a better design.** In [PR #3735](https://github.com/nim-lang/nimony/pull/3735#discussion_r5083867258) the concern was deletion cost. [Caller responsibility](https://github.com/nim-lang/nimony/pull/3735#discussion_r5086275935) answered a question about lenient aliasing. Araq [agreed to split the change](https://github.com/nim-lang/nimony/pull/3735#discussion_r5086279109) and [welcomed a separate set design](https://github.com/nim-lang/nimony/issues/3767#issuecomment-8218594142). None of this establishes a blanket ban on deletion.
- **A hypothesis can stay a question.** In [Nim #27069](https://github.com/nim-lang/Nim/issues/27069#issuecomment-8099096720) Araq proposes toggling one option and explicitly leaves the explanation open. For a language change, [Nim #27044](https://github.com/nim-lang/Nim/pull/27044#issuecomment-7883207619) asks for the existing behavior, the documented rule and the cost of explaining the extension.

## Forum, chat and essays

The [Nim community](https://nim-lang.org/community.html) publishes a shared
chat archive. The Discord links below point to entries marked
`FromDiscord` with sender `<Araq>`. The IRC entry has nick `Araq`.

- [Discord, 24 February 2021](https://irclogs.nim-lang.org/24-02-2021.html#20:04:31) discusses default object equality silently filling in for an omitted domain comparison. Test a pair where structural and intended equality differ.
- [Discord, 8 March 2021](https://irclogs.nim-lang.org/08-03-2021.html#15:08:28) calls for profiling a surprising VM result. [Later that day](https://irclogs.nim-lang.org/08-03-2021.html#22:53:43) a file parsing discussion follows the memory cost and grammar assumptions of repeated splitting.
- [IRC, 16 August 2019](https://irclogs.nim-lang.org/16-08-2019.html#13:55:55) considers what apparently small node-kind changes do to macros that already work.
- [Forum on inference](https://forum.nim-lang.org/t/4743) discusses the cost of implicit rules in diagnostics and indirect calls. [The Nim 2.4 announcement](https://forum.nim-lang.org/t/14251) describes checking real packages for fallout. [The Nimony 6 release discussion](https://forum.nim-lang.org/t/14361#87361) gives a concrete example of review size delaying a feature.
- [Zen of Nim](https://nim-lang.org/blog/2021/11/15/zen-of-nim.html) provides the background on analyzable code and specialization. [Nimony design principles](https://nim-lang.org/araq/nimony.html) explains the concern for predictable work. [Implementing NIF](https://nim-lang.org/araq/nif_implementation.html) illustrates why cursor bounds and buffer lifetime are separate questions.
