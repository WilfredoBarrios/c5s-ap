# Council of Advisors guide

> *Versión en español: [council.es.md](council.es.md)*

The [Council of advisors](../extensions/council-of-advisors.md) is an optional extension (draft 0.2.1), not part of C5S-AP 1.0: one lead advisor coordinates several specialist advisors. This guide is non-normative and only points to its sections; if they disagree, the extension wins.

## When not to use it

- **One team and one project format: use the [Single Advisor guide](single-advisor.md).** That covers most software.
- **The Council is for suites** with several teams, or independent modules with their own rules, connected by ports: what one produces, another takes as input. Split by contracts, not by count ([section 17](../extensions/council-of-advisors.md#17-adoption-from-one-advisor-to-a-council)).
- **Not sure?** Start with one advisor. [Section 16](../extensions/council-of-advisors.md#16-tests) says how to compare both with the same bank of requests; keep the Council only if it clearly wins.

## What still applies

Everything in the [Single Advisor guide](single-advisor.md) applies to each advisor: the analysis, confidentiality, cards verified at build time, errors with a suggestion, `user_terms`, performance, packaging and the contract test. In both modes each advisor is Core or Full: the lead is Full and declares `full+council`; each specialist declares Core and adds `validate`, `try` and `build` for its own sections ([section 3](../extensions/council-of-advisors.md#3-conformance)).

## Steps

1. **The lead and the specialists** ([section 2](../extensions/council-of-advisors.md#2-roles-sources-of-truth-and-trust-boundaries)). Give each specialist one area with its own rules and its own section shape. Start with one executable and `--advisor <id>`. Why: you measure the Council before paying the cost of several processes.
2. **The local registry** ([section 4](../extensions/council-of-advisors.md#4-identity-of-the-advisors-and-local-registry)), written by your installer next to the lead. Why: it is the only list of what the agent may run, and no advisor can add to it.
3. **The directory cards** ([section 5](../extensions/council-of-advisors.md#5-the-directory)). In 0.2.1 a card declares `sections` by name, each with its schema version and hash, `inputs` and `outputs`; the full schema comes from `explain --schema <section>`. Why: the lead's `hello` stays small with many specialists.
4. **Routing** ([section 6](../extensions/council-of-advisors.md#6-routing-dataroute)): the lead's `search` returns `data.route`, and `next` keeps its 1.0 meaning.
5. **The recipe with sections and ports** ([section 7](../extensions/council-of-advisors.md#7-the-council-recipe)). Each specialist receives only its projection ([section 7.4](../extensions/council-of-advisors.md#74-projection)).
6. **The Storehouse** ([section 8](../extensions/council-of-advisors.md#8-the-storehouse)) exists only in the Council; with a single advisor, shared values live in the draft. The lead fills good defaults first and asks the rest in one batch.
7. **The seals** ([section 9.3](../extensions/council-of-advisors.md#93-the-validation-seal)). Check yours against the published examples with [check_examples.py](../extensions/council/README.md). Why: a seal computed differently marks good sections as `stale`.
8. **The four validation levels** ([section 10](../extensions/council-of-advisors.md#10-validation-in-four-levels)), so that what the lead's `validate` accepts, its `build` builds.
9. **Build and publication** ([section 11](../extensions/council-of-advisors.md#11-building-verification-and-publication)), with `status` to tell the agent where the work stands ([section 11.5](../extensions/council-of-advisors.md#115-status)).
10. **The skill points only to the lead.** Specialists are found through the lead's `hello` and run through the registry ([section 4](../extensions/council-of-advisors.md#4-identity-of-the-advisors-and-local-registry)). Why: a skill that lists specialists goes stale and opens a second path to run things.
11. **Check:** the 1.0 contract test on every advisor and the acceptance tests of [section 16](../extensions/council-of-advisors.md#16-tests).
