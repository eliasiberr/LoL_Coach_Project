import argparse
import json
import os
from collections.abc import Sequence

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import SQLAlchemyError

from app.migrations.layer_isolation import LayerIsolationError, assert_layer_isolation
from app.migrations.upgrade_to_layer import upgrade_to_layer

DATABASE_URL_ENV_KEYS = ("SUPABASE_DB_DIRECT_URL", "DATABASE_URL")

PUBLIC_TABLES_QUERY = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
ORDER BY table_name
"""


def database_url_from_environment() -> str:
    for env_key in DATABASE_URL_ENV_KEYS:
        database_url = os.environ.get(env_key)
        if database_url:
            return database_url
    env_keys = " or ".join(DATABASE_URL_ENV_KEYS)
    raise RuntimeError(f"set {env_keys} before running layer isolation verification")


def observed_public_schema_tables_from_connection(connection: Connection) -> tuple[str, ...]:
    table_names = connection.execute(text(PUBLIC_TABLES_QUERY)).scalars().all()
    return tuple(str(table_name) for table_name in table_names)


def observed_public_schema_tables(database_url: str) -> tuple[str, ...]:
    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            return observed_public_schema_tables_from_connection(connection)
    finally:
        engine.dispose()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify that layer migrations do not expose future production schema objects."
    )
    parser.add_argument("--through", default="L5", help="Last layer boundary to verify.")
    parser.add_argument(
        "--database-url",
        default=None,
        help="Database URL to introspect. Defaults to SUPABASE_DB_DIRECT_URL or DATABASE_URL.",
    )
    parser.add_argument(
        "--skip-upgrade",
        action="store_true",
        help="Skip applying Alembic migrations before introspecting the public schema.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    args = parser.parse_args(argv)

    try:
        database_url = args.database_url or database_url_from_environment()
        if not args.skip_upgrade:
            upgrade_to_layer(args.through)
        observed_schema_objects = observed_public_schema_tables(database_url)
        result = assert_layer_isolation(observed_schema_objects, args.through)
    except LayerIsolationError as exc:
        payload = exc.result.as_dict()
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(
                f"Layer isolation failed for {exc.result.target_layer}: "
                f"missing={exc.result.missing_schema_objects}, "
                f"forbidden={exc.result.forbidden_schema_objects}, "
                f"unexpected={exc.result.unexpected_schema_objects}"
            )
        return 1
    except (RuntimeError, SQLAlchemyError, ValueError) as exc:
        payload = {"through": args.through, "ok": False, "error": str(exc)}
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(f"Layer isolation could not run for {args.through}: {exc}")
        return 1

    payload = {
        "through": args.through,
        "ok": True,
        "checked_layers": (result.target_layer,),
        "observed_schema_objects": result.observed_schema_objects,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        observed_count = len(result.observed_schema_objects)
        print(f"Layer isolation passed for {args.through}: {observed_count} tables")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
