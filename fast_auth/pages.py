from html import escape

from fast_auth.config import FastAuthConfig


def login_page(config: FastAuthConfig) -> str:
    return page_shell(
        title="Sign in",
        heading="Sign in",
        body=email_password_form(
            mode="login",
            action=f"{config.base_path}/sign-in/email",
            alternate_href="/signup",
            alternate_text="Need an account? Sign up",
            enabled=config.email_and_password.enabled,
            success_message="Signed in. Redirecting...",
        ),
    )


def signup_page(config: FastAuthConfig) -> str:
    return page_shell(
        title="Sign up",
        heading="Create account",
        body=email_password_form(
            mode="signup",
            action=f"{config.base_path}/sign-up/email",
            alternate_href="/login",
            alternate_text="Already have an account? Sign in",
            enabled=config.email_and_password.enabled,
            success_message="Account created. Redirecting to sign in...",
        ),
    )


def page_shell(title: str, heading: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system,
        BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #111827;
      background: #f9fafb;
    }}
    body {{
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
    }}
    main {{
      width: min(100% - 32px, 380px);
      background: #ffffff;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
      padding: 28px;
      box-shadow: 0 12px 30px rgba(17, 24, 39, 0.08);
    }}
    h1 {{
      margin: 0 0 20px;
      font-size: 24px;
      line-height: 1.2;
    }}
    form {{
      display: grid;
      gap: 14px;
    }}
    label {{
      display: grid;
      gap: 6px;
      font-size: 14px;
      font-weight: 600;
    }}
    input {{
      border: 1px solid #d1d5db;
      border-radius: 6px;
      padding: 10px 12px;
      font: inherit;
    }}
    button {{
      border: 0;
      border-radius: 6px;
      padding: 10px 12px;
      font: inherit;
      font-weight: 700;
      color: #ffffff;
      background: #111827;
      cursor: pointer;
    }}
    a {{
      color: #2563eb;
      text-decoration: none;
    }}
    .alternate {{
      margin: 16px 0 0;
      font-size: 14px;
    }}
    .message {{
      min-height: 20px;
      margin: 12px 0 0;
      font-size: 14px;
    }}
    .error {{
      color: #b91c1c;
    }}
    .success {{
      color: #047857;
    }}
  </style>
</head>
<body>
  <main>
    <h1>{escape(heading)}</h1>
    {body}
  </main>
</body>
</html>"""


def email_password_form(
    mode: str,
    action: str,
    alternate_href: str,
    alternate_text: str,
    enabled: bool,
    success_message: str,
) -> str:
    if not enabled:
        return '<p class="message">Email and password auth is not enabled.</p>'

    button_text = "Sign in" if mode == "login" else "Create account"
    password_autocomplete = "current-password" if mode == "login" else "new-password"
    loading_text = "Signing in..." if mode == "login" else "Creating account..."

    return f"""
    <form
      data-action="{escape(action)}"
      data-mode="{escape(mode)}"
      data-loading="{escape(loading_text)}"
      data-success="{escape(success_message)}"
    >
      {name_field(mode)}
      <label>
        Email
        <input name="email" type="email" autocomplete="email" required>
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autocomplete="{password_autocomplete}"
          required
        >
      </label>
      <button type="submit">{escape(button_text)}</button>
    </form>
    <p class="message" id="message"></p>
    <p class="alternate">
      <a href="{escape(alternate_href)}">{escape(alternate_text)}</a>
    </p>
    <script>
      const form = document.querySelector("form");
      const message = document.querySelector("#message");
      const button = form.querySelector("button");
      const params = new URLSearchParams(window.location.search);
      if (params.get("created") === "1") {{
        message.className = "message success";
        message.textContent = "Account created. Sign in to continue.";
      }}
      form.addEventListener("submit", async (event) => {{
        event.preventDefault();
        message.className = "message";
        message.textContent = "";
        button.disabled = true;
        const defaultButtonText = button.textContent;
        button.textContent = form.dataset.loading;
        try {{
          const response = await fetch(form.dataset.action, {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{
            email: form.email.value,
            password: form.password.value,
            ...(form.name ? {{ name: form.name.value }} : {{}}),
          }}),
          }});
          const data = await response.json();
          if (!response.ok) {{
            message.className = "message error";
            message.textContent = data.detail || "Something went wrong.";
            return;
          }}
          message.className = "message success";
          message.textContent = form.dataset.success;
          if (form.dataset.mode === "login") {{
            window.location.assign(params.get("next") || "/");
            return;
          }}
          window.location.assign(params.get("next") || "/");
        }} catch (error) {{
          message.className = "message error";
          message.textContent = "Unable to reach the auth server.";
        }} finally {{
          button.disabled = false;
          button.textContent = defaultButtonText;
        }}
      }});
    </script>"""


def name_field(mode: str) -> str:
    if mode != "signup":
        return ""

    return """
      <label>
        Name
        <input name="name" type="text" autocomplete="name" required>
      </label>"""
