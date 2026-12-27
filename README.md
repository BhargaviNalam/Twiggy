# Twiggy Genie — Food ordering over MCP

Three-part challenge project:
- **Commerce API:** restaurant search, menus, per-user profiles, carts, order preview and tracking.
- **MCP server:** Streamable HTTP tools for search, menu, cart, preview, place and track.
- **Genie web app:** chat-first React interface, restaurant discovery, menu, live cart and order status.

## Run when you have access to a computer
Backend (Python 3.11+):
```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
Frontend (Node 20+):
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open the local URL printed by Vite. API docs: `http://localhost:8000/docs`; MCP endpoint: `http://localhost:8000/mcp`.

## Demo login
Create an account with an email and password of at least six characters. Demo sign-up is open. Do not use a real password.

## Dataset
A deterministic sample catalogue of 120 restaurants and 3,000 dishes is generated on first start. This makes the project runnable without a dataset download. The brief's dataset URL is too small in the screenshots to transcribe reliably, so this project does not pretend that generated records are the official challenge data. Replace `backend/app/seed.py` with the supplied dataset import before final evaluation if the official ZIP is available.

## Phone-only note
You do not need to run this now. Keep the ZIP on your phone. A public GitHub repository and a deployed live URL are separate challenge requirements; a ZIP file alone is not a final submission. When ready, upload the extracted folder to GitHub and use a browser-based cloud IDE/deployment service.

## Security notes
Passwords are PBKDF2-hashed; API sessions use signed bearer tokens; carts and orders are user-scoped. Diet/allergen checks happen on add-to-cart and checkout. Order placement requires a short-lived, one-use confirmation token from the preview endpoint. Delivery is simulated, not a real courier integration.
