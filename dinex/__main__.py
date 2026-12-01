import argparse
from getpass import getpass
import sys
from pydantic import ValidationError
from sqlalchemy import select
from .config import ROOT, init_config, load_config
from .db import add, make_engine, migrate, unit
from .models import PlatformUser
from .schemas import PlatformAccount
from .security import audit, password_hash


def configure_groq():
    from dataclasses import replace
    import os
    import httpx
    from dotenv import set_key
    from . import groq

    key = getpass("Paste your Groq API key (input is hidden): ").strip()
    if key.startswith("AIza"):
        sys.exit(
            "That looks like a Google API key. Create a Groq key at https://console.groq.com/keys."
        )
    if (
        not key
        or not key.isascii()
        or not key.isprintable()
        or any(c.isspace() for c in key)
    ):
        sys.exit("Enter a single Groq API key.")
    cfg = replace(load_config(), groq_key=key)
    print(f"Checking {cfg.groq_model} on Groq with a sample menu question...")
    try:
        groq.interpret(cfg, "Find rice", ["Rice"])
        status = "Groq answered the sample question."
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        if 400 <= code < 500 and code not in {408, 429}:
            sys.exit(
                f"Groq returned HTTP {code}. Check the key and the selected chat model. The previous configuration was kept."
            )
        status = f"Groq returned HTTP {code}. The key has not been verified."
    except groq.PROVIDER_ERRORS:
        status = (
            "The connection check was inconclusive. Local menu search is available."
        )
    set_key(str(ROOT / ".env"), "GROQ_API_KEY", key)
    print(status, "Groq key saved on this computer. Restart DineX.")
    if os.environ.get("GROQ_API_KEY", key).strip() != key:
        print(
            "The GROQ_API_KEY environment variable takes priority. Update or unset it before restarting."
        )


def main():
    parser = argparse.ArgumentParser(prog="python -m dinex")
    parser.add_argument(
        "action",
        choices=["init", "bootstrap", "serve", "demo", "set-groq", "set-gemini"],
    )
    parser.add_argument(
        "--if-empty",
        action="store_true",
        help="Install the demo only in an empty restaurant workspace.",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument(
        "--open-browser",
        action="store_true",
        help="Open DineX once the server is ready.",
    )
    args = parser.parse_args()
    if args.action == "set-gemini":
        sys.exit(
            "DineX AI now uses Groq. Run python -m dinex set-groq with a Groq API key."
        )
    if args.action in {"init", "set-groq"}:
        init_config()
    if args.action == "set-groq":
        configure_groq()
        return
    cfg = load_config()
    if args.action == "serve":
        from .launch import serve

        serve(cfg, args.host, args.port, open_browser=args.open_browser)
        return
    engine = make_engine(cfg.database)
    migrate(engine)
    if args.action == "demo":
        from .demo import install_demo

        print(install_demo(engine, only_if_empty=args.if_empty))
        return
    if args.action == "init":
        print(
            "DineX Universal database ready. Run python -m dinex bootstrap to create the first platform administrator."
        )
        return
    with unit(engine) as db:
        if db.scalar(select(PlatformUser.id).limit(1)):
            print("A platform administrator is already set up. Continuing.")
            return
    name, email = input("Administrator name: "), input("Administrator email: ")
    password = getpass("New password (at least 12 characters): ")
    if getpass("Confirm password: ") != password:
        sys.exit("Passwords did not match.")
    try:
        data = PlatformAccount(name=name, email=email, password=password)
    except ValidationError:
        sys.exit("Check the name, email and password length.")
    with unit(engine, write=True) as db:
        if db.scalar(select(PlatformUser.id).limit(1)):
            print(
                "A platform administrator was created by another process. Continuing."
            )
            return
        u = add(
            db,
            PlatformUser,
            name=data.name,
            email=data.email,
            password_hash=password_hash(data.password),
        )
        audit(db, u, "platform.bootstrap", u.id)
    print("Platform administrator created. Run python -m dinex serve.")


if __name__ == "__main__":
    main()
