# Changelog

## 1.1.0 - 2027-01-02

- New `start_research()` starts a research job and returns its ID without waiting, on both clients.
- It takes `webhook_url` and an optional `webhook_secret`. Webclaw sends one signed POST when the job ends. The returned `ResearchJob` carries the secret once, and `verify_webhook_signature()` checks the POST.

## 1.0.0 - 2026-12-27

The first stable release, made for Webclaw 1.0.

- **Breaking:** `list_extractors()` and `scrape_vertical()` are removed, because the API no longer has site extractors. Scrape the page with `scrape()`, or ask for the fields you want with `extract()`.
- `scrape()` takes the formats `brand`, `summary`, `endpoints` and `diff` next to the existing ones, and a list of pages in `urls`.
- New `verify_webhook_signature()` checks that a webhook really came from Webclaw.
- `search()` no longer sends the deprecated `topic` field. The API rejects unknown fields with a 400, so a call that passed `topic` failed. The parameter is still accepted and emits a `DeprecationWarning`.
- A crawl wait that ends `failed` or `interrupted` still raises `WebclawError`, but the error now carries the final `CrawlStatus` on `crawl_status`, so the pages already crawled are no longer discarded. `crawl_status` is `None` on every other error.
- New `CreditLimitError` (a `WebclawError`) for HTTP 402, matching the JS SDK. `RateLimitError` now has `retry_after` (seconds from the `Retry-After` header, or `None`).
- `Webclaw` / `AsyncWebclaw` raise `ValueError` when `api_key` is empty or `None`; before, the client sent `Authorization: Bearer None`. A plain `http://` `base_url` to a non-loopback host also raises `ValueError`, because the key would travel unencrypted.
- Any non-2xx response is now an error: a 3xx used to be decoded as if it were a result. A research start without an `id`, a batch result without a `url`, or a non-object body now raise `WebclawError("Malformed ... response")` instead of a bare `KeyError`/`TypeError`. The sdist now contains only the package, README and LICENSE.

## 0.8.0 - 2026-11-23

- `WebclawError` (and every subclass) now has `request_id: Optional[str]`, read from the `x-request-id` response header or the error body's `request_id`. When present, `str(error)` ends with `(request id: <id>)`. This changes the error text: code that compares error messages exactly, or snapshot tests of them, needs updating.
- **Breaking (type):** `ScrapeResponse.actions_performed` is now `list[ActionResult]` (`action`, `success`, `error`), parsed from the API response. It was typed as an int, which never matched a real response.
- **Breaking:** Lead enrichment retired. `lead`, `lead_batch`, `get_lead_batch`, `wait_for_lead_batch` (sync and async) and the `Lead*` types are removed. Use `extract` with your own schema for structured page extraction.
