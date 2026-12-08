"""Fail-closed issuance of one-shot prompt-evidence capture grants."""

from __future__ import annotations

import base64
import binascii
import copy
import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from types import MappingProxyType
from typing import Any, Protocol

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .errors import AuthorityError

REQUEST_SCHEMA = "201miles.capture-grant-issuance-request.v1"
ACTIVATION_SCHEMA = "201miles.provider-consumer-activation.v1"
TRUST_SCHEMA = "201miles.delegation-authority-trust.v1"
PLAN_SCHEMA = "201miles.capture-grant-issuance-plan.v1"
GRANT_SCHEMA = "201miles.prompt-evidence-capture-grant.v1"
RECEIPT_SCHEMA = "201miles.capture-grant-issuance-receipt.v1"
AUTHORITY_SOURCE_DECISION = "D-20260731-004"
ACTION_CODE = "prompt-evidence.capture"
PROVIDER_CODE = "clutch"
CONSUMER_CODE = "prompt-evidence-collector"
PURPOSE_CODES = {
    "prompt-canonicalization",
    "workflow-extraction",
    "skill-extraction",
    "private-forensic-review",
}
SENSITIVITY_CODES = {"private", "restricted"}
RETENTION_CODES = {"session", "local-review", "until-curated", "legal-hold"}
AUTHORITY_SOURCE_CODES = {
    "explicit-user-decision",
    "explicit-capture-policy",
    "delegated-decision-avatar",
}

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_CODE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:/-]{1,127}$")
_REQUEST = re.compile(r"^ir-[0-9a-f]{64}$")
_LOCATOR = re.compile(r"^loc-[0-9a-f]{64}$")
_RECEIPT = re.compile(r"^ar-[0-9a-f]{64}$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_KEY_HANDLE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,127}$")
_FORBIDDEN_KEYS = {
    "body",
    "content",
    "credential",
    "full_text",
    "key_path",
    "passphrase",
    "payload",
    "private" + "_key",
    "prompt",
    "raw",
    "secret",
    "session_text",
    "token",
}


def canonical_bytes(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise AuthorityError("contract is not canonical JSON data") from error


def canonical_sha256(value: object) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _closed(value: object, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise AuthorityError(f"{label} fields do not match the schema")
    _reject_forbidden(value)
    return value


def _reject_forbidden(value: object) -> None:
    stack: list[tuple[object, int]] = [(value, 0)]
    nodes = 0
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > 2048 or depth > 12:
            raise AuthorityError("contract exceeds structure limits")
        if isinstance(item, dict):
            found = _FORBIDDEN_KEYS & set(item)
            if found:
                raise AuthorityError("forbidden sensitive fields: " + ", ".join(sorted(found)))
            stack.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            stack.extend((child, depth + 1) for child in item)


def _utc(value: object, label: str) -> datetime:
    if not isinstance(value, str) or not (value.endswith("Z") or value.endswith("+00:00")):
        raise AuthorityError(f"{label} must be an explicit UTC timestamp")
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise AuthorityError(f"{label} is invalid") from error
    if parsed.utcoffset() != timedelta(0):
        raise AuthorityError(f"{label} must be UTC")
    return parsed.astimezone(UTC)


def utc_text(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() != timedelta(0):
        raise AuthorityError("runtime clock must be explicit UTC")
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def _current_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() != timedelta(0):
        raise AuthorityError("runtime clock must be explicit UTC")
    return value.astimezone(UTC)


def _code(value: object, label: str) -> str:
    if not isinstance(value, str) or not _CODE.fullmatch(value):
        raise AuthorityError(f"invalid {label}")
    return value


def _hash(value: object, label: str) -> str:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise AuthorityError(f"invalid {label}")
    return value


def _opaque_key_id(value: object, label: str) -> str:
    if not isinstance(value, str) or not _KEY_HANDLE.fullmatch(value):
        raise AuthorityError(f"{label} must be opaque and path-free")
    return value


def _decode(value: object, label: str, length: int) -> bytes:
    if not isinstance(value, str):
        raise AuthorityError(f"{label} must be base64 text")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error) as error:
        raise AuthorityError(f"{label} is invalid base64") from error
    if len(decoded) != length:
        raise AuthorityError(f"{label} has an invalid length")
    return decoded


@dataclass(frozen=True, slots=True)
class CaptureIssuanceRequest:
    schema: str
    request_id: str
    system_id: str
    host_id: str
    provider_code: str
    consumer_code: str
    action_code: str
    purpose_code: str
    locator: dict[str, Any]
    capture_policy: dict[str, Any]
    resolver_binding: dict[str, Any]
    authority: dict[str, Any]
    requested_at: str
    not_before: str
    expires_at: str
    one_shot: bool
    max_captures: int

    @classmethod
    def from_dict(cls, value: object) -> CaptureIssuanceRequest:
        root = copy.deepcopy(
            _closed(
                value,
                {
                    "schema",
                    "request_id",
                    "system_id",
                    "host_id",
                    "provider_code",
                    "consumer_code",
                    "action_code",
                    "purpose_code",
                    "locator",
                    "capture_policy",
                    "resolver_binding",
                    "authority",
                    "requested_at",
                    "not_before",
                    "expires_at",
                    "one_shot",
                    "max_captures",
                },
                "issuance request",
            )
        )
        request = cls(**root)
        request.validate()
        return request

    def unsigned_body(self) -> dict[str, Any]:
        value = asdict(self)
        value.pop("request_id")
        return value

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def authorization_binding(self) -> dict[str, str]:
        """Exact request projection that a governance resolver must attest."""
        return {
            "request_id": self.request_id,
            "request_sha256": canonical_sha256(self.to_dict()),
            "locator_content_hash": self.locator["content_hash"],
            "purpose_code": self.purpose_code,
            "capture_policy_sha256": canonical_sha256(self.capture_policy),
            "resolver_binding_sha256": canonical_sha256(self.resolver_binding),
        }

    def validate(self) -> None:
        if self.schema != REQUEST_SCHEMA:
            raise AuthorityError("unsupported issuance-request schema")
        for value, label in ((self.system_id, "system ID"), (self.host_id, "host ID")):
            _code(value, label)
        if (
            self.provider_code != PROVIDER_CODE
            or self.consumer_code != CONSUMER_CODE
            or self.action_code != ACTION_CODE
        ):
            raise AuthorityError("unsupported provider, consumer, or action")
        if not isinstance(self.purpose_code, str) or self.purpose_code not in PURPOSE_CODES:
            raise AuthorityError("unsupported capture purpose")
        if (
            self.one_shot is not True
            or type(self.max_captures) is not int
            or self.max_captures != 1
        ):
            raise AuthorityError("capture request must be strictly one-shot")
        locator = _closed(self.locator, {"schema", "locator_id", "content_hash"}, "locator")
        if locator["schema"] != "201miles.prompt-evidence-locator.v2":
            raise AuthorityError("unsupported locator schema")
        if not isinstance(locator["locator_id"], str) or not _LOCATOR.fullmatch(
            locator["locator_id"]
        ):
            raise AuthorityError("invalid locator ID")
        _hash(locator["content_hash"], "locator content hash")
        policy = _closed(
            self.capture_policy,
            {"sensitivity_code", "retention_code", "promotion_status"},
            "capture policy",
        )
        if policy["sensitivity_code"] not in SENSITIVITY_CODES:
            raise AuthorityError("unsupported sensitivity")
        if policy["retention_code"] not in RETENTION_CODES:
            raise AuthorityError("unsupported retention")
        if policy["promotion_status"] != "not-reviewed":
            raise AuthorityError("issuance cannot authorize promotion")
        resolver = _closed(
            self.resolver_binding,
            {"component_code", "source_pin", "adapter_sha256", "runtime_receipt_sha256"},
            "resolver binding",
        )
        if resolver["component_code"] != PROVIDER_CODE or not _COMMIT.fullmatch(
            resolver["source_pin"]
        ):
            raise AuthorityError("invalid resolver binding")
        _hash(resolver["adapter_sha256"], "resolver adapter hash")
        _hash(resolver["runtime_receipt_sha256"], "runtime receipt hash")
        authority = _closed(
            self.authority,
            {
                "source_code",
                "source_ref_hash",
                "source_content_hash",
                "resolution_receipt_id",
                "resolution_receipt_sha256",
            },
            "authority binding",
        )
        if authority["source_code"] not in AUTHORITY_SOURCE_CODES:
            raise AuthorityError("unsupported authority source")
        _hash(authority["source_ref_hash"], "authority reference hash")
        _hash(authority["source_content_hash"], "authority content hash")
        _hash(authority["resolution_receipt_sha256"], "authority receipt hash")
        if not isinstance(authority["resolution_receipt_id"], str) or not _RECEIPT.fullmatch(
            authority["resolution_receipt_id"]
        ):
            raise AuthorityError("invalid authority resolution receipt ID")
        requested = _utc(self.requested_at, "requested_at")
        not_before = _utc(self.not_before, "not_before")
        expires = _utc(self.expires_at, "expires_at")
        if not requested <= not_before <= expires or expires - requested > timedelta(hours=1):
            raise AuthorityError("issuance window is invalid or exceeds one hour")
        expected = "ir-" + canonical_sha256(self.unsigned_body())
        if self.request_id != expected:
            raise AuthorityError("request ID does not match canonical content")


@dataclass(frozen=True, slots=True)
class ProviderConsumerActivation:
    schema: str
    activation_id: str
    authority_source_decision: str
    system_id: str
    host_id: str
    provider_code: str
    consumer_code: str
    action_code: str
    purpose_codes: list[str]
    sensitivity_codes: list[str]
    retention_codes: list[str]
    capture_authority: dict[str, Any]
    issuer: dict[str, Any]
    issued_at: str
    not_before: str
    expires_at: str
    review_at: str
    signature_algorithm: str
    signature: str

    @classmethod
    def from_dict(cls, value: object) -> ProviderConsumerActivation:
        root = copy.deepcopy(
            _closed(
                value,
                {
                    "schema",
                    "activation_id",
                    "authority_source_decision",
                    "system_id",
                    "host_id",
                    "provider_code",
                    "consumer_code",
                    "action_code",
                    "purpose_codes",
                    "sensitivity_codes",
                    "retention_codes",
                    "capture_authority",
                    "issuer",
                    "issued_at",
                    "not_before",
                    "expires_at",
                    "review_at",
                    "signature_algorithm",
                    "signature",
                },
                "provider-consumer activation",
            )
        )
        activation = cls(**root)
        activation.validate()
        return activation

    def unsigned_body(self) -> dict[str, Any]:
        value = asdict(self)
        value.pop("activation_id")
        value.pop("signature")
        return value

    def signing_bytes(self) -> bytes:
        return canonical_bytes({"activation_id": self.activation_id, "body": self.unsigned_body()})

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def validate(self) -> None:
        if (
            self.schema != ACTIVATION_SCHEMA
            or self.authority_source_decision != AUTHORITY_SOURCE_DECISION
        ):
            raise AuthorityError("unsupported activation schema or authority decision")
        for value, label in ((self.system_id, "system ID"), (self.host_id, "host ID")):
            _code(value, label)
        if (
            self.provider_code != PROVIDER_CODE
            or self.consumer_code != CONSUMER_CODE
            or self.action_code != ACTION_CODE
        ):
            raise AuthorityError("unsupported activation route")
        _bounded_subset(self.purpose_codes, PURPOSE_CODES, "purposes")
        _bounded_subset(self.sensitivity_codes, SENSITIVITY_CODES, "sensitivities")
        _bounded_subset(self.retention_codes, RETENTION_CODES, "retentions")
        capture = _closed(
            self.capture_authority,
            {"key_id", "key_fingerprint"},
            "capture authority",
        )
        _opaque_key_id(capture["key_id"], "capture key ID")
        _hash(capture["key_fingerprint"], "capture key fingerprint")
        issuer = _closed(self.issuer, {"id", "key_id", "key_fingerprint"}, "activation issuer")
        _code(issuer["id"], "issuer ID")
        _opaque_key_id(issuer["key_id"], "issuer key ID")
        _hash(issuer["key_fingerprint"], "issuer key fingerprint")
        if issuer["key_fingerprint"] == capture["key_fingerprint"]:
            raise AuthorityError("activation and capture authorities must use distinct keys")
        issued = _utc(self.issued_at, "issued_at")
        not_before = _utc(self.not_before, "not_before")
        expires = _utc(self.expires_at, "expires_at")
        review = _utc(self.review_at, "review_at")
        if not issued <= not_before <= review <= expires:
            raise AuthorityError("activation time bounds are invalid")
        if expires - issued > timedelta(days=31):
            raise AuthorityError("activation lifetime exceeds 31 days")
        if self.signature_algorithm != "ed25519":
            raise AuthorityError("unsupported activation signature algorithm")
        _decode(self.signature, "activation signature", 64)
        expected = "pa-" + canonical_sha256(self.unsigned_body())
        if self.activation_id != expected:
            raise AuthorityError("activation ID does not match canonical content")


def _bounded_subset(values: object, allowed: set[str], label: str) -> None:
    if (
        not isinstance(values, list)
        or not values
        or len(values) > 16
        or any(not isinstance(value, str) for value in values)
        or len(set(values)) != len(values)
        or any(value not in allowed for value in values)
    ):
        raise AuthorityError(f"invalid activation {label}")


@dataclass(frozen=True, slots=True)
class TrustedActivationKey:
    issuer_id: str
    key_id: str
    public_key: bytes
    fingerprint: str
    system_id: str
    host_id: str
    not_before: datetime
    expires_at: datetime
    active: bool


class TrustStore:
    def __init__(self, keys: Mapping[tuple[str, str], TrustedActivationKey]):
        if not 1 <= len(keys) <= 64:
            raise AuthorityError("one to 64 trusted activation keys are required")
        validated: dict[tuple[str, str], TrustedActivationKey] = {}
        for identity, key in keys.items():
            if not isinstance(identity, tuple) or len(identity) != 2:
                raise AuthorityError("trusted activation-key identity is invalid")
            if not isinstance(key, TrustedActivationKey):
                raise AuthorityError("trusted activation-key value is invalid")
            expected_identity = (
                _code(key.issuer_id, "issuer ID"),
                _opaque_key_id(key.key_id, "trusted key ID"),
            )
            if identity != expected_identity:
                raise AuthorityError("trusted activation-key identity mismatch")
            if len(key.public_key) != 32:
                raise AuthorityError("trusted activation public key has an invalid length")
            if key.fingerprint != hashlib.sha256(key.public_key).hexdigest():
                raise AuthorityError("trusted activation-key fingerprint mismatch")
            _code(key.system_id, "trusted system ID")
            _code(key.host_id, "trusted host ID")
            not_before = _current_utc(key.not_before)
            expires_at = _current_utc(key.expires_at)
            if not_before > expires_at or not isinstance(key.active, bool):
                raise AuthorityError("trusted activation-key lifecycle is invalid")
            validated[identity] = key
        self._keys = validated

    @classmethod
    def from_dict(cls, value: object) -> TrustStore:
        root = _closed(value, {"schema", "keys"}, "activation trust store")
        if root["schema"] != TRUST_SCHEMA or not isinstance(root["keys"], list):
            raise AuthorityError("unsupported activation trust store")
        keys: dict[tuple[str, str], TrustedActivationKey] = {}
        for raw in root["keys"]:
            item = _closed(
                raw,
                {
                    "issuer_id",
                    "key_id",
                    "algorithm",
                    "public_key",
                    "key_fingerprint",
                    "role",
                    "system_id",
                    "host_id",
                    "not_before",
                    "expires_at",
                    "active",
                },
                "trusted activation key",
            )
            if item["algorithm"] != "ed25519" or item["role"] != "activation-authority":
                raise AuthorityError("trusted key has an unsupported algorithm or role")
            public_key = _decode(item["public_key"], "trusted public key", 32)
            fingerprint = hashlib.sha256(public_key).hexdigest()
            if item["key_fingerprint"] != fingerprint:
                raise AuthorityError("trusted public key fingerprint mismatch")
            identity = (
                _code(item["issuer_id"], "issuer ID"),
                _opaque_key_id(item["key_id"], "trusted key ID"),
            )
            if identity in keys:
                raise AuthorityError("duplicate trusted activation key")
            keys[identity] = TrustedActivationKey(
                issuer_id=identity[0],
                key_id=identity[1],
                public_key=public_key,
                fingerprint=fingerprint,
                system_id=_code(item["system_id"], "trusted system ID"),
                host_id=_code(item["host_id"], "trusted host ID"),
                not_before=_utc(item["not_before"], "trusted key not_before"),
                expires_at=_utc(item["expires_at"], "trusted key expires_at"),
                active=item["active"] is True,
            )
        if not keys or len(keys) > 64:
            raise AuthorityError("one to 64 trusted activation keys are required")
        return cls(keys)

    def verify(self, activation: ProviderConsumerActivation, now: datetime) -> None:
        identity = (activation.issuer["id"], activation.issuer["key_id"])
        try:
            key = self._keys[identity]
        except KeyError as error:
            raise AuthorityError("activation issuer is not trusted") from error
        current = _current_utc(now)
        if (
            not key.active
            or key.fingerprint != activation.issuer["key_fingerprint"]
            or key.system_id != activation.system_id
            or key.host_id != activation.host_id
            or not key.not_before <= current <= key.expires_at
        ):
            raise AuthorityError("activation issuer trust is inactive or mis-scoped")
        activation_fingerprints = {item.fingerprint for item in self._keys.values()}
        if activation.capture_authority["key_fingerprint"] in activation_fingerprints:
            raise AuthorityError("capture key overlaps a trusted activation authority")
        try:
            Ed25519PublicKey.from_public_bytes(key.public_key).verify(
                _decode(activation.signature, "activation signature", 64),
                activation.signing_bytes(),
            )
        except InvalidSignature as error:
            raise AuthorityError("activation signature verification failed") from error


@dataclass(frozen=True, slots=True)
class KeyDescriptor:
    handle: str
    key_id: str
    role: str
    algorithm: str
    public_key: bytes
    fingerprint: str
    active: bool

    def validate(self) -> None:
        if not isinstance(self.handle, str) or not _KEY_HANDLE.fullmatch(self.handle):
            raise AuthorityError("key handle must be opaque and path-free")
        _opaque_key_id(self.key_id, "key ID")
        if (
            self.role != "capture-authority"
            or self.algorithm != "ed25519"
            or self.active is not True
        ):
            raise AuthorityError("key descriptor is inactive or has the wrong role")
        if (
            len(self.public_key) != 32
            or hashlib.sha256(self.public_key).hexdigest() != self.fingerprint
        ):
            raise AuthorityError("key descriptor fingerprint mismatch")


class KeyCustody(Protocol):
    """A signing boundary that never returns non-public signing material."""

    def describe(self, handle: str) -> KeyDescriptor: ...

    def sign(self, handle: str, message: bytes) -> bytes: ...


@dataclass(frozen=True, slots=True)
class VerifiedAuthority:
    source_code: str
    source_ref_hash: str
    source_content_hash: str
    resolution_receipt_id: str
    resolution_receipt_sha256: str
    request_id: str
    request_sha256: str
    locator_content_hash: str
    purpose_code: str
    capture_policy_sha256: str
    resolver_binding_sha256: str
    system_id: str
    host_id: str
    action_code: str
    authorizes_action: bool
    expires_at: datetime

    def validate(self, *, now: datetime) -> None:
        if self.source_code not in AUTHORITY_SOURCE_CODES:
            raise AuthorityError("verified authority source is unsupported")
        _hash(self.source_ref_hash, "verified authority reference hash")
        _hash(self.source_content_hash, "verified authority content hash")
        _hash(self.resolution_receipt_sha256, "verified authority receipt hash")
        if not isinstance(self.request_id, str) or not _REQUEST.fullmatch(self.request_id):
            raise AuthorityError("verified authority request ID is invalid")
        _hash(self.request_sha256, "verified authority request hash")
        _hash(self.locator_content_hash, "verified authority locator hash")
        if self.purpose_code not in PURPOSE_CODES:
            raise AuthorityError("verified authority purpose is unsupported")
        _hash(self.capture_policy_sha256, "verified authority capture-policy hash")
        _hash(self.resolver_binding_sha256, "verified authority resolver-binding hash")
        if not _RECEIPT.fullmatch(self.resolution_receipt_id):
            raise AuthorityError("verified authority receipt ID is invalid")
        _code(self.system_id, "verified authority system ID")
        _code(self.host_id, "verified authority host ID")
        if self.action_code != ACTION_CODE or self.authorizes_action is not True:
            raise AuthorityError("authority resolution does not authorize capture")
        if _current_utc(now) > _current_utc(self.expires_at):
            raise AuthorityError("authority resolution is expired")

    def binding(self) -> dict[str, str]:
        return {
            "source_code": self.source_code,
            "source_ref_hash": self.source_ref_hash,
            "source_content_hash": self.source_content_hash,
            "resolution_receipt_id": self.resolution_receipt_id,
            "resolution_receipt_sha256": self.resolution_receipt_sha256,
        }

    def request_binding(self) -> dict[str, str]:
        return {
            "request_id": self.request_id,
            "request_sha256": self.request_sha256,
            "locator_content_hash": self.locator_content_hash,
            "purpose_code": self.purpose_code,
            "capture_policy_sha256": self.capture_policy_sha256,
            "resolver_binding_sha256": self.resolver_binding_sha256,
        }


class AuthorityResolver(Protocol):
    """Verifies a canonical decision/policy/avatar resolution before signing."""

    def verify(
        self,
        binding: Mapping[str, Any],
        *,
        request_binding: Mapping[str, Any],
        system_id: str,
        host_id: str,
        action_code: str,
        now: datetime,
    ) -> VerifiedAuthority: ...


@dataclass(frozen=True, slots=True)
class IssuedCaptureGrant:
    grant: dict[str, Any]
    receipt: dict[str, Any]


def _ensure_current(
    request: CaptureIssuanceRequest,
    activation: ProviderConsumerActivation,
    trust_store: TrustStore,
    now: datetime,
) -> None:
    request.validate()
    activation.validate()
    current = _current_utc(now)
    trust_store.verify(activation, current)
    if (
        not _utc(activation.not_before, "not_before")
        <= current
        <= _utc(activation.expires_at, "expires_at")
    ):
        raise AuthorityError("provider-consumer activation is not current")
    if current > _utc(activation.review_at, "review_at"):
        raise AuthorityError("provider-consumer activation review is overdue")
    requested = _utc(request.requested_at, "request requested_at")
    not_before = _utc(request.not_before, "request not_before")
    expires = _utc(request.expires_at, "request expires_at")
    if not requested <= current <= not_before <= expires:
        raise AuthorityError("issuance request is outside its signing window")
    exact = (
        request.system_id == activation.system_id
        and request.host_id == activation.host_id
        and request.provider_code == activation.provider_code
        and request.consumer_code == activation.consumer_code
        and request.action_code == activation.action_code
    )
    scoped = (
        request.purpose_code in activation.purpose_codes
        and request.capture_policy["sensitivity_code"] in activation.sensitivity_codes
        and request.capture_policy["retention_code"] in activation.retention_codes
    )
    if not exact or not scoped:
        raise AuthorityError("issuance request is outside the active provider-consumer scope")


def build_issuance_plan(
    request: CaptureIssuanceRequest,
    activation: ProviderConsumerActivation,
    trust_store: TrustStore,
    *,
    now: datetime,
) -> dict[str, Any]:
    _ensure_current(request, activation, trust_store, now)
    body = {
        "schema": PLAN_SCHEMA,
        "request_id": request.request_id,
        "request_sha256": canonical_sha256(request.to_dict()),
        "activation_id": activation.activation_id,
        "activation_sha256": canonical_sha256(activation.to_dict()),
        "system_id": request.system_id,
        "host_id": request.host_id,
        "provider_code": request.provider_code,
        "consumer_code": request.consumer_code,
        "action_code": request.action_code,
        "purpose_code": request.purpose_code,
        "capture_key_id": activation.capture_authority["key_id"],
        "capture_key_fingerprint": activation.capture_authority["key_fingerprint"],
        "one_shot": True,
        "max_captures": 1,
        "capture_active": False,
    }
    return {"plan_id": "ip-" + canonical_sha256(body), **body}


def issue_capture_grant(
    request: CaptureIssuanceRequest,
    activation: ProviderConsumerActivation,
    trust_store: TrustStore,
    custody: KeyCustody,
    authority_resolver: AuthorityResolver,
    *,
    key_handle: str,
    now: datetime,
) -> IssuedCaptureGrant:
    _opaque_key_id(key_handle, "key handle")
    request_snapshot = CaptureIssuanceRequest.from_dict(request.to_dict())
    activation_snapshot = ProviderConsumerActivation.from_dict(activation.to_dict())
    plan = build_issuance_plan(request_snapshot, activation_snapshot, trust_store, now=now)
    authority_snapshot = MappingProxyType(dict(request_snapshot.authority))
    request_binding_snapshot = MappingProxyType(request_snapshot.authorization_binding())
    verified_authority = authority_resolver.verify(
        authority_snapshot,
        request_binding=request_binding_snapshot,
        system_id=request_snapshot.system_id,
        host_id=request_snapshot.host_id,
        action_code=request_snapshot.action_code,
        now=now,
    )
    if not isinstance(verified_authority, VerifiedAuthority):
        raise AuthorityError("authority resolver returned an invalid result")
    verified_authority.validate(now=now)
    if (
        verified_authority.binding() != dict(authority_snapshot)
        or verified_authority.request_binding() != dict(request_binding_snapshot)
        or verified_authority.system_id != request_snapshot.system_id
        or verified_authority.host_id != request_snapshot.host_id
    ):
        raise AuthorityError("authority resolution does not match the exact issuance request")
    if _utc(request_snapshot.expires_at, "request expires_at") > _current_utc(
        verified_authority.expires_at
    ):
        raise AuthorityError("capture grant would outlive its authority resolution")
    descriptor = custody.describe(key_handle)
    descriptor.validate()
    if descriptor.handle != key_handle:
        raise AuthorityError("custody descriptor handle does not match requested handle")
    expected = activation_snapshot.capture_authority
    if (
        descriptor.key_id != expected["key_id"]
        or descriptor.fingerprint != expected["key_fingerprint"]
    ):
        raise AuthorityError("custody key does not match the signed activation")
    unsigned_grant = {
        "schema": GRANT_SCHEMA,
        "action_code": request_snapshot.action_code,
        "provider_code": request_snapshot.provider_code,
        "purpose_code": request_snapshot.purpose_code,
        "locator": request_snapshot.locator,
        "capture_policy": request_snapshot.capture_policy,
        "resolver_binding": request_snapshot.resolver_binding,
        "authority": {
            **verified_authority.binding(),
            "issuer_key_fingerprint": descriptor.fingerprint,
        },
        "issued_at": request_snapshot.requested_at,
        "not_before": request_snapshot.not_before,
        "expires_at": request_snapshot.expires_at,
        "one_shot": True,
        "max_captures": 1,
        "nonce": hashlib.sha256(
            f"201miles:capture-request-nonce:v1:{request_snapshot.request_id}".encode("ascii")
        ).hexdigest()[:32],
        "signature_algorithm": "ed25519",
    }
    grant_id = "cg-" + canonical_sha256(unsigned_grant)
    signing_bytes = canonical_bytes({"grant_id": grant_id, "body": unsigned_grant})
    signature = custody.sign(key_handle, signing_bytes)
    if not isinstance(signature, bytes) or len(signature) != 64:
        raise AuthorityError("custody returned an invalid Ed25519 signature")
    _verify_custody_signature(descriptor, signature, signing_bytes, "capture grant")
    grant = {
        "grant_id": grant_id,
        **unsigned_grant,
        "signature": base64.b64encode(signature).decode("ascii"),
    }
    grant_sha = canonical_sha256(grant)
    receipt_body = {
        "schema": RECEIPT_SCHEMA,
        "plan_id": plan["plan_id"],
        "request_id": request_snapshot.request_id,
        "request_sha256": plan["request_sha256"],
        "activation_id": activation_snapshot.activation_id,
        "activation_sha256": plan["activation_sha256"],
        "grant_id": grant_id,
        "grant_sha256": grant_sha,
        "system_id": request_snapshot.system_id,
        "host_id": request_snapshot.host_id,
        "provider_code": request_snapshot.provider_code,
        "consumer_code": request_snapshot.consumer_code,
        "action_code": request_snapshot.action_code,
        "purpose_code": request_snapshot.purpose_code,
        "capture_key_fingerprint": descriptor.fingerprint,
        "signature_algorithm": "ed25519",
        "issued_at": request_snapshot.requested_at,
        "expires_at": request_snapshot.expires_at,
        "capture_active": False,
    }
    receipt_id = "irx-" + canonical_sha256(receipt_body)
    receipt_message = canonical_bytes({"receipt_id": receipt_id, "body": receipt_body})
    receipt_signature = custody.sign(key_handle, receipt_message)
    if not isinstance(receipt_signature, bytes) or len(receipt_signature) != 64:
        raise AuthorityError("custody returned an invalid receipt signature")
    _verify_custody_signature(
        descriptor,
        receipt_signature,
        receipt_message,
        "issuance receipt",
    )
    receipt = {
        "receipt_id": receipt_id,
        **receipt_body,
        "signature": base64.b64encode(receipt_signature).decode("ascii"),
    }
    return IssuedCaptureGrant(grant=grant, receipt=receipt)


def _verify_custody_signature(
    descriptor: KeyDescriptor,
    signature: bytes,
    message: bytes,
    label: str,
) -> None:
    try:
        Ed25519PublicKey.from_public_bytes(descriptor.public_key).verify(signature, message)
    except (InvalidSignature, ValueError) as error:
        raise AuthorityError(f"custody returned an unverifiable {label} signature") from error


__all__ = [
    "ACTIVATION_SCHEMA",
    "AUTHORITY_SOURCE_DECISION",
    "AuthorityError",
    "AuthorityResolver",
    "CaptureIssuanceRequest",
    "IssuedCaptureGrant",
    "KeyCustody",
    "KeyDescriptor",
    "ProviderConsumerActivation",
    "TrustStore",
    "VerifiedAuthority",
    "build_issuance_plan",
    "canonical_bytes",
    "canonical_sha256",
    "issue_capture_grant",
]
