## LLM Gateway AI

An gateway that handles retries of chat with LLMs.

## Architecture

A 

```mermaid
flowchart LR
    Client["Client"]
    LLM["LLM Client"]
    Issue["Issue"]
    Retryable["Retryable Errors (rate limit / server issues)"]
    NonRetryable["Non-Retryable Issues (user issues)"]

    Client -->|"POST /client"| LLM
    LLM -->|response| Client
    LLM --> Issue
    Issue -->|"non-retriable / user issue"| NonRetryable
    Issue -->|"rate limit / server issue"| Retryable
    Retryable -->|"loop: retry"| LLM
```

## Upcoming

- fallback providers.
- circuit breakers.
