from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping, Sequence
from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
from typing import Any, Literal, Protocol, cast

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

RESPONSES_API_CONTRACT_VERSION = "responses-api-text-format-v1"
CASSETTE_SCHEMA_VERSION = "openai-cassette-v1"

OpenAIPurpose = Literal["observation", "synthesis", "evaluator", "chat_answer"]
CassetteMode = Literal["replay", "record"]

_FORBIDDEN_KEY_NAMES = {
    "api_key",
    "authorization",
    "bearer",
    "chat_secret",
    "private_url",
    "access_token",
    "refresh_token",
    "riot_api_key",
    "secret",
    "signed_url",
    "supabase_service_role_key",
}

_FORBIDDEN_VALUE_PATTERNS = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]+", re.IGNORECASE),
    re.compile(r"\bRGAPI-[A-Za-z0-9-]+", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"https?://[^\s\"']*(?:X-Amz-Signature|X-Amz-Credential|Signature=)[^\s\"']*"),
)


class OpenAIContractError(ValueError):
    def __init__(self, error_code: str, reason: str) -> None:
        super().__init__(reason)
        self.error_code = error_code
        self.reason = reason


class ResponsesCreateClient(Protocol):
    def create(self, **request: Any) -> Any: ...


class OpenAIClient(Protocol):
    @property
    def responses(self) -> ResponsesCreateClient: ...


def _canonical_json(payload: Mapping[str, Any] | Sequence[Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def compute_input_digest(
    *,
    input_schema_version: str,
    responses_input: Sequence[Mapping[str, Any]],
) -> str:
    return sha256(
        _canonical_json(
            {
                "input_schema_version": input_schema_version,
                "responses_input": list(responses_input),
            }
        ).encode("utf-8")
    ).hexdigest()


def _assert_non_empty_version(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{field_name} must be a non-empty version string")
    return normalized


def _walk_payload(payload: object, path: str = "$") -> list[tuple[str, object]]:
    nodes: list[tuple[str, object]] = [(path, payload)]
    if isinstance(payload, Mapping):
        mapping_payload = cast(Mapping[object, object], payload)
        for key, value in mapping_payload.items():
            nodes.extend(_walk_payload(value, f"{path}.{key}"))
        return nodes
    if isinstance(payload, list | tuple):
        sequence_payload = cast(Sequence[object], payload)
        for index, value in enumerate(sequence_payload):
            nodes.extend(_walk_payload(value, f"{path}[{index}]"))
        return nodes
    return nodes


def assert_openai_payload_redacted(payload: Mapping[str, Any]) -> None:
    for path, value in _walk_payload(payload):
        key_name = path.rsplit(".", maxsplit=1)[-1].lower()
        if key_name in _FORBIDDEN_KEY_NAMES and value not in (None, "", [], {}):
            raise OpenAIContractError(
                "openai_cassette_redaction_failed",
                f"{path} contains a forbidden secret-bearing key",
            )

        if isinstance(value, str):
            for pattern in _FORBIDDEN_VALUE_PATTERNS:
                if pattern.search(value):
                    raise OpenAIContractError(
                        "openai_cassette_redaction_failed",
                        f"{path} contains an unredacted secret or signed URL",
                    )


class StructuredOutputSchema(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    name: str
    schema_version: str
    json_schema: dict[str, Any] = Field(alias="schema")
    strict: bool = True

    @field_validator("name", "schema_version")
    @classmethod
    def _require_version_text(cls, value: str, info: Any) -> str:
        return _assert_non_empty_version(value, info.field_name)

    @field_validator("json_schema")
    @classmethod
    def _require_object_schema(cls, value: dict[str, Any]) -> dict[str, Any]:
        if value.get("type") != "object":
            raise ValueError("structured outputs require a root object JSON Schema")
        if "properties" not in value or "required" not in value:
            raise ValueError("structured output schema must declare properties and required")
        return value

    def as_responses_text_format(self) -> dict[str, Any]:
        return {
            "type": "json_schema",
            "name": self.name,
            "schema": self.json_schema,
            "strict": self.strict,
        }


class OpenAICostMetadata(BaseModel):
    model_config = ConfigDict(frozen=True)

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    estimated_cost_usd: str

    @field_validator("estimated_cost_usd")
    @classmethod
    def _require_cost_text(cls, value: str) -> str:
        return _assert_non_empty_version(value, "estimated_cost_usd")


class ModelAttemptArtifactEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: Literal["openai"] = "openai"
    purpose: OpenAIPurpose
    model_version: str
    prompt_version: str
    generator_version: str
    responses_api_contract_version: str
    cassette_schema_version: str
    input_schema_version: str
    input_digest: str
    output_schema_version: str
    output_digest: str
    raw_attempt_artifact_ref: str
    cost_metadata: OpenAICostMetadata
    quality_gate_result_ids: tuple[str, ...]
    redaction_status: Literal["redacted", "non_content_operational"] = "redacted"
    contains_user_content: bool = False
    contains_vod_frames: bool = False
    contains_chat: bool = False

    @field_validator(
        "model_version",
        "prompt_version",
        "generator_version",
        "responses_api_contract_version",
        "cassette_schema_version",
        "input_schema_version",
        "input_digest",
        "output_schema_version",
        "output_digest",
        "raw_attempt_artifact_ref",
    )
    @classmethod
    def _require_text(cls, value: str, info: Any) -> str:
        return _assert_non_empty_version(value, info.field_name)

    def as_db_payload(self, *, tenant_id: str, user_id: str, job_id: str) -> dict[str, Any]:
        return {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "job_id": job_id,
            "purpose": self.purpose,
            "provider": self.provider,
            "model": self.model_version,
            "prompt_version": self.prompt_version,
            "input_digest": self.input_digest,
            "output_schema_version": self.output_schema_version,
            "output_digest": self.output_digest,
            "cost_json": self.cost_metadata.model_dump(),
            "raw_output_storage_object_id": self.raw_attempt_artifact_ref,
            "redacted_output_json": {
                "responses_api_contract_version": self.responses_api_contract_version,
                "cassette_schema_version": self.cassette_schema_version,
                "generator_version": self.generator_version,
                "quality_gate_result_ids": list(self.quality_gate_result_ids),
                "redaction_status": self.redaction_status,
            },
            "contains_user_content": self.contains_user_content,
            "contains_vod_frames": self.contains_vod_frames,
            "contains_chat": self.contains_chat,
        }


class OpenAIProviderResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    response_id: str
    status: str
    structured_output: dict[str, Any]
    attempt_artifact: ModelAttemptArtifactEnvelope
    raw_response_metadata: dict[str, Any]


class OpenAIResponsesEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: Literal["openai"] = "openai"
    purpose: OpenAIPurpose
    model_version: str
    prompt_version: str
    generator_version: str
    input_schema_version: str
    responses_input: tuple[dict[str, Any], ...]
    structured_output_schema: StructuredOutputSchema
    quality_gate_result_ids: tuple[str, ...]
    responses_api_contract_version: str = RESPONSES_API_CONTRACT_VERSION
    cassette_schema_version: str = CASSETTE_SCHEMA_VERSION
    input_digest: str | None = None

    @field_validator(
        "model_version",
        "prompt_version",
        "generator_version",
        "input_schema_version",
        "responses_api_contract_version",
        "cassette_schema_version",
    )
    @classmethod
    def _require_text(cls, value: str, info: Any) -> str:
        return _assert_non_empty_version(value, info.field_name)

    @field_validator("responses_input")
    @classmethod
    def _require_responses_input(
        cls, value: tuple[dict[str, Any], ...]
    ) -> tuple[dict[str, Any], ...]:
        if not value:
            raise ValueError("responses_input must include at least one Responses API message")
        assert_openai_payload_redacted({"responses_input": list(value)})
        return value

    def model_post_init(self, __context: Any) -> None:
        expected_digest = compute_input_digest(
            input_schema_version=self.input_schema_version,
            responses_input=self.responses_input,
        )
        if self.input_digest is None:
            object.__setattr__(self, "input_digest", expected_digest)
            return
        if not compare_digest(self.input_digest, expected_digest):
            raise OpenAIContractError(
                "openai_input_digest_mismatch",
                "input_digest must match the canonical Responses API input payload",
            )

    def as_responses_api_request(self) -> dict[str, Any]:
        return {
            "model": self.model_version,
            "input": list(self.responses_input),
            "text": {
                "format": self.structured_output_schema.as_responses_text_format(),
            },
            "metadata": {
                "provider": self.provider,
                "purpose": self.purpose,
                "prompt_version": self.prompt_version,
                "generator_version": self.generator_version,
                "input_schema_version": self.input_schema_version,
                "input_digest": self.input_digest,
                "responses_api_contract_version": self.responses_api_contract_version,
                "cassette_schema_version": self.cassette_schema_version,
                # OpenAI Responses metadata values must be strings; join the gate
                # ids rather than sending an array (which the API rejects with 400).
                "quality_gate_result_ids": ",".join(self.quality_gate_result_ids),
            },
        }

    def build_attempt_artifact(
        self,
        *,
        structured_output: Mapping[str, Any],
        cost_metadata: OpenAICostMetadata,
        raw_attempt_artifact_ref: str,
    ) -> ModelAttemptArtifactEnvelope:
        output_digest = sha256(_canonical_json(dict(structured_output)).encode("utf-8")).hexdigest()
        return ModelAttemptArtifactEnvelope(
            purpose=self.purpose,
            model_version=self.model_version,
            prompt_version=self.prompt_version,
            generator_version=self.generator_version,
            responses_api_contract_version=self.responses_api_contract_version,
            cassette_schema_version=self.cassette_schema_version,
            input_schema_version=self.input_schema_version,
            input_digest=self.input_digest or "",
            output_schema_version=self.structured_output_schema.schema_version,
            output_digest=output_digest,
            raw_attempt_artifact_ref=raw_attempt_artifact_ref,
            cost_metadata=cost_metadata,
            quality_gate_result_ids=self.quality_gate_result_ids,
        )


class AiProvider(Protocol):
    def create_response(
        self,
        envelope: OpenAIResponsesEnvelope,
        *,
        raw_attempt_artifact_ref: str | None = None,
    ) -> OpenAIProviderResponse: ...


class OpenAICassette(BaseModel):
    model_config = ConfigDict(frozen=True)

    cassette_schema_version: str
    responses_api_contract_version: str
    prompt_version: str
    model_version: str
    generator_version: str
    input_schema_version: str
    input_digest: str
    output_schema_version: str
    request: dict[str, Any]
    structured_output: dict[str, Any]
    cost_metadata: OpenAICostMetadata
    raw_attempt_artifact_ref: str
    quality_gate_result_ids: tuple[str, ...]
    latency_ms: int = Field(ge=0)

    @field_validator(
        "cassette_schema_version",
        "responses_api_contract_version",
        "prompt_version",
        "model_version",
        "generator_version",
        "input_schema_version",
        "input_digest",
        "output_schema_version",
        "raw_attempt_artifact_ref",
    )
    @classmethod
    def _require_text(cls, value: str, info: Any) -> str:
        return _assert_non_empty_version(value, info.field_name)

    @classmethod
    def from_file(cls, cassette_path: Path) -> OpenAICassette:
        try:
            raw_payload = json.loads(cassette_path.read_text(encoding="utf-8"))
            assert_openai_payload_redacted(raw_payload)
            return cls.model_validate(raw_payload)
        except (OSError, json.JSONDecodeError, ValidationError) as exc:
            raise OpenAIContractError(
                "openai_cassette_invalid",
                f"{cassette_path} is not a valid redacted OpenAI cassette",
            ) from exc

    def assert_matches(self, envelope: OpenAIResponsesEnvelope) -> None:
        expected = {
            "cassette_schema_version": envelope.cassette_schema_version,
            "responses_api_contract_version": envelope.responses_api_contract_version,
            "prompt_version": envelope.prompt_version,
            "model_version": envelope.model_version,
            "generator_version": envelope.generator_version,
            "input_schema_version": envelope.input_schema_version,
            "input_digest": envelope.input_digest,
            "output_schema_version": envelope.structured_output_schema.schema_version,
            "quality_gate_result_ids": envelope.quality_gate_result_ids,
        }
        actual = {
            "cassette_schema_version": self.cassette_schema_version,
            "responses_api_contract_version": self.responses_api_contract_version,
            "prompt_version": self.prompt_version,
            "model_version": self.model_version,
            "generator_version": self.generator_version,
            "input_schema_version": self.input_schema_version,
            "input_digest": self.input_digest,
            "output_schema_version": self.output_schema_version,
            "quality_gate_result_ids": self.quality_gate_result_ids,
        }
        if actual != expected:
            raise OpenAIContractError(
                "openai_cassette_stale_version",
                "cassette metadata does not match the requested prompt/model/generator contract",
            )
        if self.request != envelope.as_responses_api_request():
            raise OpenAIContractError(
                "openai_cassette_request_mismatch",
                "cassette request payload does not match the deterministic Responses envelope",
            )

    def build_attempt_artifact(
        self, envelope: OpenAIResponsesEnvelope
    ) -> ModelAttemptArtifactEnvelope:
        self.assert_matches(envelope)
        return envelope.build_attempt_artifact(
            structured_output=self.structured_output,
            cost_metadata=self.cost_metadata,
            raw_attempt_artifact_ref=self.raw_attempt_artifact_ref,
        )


def _safe_key_part(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def cassette_path_for_envelope(cassette_dir: Path, envelope: OpenAIResponsesEnvelope) -> Path:
    filename = "__".join(
        (
            _safe_key_part(envelope.prompt_version),
            _safe_key_part(envelope.model_version),
            _safe_key_part(envelope.generator_version),
            _safe_key_part(envelope.input_schema_version),
            envelope.input_digest or "",
        )
    )
    return cassette_dir / f"{filename}.json"


def resolve_cassette_mode(*, rewrite_cassettes: bool = False) -> CassetteMode:
    raw_mode = os.environ.get("AI_CASSETTE_MODE", "replay").strip().lower()
    if raw_mode not in {"replay", "record"}:
        raise OpenAIContractError(
            "openai_cassette_mode_invalid",
            "AI_CASSETTE_MODE must be either replay or record",
        )
    if raw_mode == "record" and not rewrite_cassettes:
        raise OpenAIContractError(
            "openai_cassette_record_requires_rewrite_flag",
            "record mode is an explicit maintainer action and requires --rewrite-cassettes",
        )
    return raw_mode  # type: ignore[return-value]


def _get_response_field(payload: object, field_name: str) -> object | None:
    if isinstance(payload, Mapping):
        mapping_payload = cast(Mapping[str, object], payload)
        return mapping_payload.get(field_name)
    return getattr(payload, field_name, None)


def _coerce_int(value: object | None) -> int:
    if isinstance(value, int):
        return max(value, 0)
    if isinstance(value, float):
        return max(int(value), 0)
    return 0


def _response_text_from_output(response: object) -> str | None:
    output_text = _get_response_field(response, "output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text

    output = _get_response_field(response, "output")
    if not isinstance(output, Sequence) or isinstance(output, str | bytes):
        return None

    for item in cast(Sequence[object], output):
        content = _get_response_field(item, "content")
        if not isinstance(content, Sequence) or isinstance(content, str | bytes):
            continue
        for content_item in cast(Sequence[object], content):
            text = _get_response_field(content_item, "text")
            if isinstance(text, str) and text.strip():
                return text
    return None


def _structured_output_from_response(response: object) -> dict[str, Any]:
    output_parsed = _get_response_field(response, "output_parsed")
    if isinstance(output_parsed, Mapping):
        return dict(cast(Mapping[str, object], output_parsed))

    response_text = _response_text_from_output(response)
    if response_text is None:
        raise OpenAIContractError(
            "openai_response_missing_structured_output",
            "OpenAI Responses result did not include structured output text",
        )
    try:
        parsed = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise OpenAIContractError(
            "openai_response_invalid_structured_output",
            "OpenAI Responses structured output was not valid JSON",
        ) from exc
    if not isinstance(parsed, Mapping):
        raise OpenAIContractError(
            "openai_response_invalid_structured_output",
            "OpenAI Responses structured output must be a JSON object",
        )
    return dict(cast(Mapping[str, object], parsed))


def _cost_metadata_from_response(response: object) -> OpenAICostMetadata:
    usage = _get_response_field(response, "usage")
    input_tokens = _coerce_int(_get_response_field(usage, "input_tokens"))
    output_tokens = _coerce_int(_get_response_field(usage, "output_tokens"))
    total_tokens = _coerce_int(_get_response_field(usage, "total_tokens"))
    if total_tokens < 1:
        total_tokens = input_tokens + output_tokens
    return OpenAICostMetadata(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        estimated_cost_usd="unknown",
    )


def _response_metadata(response: object) -> dict[str, Any]:
    return {
        "response_id": str(_get_response_field(response, "id") or ""),
        "status": str(_get_response_field(response, "status") or "unknown"),
        "model": str(_get_response_field(response, "model") or ""),
    }


def _raw_attempt_ref_from_response(
    *,
    envelope: OpenAIResponsesEnvelope,
    response_metadata: Mapping[str, Any],
) -> str:
    response_id = str(response_metadata.get("response_id") or "").strip()
    if response_id:
        return f"openai://responses/{_safe_key_part(response_id)}"
    return f"openai://responses/input-digest/{envelope.input_digest}"


class OpenAIResponsesProvider:
    def __init__(self, *, client: OpenAIClient | None = None, api_key: str | None = None) -> None:
        self._client = client if client is not None else self._build_default_client(api_key=api_key)

    @staticmethod
    def _build_default_client(*, api_key: str | None = None) -> OpenAIClient:
        resolved_api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not resolved_api_key:
            raise OpenAIContractError(
                "openai_api_key_missing",
                "OPENAI_API_KEY is required for real OpenAI Responses execution",
            )
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise OpenAIContractError(
                "openai_sdk_missing",
                "The openai Python package is required for real Responses execution",
            ) from exc
        # Tier-1 accounts rate-limit hard (30k TPM); the SDK retries 429/5xx
        # with exponential backoff so a burst does not silently downgrade a
        # deep review to the deterministic fallback.
        return cast(OpenAIClient, OpenAI(api_key=resolved_api_key, max_retries=4))

    def create_response(
        self,
        envelope: OpenAIResponsesEnvelope,
        *,
        raw_attempt_artifact_ref: str | None = None,
    ) -> OpenAIProviderResponse:
        request = envelope.as_responses_api_request()
        response = self._client.responses.create(**request)
        structured_output = _structured_output_from_response(response)
        assert_openai_payload_redacted({"structured_output": structured_output})
        metadata = _response_metadata(response)
        attempt_artifact = envelope.build_attempt_artifact(
            structured_output=structured_output,
            cost_metadata=_cost_metadata_from_response(response),
            raw_attempt_artifact_ref=raw_attempt_artifact_ref
            or _raw_attempt_ref_from_response(envelope=envelope, response_metadata=metadata),
        )
        return OpenAIProviderResponse(
            response_id=metadata["response_id"],
            status=metadata["status"],
            structured_output=structured_output,
            attempt_artifact=attempt_artifact,
            raw_response_metadata=metadata,
        )


class OpenAICassetteReplayProvider:
    def __init__(self, *, cassette_dir: Path, rewrite_cassettes: bool = False) -> None:
        self._cassette_dir = cassette_dir
        self._rewrite_cassettes = rewrite_cassettes

    def create_response(
        self,
        envelope: OpenAIResponsesEnvelope,
        *,
        raw_attempt_artifact_ref: str | None = None,
    ) -> OpenAIProviderResponse:
        cassette = replay_openai_cassette(
            self._cassette_dir,
            envelope,
            rewrite_cassettes=self._rewrite_cassettes,
        )
        attempt_artifact = cassette.build_attempt_artifact(envelope)
        if raw_attempt_artifact_ref is not None:
            attempt_artifact = envelope.build_attempt_artifact(
                structured_output=cassette.structured_output,
                cost_metadata=cassette.cost_metadata,
                raw_attempt_artifact_ref=raw_attempt_artifact_ref,
            )
        return OpenAIProviderResponse(
            response_id=f"cassette:{envelope.input_digest}",
            status="completed",
            structured_output=cassette.structured_output,
            attempt_artifact=attempt_artifact,
            raw_response_metadata={
                "response_id": f"cassette:{envelope.input_digest}",
                "status": "completed",
                "model": cassette.model_version,
                "latency_ms": cassette.latency_ms,
                "source": "cassette_replay",
            },
        )


def replay_openai_cassette(
    cassette_dir: Path,
    envelope: OpenAIResponsesEnvelope,
    *,
    rewrite_cassettes: bool = False,
) -> OpenAICassette:
    mode = resolve_cassette_mode(rewrite_cassettes=rewrite_cassettes)
    if mode != "replay":
        raise OpenAIContractError(
            "openai_cassette_record_not_implemented",
            "record mode is intentionally outside the deterministic replay test harness",
        )

    cassette_path = cassette_path_for_envelope(cassette_dir, envelope)
    if not cassette_path.exists():
        raise OpenAIContractError(
            "openai_cassette_missing",
            "cassette replay is fail-closed when a versioned OpenAI cassette is missing",
        )

    cassette = OpenAICassette.from_file(cassette_path)
    cassette.assert_matches(envelope)
    return cassette
