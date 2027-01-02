# A paper on preprints.org or mdpi.com

These sites can answer 403 to `curl`, a headless browser and fetch tools alike. Go straight to `curl https://r.jina.ai/https://www.preprints.org/manuscript/<id>/v<N>` for the full text as markdown. It can drop a whole section, so check the section numbers; `-H "X-Return-Format: html"` returns the raw HTML, where the missing one is found by its `id="secN-..."`.

Title, authors, version dates and the journal DOI are at `https://api.crossref.org/works/10.20944/preprints<id>.v<N>`.

The PDF path is a 404 there, and Europe PMC and OpenAlex have only the abstract. Say in the answer that the web version was read, not the PDF.
