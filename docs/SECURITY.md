
# QueryMind AI — Security Architecture

## Defence in depth

QueryMind AI treats AI-generated SQL as untrusted input.

Security controls include:

- Pydantic request validation.
- Configurable query rate and concurrency limits.
- Structured LLM responses.
- SQLGlot AST allowlist validation.
- Restricted SELECT query structures.
- Approved retail table allowlist.
- Separate retail and knowledge database roles.
- Read-only database transactions.
- PostgreSQL statement and lock timeouts.
- Maximum result row limits.
- Sanitized provider error logging.
- Environment-based secret management.

## Public demo protection

The optional query guard limits admitted queries to
30 per rolling hour and two concurrent executions
per backend process.

Enable using QUERY_GUARD_ENABLED=true.

These controls reduce abuse but are not a complete
distributed rate-limiting or authentication system.

## Known limitations

- No user authentication or tenant isolation.
- Only synthetic retail data is supported publicly.
- In-memory request budgets reset on process restart.
- Multiple workers maintain independent budgets.
- SQL validation cannot guarantee semantic correctness.
- SQL validation cannot detect every expensive query.
- Prompt injection cannot be eliminated solely through
  LLM instructions.
- A query can consume multiple AI provider requests.
- HTTP request-body limits require additional
  application or infrastructure controls.

## Future improvements

- User authentication and authorization.
- Tenant-isolated database access.
- Distributed rate limiting.
- Provider budget monitoring.
- Request size limits at the infrastructure layer.
- Expanded adversarial security evaluation.
- Security audit before handling confidential data.
