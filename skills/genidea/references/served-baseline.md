# Recounting a token saving against the baseline as served

For an idea whose saving is fewer prompt tokens or a shorter context (dropping,
summarising or rewriting earlier turns), counted against a baseline whose prompt
only grows at the end.

Such a baseline is served with prefix caching: the unchanged front of its prompt
is not recomputed, and providers bill it at the cached-input price (about a tenth
of the input price). A prompt the idea rebuilds on every call is new each time.

Recount from the baseline's existing records, with the cache on:
- uncached prompt tokens per call, not total prompt tokens;
- spend, with cached input at the provider's cached-input rate.

If the saving vanishes, the idea cannot claim cost or speed: restate its claim as
accuracy or as a hard context limit, or drop it.
