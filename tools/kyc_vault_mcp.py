"""KYC Vault: a small MCP server that needs OAuth sign-in (Streamable HTTP).

Used in the workshop to show how an OAuth-protected MCP server is allowlisted and
authenticated in Antigravity. Sign-in is a local demo page: no real accounts, no secrets.
Needs: pip install -r requirements-dev.txt
Run from the repo root:  python tools/kyc_vault_mcp.py
MCP endpoint: http://127.0.0.1:8003/mcp   (OAuth discovery: /.well-known/oauth-protected-resource/mcp)
"""
import html, secrets, sys, time, pathlib
from urllib.parse import parse_qs

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from fastmcp import FastMCP
from fastmcp.server.auth.providers.in_memory import InMemoryOAuthProvider
from fastmcp.server.auth.auth import ClientRegistrationOptions
from fastmcp.server.dependencies import get_access_token
from mcp.server.auth.provider import AuthorizationCode, construct_redirect_uri
from starlette.responses import HTMLResponse, RedirectResponse
from lending.applications import get_application

BASE_URL = "http://127.0.0.1:8003"
SCOPE = "kyc:read"


class DemoSignIn(InMemoryOAuthProvider):
    """In-memory OAuth server whose authorize step shows a sign-in page first."""

    def __init__(self):
        super().__init__(
            base_url=BASE_URL,
            client_registration_options=ClientRegistrationOptions(
                enabled=True, valid_scopes=[SCOPE], default_scopes=[SCOPE]),
            required_scopes=[SCOPE],
        )
        self.pending, self.user_by_code, self.user_by_token = {}, {}, {}

    async def authorize(self, client, params):
        txn = secrets.token_urlsafe(16)
        self.pending[txn] = (client, params)
        return f"{BASE_URL}/login?txn={txn}"

    def approve(self, txn: str, user: str) -> str:
        client, params = self.pending.pop(txn)
        code = secrets.token_urlsafe(24)
        self.auth_codes[code] = AuthorizationCode(
            code=code, client_id=client.client_id, redirect_uri=params.redirect_uri,
            redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
            scopes=params.scopes or [SCOPE], expires_at=time.time() + 300,
            code_challenge=params.code_challenge)
        self.user_by_code[code] = user
        return construct_redirect_uri(str(params.redirect_uri), code=code, state=params.state)

    async def exchange_authorization_code(self, client, authorization_code):
        token = await super().exchange_authorization_code(client, authorization_code)
        user = self.user_by_code.pop(authorization_code.code, "unknown")
        self.user_by_token[token.access_token] = self.user_by_token[token.refresh_token] = user
        return token

    async def exchange_refresh_token(self, client, refresh_token, scopes):
        token = await super().exchange_refresh_token(client, refresh_token, scopes)
        user = self.user_by_token.get(refresh_token.token, "unknown")
        self.user_by_token[token.access_token] = self.user_by_token[token.refresh_token] = user
        return token


auth = DemoSignIn()
mcp = FastMCP(name="kyc-vault", auth=auth)

LOGIN_PAGE = """<!doctype html><title>LOS sign-in</title>
<body style="font-family:system-ui;max-width:360px;margin:96px auto">
<h2>Loan Origination Service</h2><p>Sign in to let your agent read KYC status.</p>
<form method="post"><input type="hidden" name="txn" value="{txn}">
<label>User <input name="user" value="loan.officer@demo.local" style="width:100%"></label>
<p style="color:#555;font-size:13px">Demo only: any name works, no password.</p>
<button type="submit">Sign in and allow kyc:read</button></form></body>"""


@mcp.custom_route("/login", methods=["GET", "POST"])
async def login(request):
    if request.method == "GET":
        txn = request.query_params.get("txn", "")
        if txn not in auth.pending:
            return HTMLResponse("Sign-in link expired. Start again from your agent.", status_code=400)
        return HTMLResponse(LOGIN_PAGE.format(txn=html.escape(txn)))
    form = parse_qs((await request.body()).decode())
    txn, user = form.get("txn", [""])[0], form.get("user", ["loan.officer@demo.local"])[0]
    if txn not in auth.pending:
        return HTMLResponse("Sign-in link expired. Start again from your agent.", status_code=400)
    return RedirectResponse(auth.approve(txn, user.strip() or "loan.officer@demo.local"), status_code=302)


@mcp.tool
def whoami() -> dict:
    """Show who the agent is signed in as, and with which scopes."""
    token = get_access_token()
    return {"user": auth.user_by_token.get(token.token, "unknown"), "scopes": token.scopes}


@mcp.tool
def get_kyc_status(application_id: str) -> dict:
    """KYC status for one loan application. Identifiers are always masked."""
    app = get_application(application_id)
    if app is None:
        return {"error": f"application {application_id} not found"}
    keys = ("application_id", "applicant", "status", "pan", "emirates_id")
    return {k: app[k] for k in keys if k in app}


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8003)
