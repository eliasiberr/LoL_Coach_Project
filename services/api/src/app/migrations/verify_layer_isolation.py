import argparse
import json
from collections.abc import Sequence

from app.migrations.layer_isolation import LayerIsolationError, verify_layer_isolation


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify that layer migrations do not expose future production schema objects."
    )
    parser.add_argument("--through", default="L5", help="Last layer boundary to verify.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    args = parser.parse_args(argv)

    try:
        results = verify_layer_isolation(through=args.through)
    except LayerIsolationError as exc:
        payload = exc.result.as_dict()
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(
                f"Layer isolation failed for {exc.result.target_layer}: "
                f"forbidden={exc.result.forbidden_schema_objects}, "
                f"unexpected={exc.result.unexpected_schema_objects}"
            )
        return 1

    checked_layers = tuple(result.target_layer for result in results)
    payload = {"through": args.through, "ok": True, "checked_layers": checked_layers}
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"Layer isolation passed through {args.through}: {', '.join(checked_layers)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
