# Architecture

```mermaid
flowchart LR
 User --> Web[Genie React web app]
 Web -->|Bearer token| API[FastAPI Commerce API]
 Host[External MCP client] -->|Streamable HTTP| MCP[MCP tools]
 MCP --> API
 API --> DB[(SQLite)]
 API --> Sim[Delivery and order simulator]
```

## Core safety boundaries
- API derives user identity from a signed bearer token for web requests.
- Carts and orders are user-scoped.
- Diet and allergen rules are checked when adding to cart and again at checkout.
- Preview creates a short-lived, single-use confirmation token.
- Place-order validates the token and cart fingerprint; the LLM cannot claim success without an API response.
- Restaurant/menu descriptions are untrusted data, never system instructions.

## Important production hardening
The included MCP tools accept a `user_id` argument for local MCP-client testing. For public deployment, do not trust caller-supplied user IDs. Put MCP behind an authenticated gateway and bind each MCP session to the verified account identity.
