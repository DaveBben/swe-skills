# Ways a test is weak

### The weaknesses agent-written tests have

* **Asserts too little:** `assert result`, `is not None`, `len(x) > 0`, a type check, or one field of a result that has several. Any non-empty answer passes.
* **One case where the rule covers many:** one item, a quantity of 1, a discount of 0, all values equal, or input already sorted. A build that ignores the count, the field or the order passes.
* **One point on a rule:** a range tested at one value, a boundary from one side only, or one bad input where the rule refuses a whole kind. A constant, or `<` for `<=`, passes.
* **The expected value worked out like the code:** recomputed with the same formula, or copied from what the code printed. A shared bug passes both.
* **Testing the double:** the unit under test is mocked, or only the calls to a mock are asserted. Code that calls the mock right and computes the wrong result passes.
* **A double unlike the real thing:** an in-memory store or SQLite stands in for the production database, so constraints, ordering and transactions differ. Code that breaks on the real engine passes.
* **Happy path only:** no error, empty, duplicate, unauthorized, too-large or concurrent case. Code that crashes or corrupts data on any of them passes.
* **The raise, not the state:** an error test checks only that it raised. A write left half done passes.
* **Nothing checked at all:** an assertion inside a loop over a collection that can be empty, a parametrized test with no cases, or a `try` in the test that swallows the failure.
* **Implementation details:** private calls, internal fields or log lines are asserted instead of what a caller sees. A correct rewrite fails it, and a wrong build with the same internals passes.
* **Uncontrolled time and randomness:** a real clock, random values or a `sleep`. The test passes by luck and fails by luck.

### Where a passing test proves less than it seems

* **A circular oracle:** the test takes its expected value from the code it checks. It calls the function under test or one of its helpers, imports a constant from the product module, or compares against a snapshot or golden file the code wrote. Whatever the code does, the test agrees.
* **A pass with part of the Then unchecked:** the Then is every outcome a rule or example says follows, such as "the banner says so, with the time of the last good refresh". The test asserts some outcomes and not others, often a side effect such as a row written, a message sent or nothing changed. A build that drops the unchecked outcome passes.
* **An assertion product code can't fail:** the asserted value never passes through the code under test. It is the fixture's own value, a mock's configured return, the row the test itself inserted, a constant, or the input object read back. No wrong build can fail it.
* **Loose matching:** a substring, a `contains`, a regex with wildcards, a matcher such as `ANY`, a partial object match, a tolerance wider than the rule's rounding, an order-blind comparison where the rule fixes an order, or `>=` where the count is known. A build that gets the order, the precision or the other fields wrong passes.
* **An input no real upstream sends:** the test feeds a shape, type or format that the real caller, API, file or table never produces. For example, a number where the API sends a string, a date object where the caller passes text, or clean data where the real path sends it raw. Trace each input back to where it really comes from. The test passes, and the real input breaks the code.
* **A bite proof that proves nothing:** a bite proof is the evidence that a test fails on a wrong build. It is the red run, a line broken by hand, or a killed mutant. It proves nothing when the failure came from something other than the rule: an import, compile or not-implemented error, a stub's empty value that any assertion rejects, a break that crashes the whole module, or a mutation on a line the test never reaches. Apply the plausible wrong build yourself, and see the test fail on its assertion.
* **A status the evidence doesn't support:** a test named for behaviour it never checks, an `already passing` comment with nothing it guards, a commit or table row that claims a rule is covered, or "all pass" where tests were skipped, deselected or never collected. Check each against a run.
* **Clock-dependent or too-tidy data:** a date that will slip into the past, a test that needs today to be a weekday, or one that depends on the machine's time zone, a daylight-saving change or a month's length. Or data cleaner than the system really holds: round numbers, ASCII names, no nulls, blanks or duplicates, ids in order, one time zone. A build that breaks next month, or on real data, passes.
* **A schema never checked against the real data:** a fixture, fake response, table definition or schema in the tests, written from memory or from docs. Compare it with what the repository holds of the real thing: the migrations, the real client's parser, a recorded sample. Where nothing in the repository shows the real shape, raise a question naming the sample that would settle it.
* **Production data in a dev environment:** a test, fixture, test configuration or environment file points at a production host, database, bucket or API key. Or it holds real customer or personal data copied from production. Read it; never run it.
