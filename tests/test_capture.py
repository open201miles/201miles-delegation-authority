from __future__ import annotations

import base64
import copy
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from miles201_delegation_authority.capture import (
    ACTIVATION_SCHEMA,
    AUTHORITY_SOURCE_DECISION,
    REQUEST_SCHEMA,
    TRUST_SCHEMA,
    AuthorityError,
    AuthorityResolver,
    CaptureIssuanceRequest,
    KeyDescriptor,
    ProviderConsumerActivation,
    TrustedActivationKey,
    TrustStore,
    VerifiedAuthority,
    build_issuance_plan,
    canonical_bytes,
    canonical_sha256,
    issue_capture_grant,
)
from miles201_delegation_authority.cli import main as cli_main


def _public(private: Ed25519PrivateKey) -> bytes:
    return private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


class MemoryCustody:
    def __init__(self, handle: str, key_id: str, private: Ed25519PrivateKey):
        self.handle = handle
        self.key_id = key_id
        self.private = private
        self.public = _public(private)

    def describe(self, handle: str) -> KeyDescriptor:
        if handle != self.handle:
            raise AuthorityError("unknown test key")
        return KeyDescriptor(
            handle=handle,
            key_id=self.key_id,
            role="capture-authority",
            algorithm="ed25519",
            public_key=self.public,
            fingerprint=hashlib.sha256(self.public).hexdigest(),
            active=True,
        )

    def sign(self, handle: str, message: bytes) -> bytes:
        if handle != self.handle:
            raise AuthorityError("unknown test key")
        return self.private.sign(message)


class MemoryAuthorityResolver(AuthorityResolver):
    def __init__(
        self,
        request: CaptureIssuanceRequest,
        *,
        now: datetime,
        expires_at: datetime | None = None,
    ):
        self.request = request
        self.expected = request.authority
        self.now = now
        self.expires_at = expires_at or now.replace(minute=30)

    def verify(self, binding, *, request_binding, system_id, host_id, action_code, now):
        assert dict(binding) == self.expected
        return VerifiedAuthority(
            **self.expected,
            **self.request.authorization_binding(),
            system_id=system_id,
            host_id=host_id,
            action_code=action_code,
            authorizes_action=True,
            expires_at=self.expires_at,
        )


class BadSigner(MemoryCustody):
    def sign(self, handle: str, message: bytes) -> bytes:
        return b"X" * 64


@pytest.fixture()
def context():
    now = datetime(2026, 8, 5, 2, 0, tzinfo=UTC)
    issuer_private = Ed25519PrivateKey.generate()
    capture_private = Ed25519PrivateKey.generate()
    issuer_public = _public(issuer_private)
    capture_public = _public(capture_private)
    issuer_fingerprint = hashlib.sha256(issuer_public).hexdigest()
    capture_fingerprint = hashlib.sha256(capture_public).hexdigest()

    activation_body = {
        "schema": ACTIVATION_SCHEMA,
        "authority_source_decision": AUTHORITY_SOURCE_DECISION,
        "system_id": "201miles-dev-system",
        "host_id": "host-alpha",
        "provider_code": "clutch",
        "consumer_code": "prompt-evidence-collector",
        "action_code": "prompt-evidence.capture",
        "purpose_codes": ["workflow-extraction", "prompt-canonicalization"],
        "sensitivity_codes": ["private"],
        "retention_codes": ["local-review"],
        "capture_authority": {
            "key_id": "capture-2026-08",
            "key_fingerprint": capture_fingerprint,
        },
        "issuer": {
            "id": "local-operator",
            "key_id": "activation-2026-08",
            "key_fingerprint": issuer_fingerprint,
        },
        "issued_at": "2026-08-05T01:00:00Z",
        "not_before": "2026-08-05T01:00:00Z",
        "expires_at": "2026-08-20T01:00:00Z",
        "review_at": "2026-08-10T01:00:00Z",
        "signature_algorithm": "ed25519",
    }
    activation_id = "pa-" + canonical_sha256(activation_body)
    activation = {
        "activation_id": activation_id,
        **activation_body,
        "signature": base64.b64encode(
            issuer_private.sign(
                canonical_bytes({"activation_id": activation_id, "body": activation_body})
            )
        ).decode("ascii"),
    }
    trust = {
        "schema": TRUST_SCHEMA,
        "keys": [
            {
                "issuer_id": "local-operator",
                "key_id": "activation-2026-08",
                "algorithm": "ed25519",
                "public_key": base64.b64encode(issuer_public).decode("ascii"),
                "key_fingerprint": issuer_fingerprint,
                "role": "activation-authority",
                "system_id": "201miles-dev-system",
                "host_id": "host-alpha",
                "not_before": "2026-08-01T00:00:00Z",
                "expires_at": "2026-08-31T00:00:00Z",
                "active": True,
            }
        ],
    }
    request_body = {
        "schema": REQUEST_SCHEMA,
        "system_id": "201miles-dev-system",
        "host_id": "host-alpha",
        "provider_code": "clutch",
        "consumer_code": "prompt-evidence-collector",
        "action_code": "prompt-evidence.capture",
        "purpose_code": "workflow-extraction",
        "locator": {
            "schema": "201miles.prompt-evidence-locator.v2",
            "locator_id": "loc-" + "1" * 64,
            "content_hash": "2" * 64,
        },
        "capture_policy": {
            "sensitivity_code": "private",
            "retention_code": "local-review",
            "promotion_status": "not-reviewed",
        },
        "resolver_binding": {
            "component_code": "clutch",
            "source_pin": "3" * 40,
            "adapter_sha256": "4" * 64,
            "runtime_receipt_sha256": "5" * 64,
        },
        "authority": {
            "source_code": "explicit-user-decision",
            "source_ref_hash": "6" * 64,
            "source_content_hash": "7" * 64,
            "resolution_receipt_id": "ar-" + "8" * 64,
            "resolution_receipt_sha256": "9" * 64,
        },
        "requested_at": "2026-08-05T01:55:00Z",
        "not_before": "2026-08-05T02:01:00Z",
        "expires_at": "2026-08-05T02:30:00Z",
        "one_shot": True,
        "max_captures": 1,
    }
    request = {"request_id": "ir-" + canonical_sha256(request_body), **request_body}
    return {
        "now": now,
        "request": request,
        "activation": activation,
        "trust": trust,
        "capture_private": capture_private,
        "capture_public": capture_public,
    }


def _objects(context):
    return (
        CaptureIssuanceRequest.from_dict(context["request"]),
        ProviderConsumerActivation.from_dict(context["activation"]),
        TrustStore.from_dict(context["trust"]),
    )


def test_build_plan_is_content_bound_path_free_and_non_activating(context):
    request, activation, trust = _objects(context)
    plan = build_issuance_plan(request, activation, trust, now=context["now"])
    assert plan["plan_id"].startswith("ip-")
    assert plan["capture_active"] is False
    assert plan["provider_code"] == "clutch"
    assert plan["consumer_code"] == "prompt-evidence-collector"
    assert "path" not in str(plan).lower()


def test_issue_produces_existing_grant_shape_and_cloud_safe_receipt(context):
    request, activation, trust = _objects(context)
    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    issued = issue_capture_grant(
        request,
        activation,
        trust,
        custody,
        MemoryAuthorityResolver(request, now=context["now"]),
        key_handle="capture.key",
        now=context["now"],
    )
    assert issued.grant["schema"] == "201miles.prompt-evidence-capture-grant.v1"
    assert issued.grant["one_shot"] is True
    assert issued.receipt["capture_active"] is False
    assert issued.receipt["consumer_code"] == "prompt-evidence-collector"
    forbidden = {"prompt", "raw", "private" + "_key", "key_path"}
    assert not (forbidden & set(issued.receipt))
    signature = base64.b64decode(issued.grant["signature"], validate=True)
    unsigned = dict(issued.grant)
    unsigned.pop("grant_id")
    unsigned.pop("signature")
    context["capture_private"].public_key().verify(
        signature,
        canonical_bytes({"grant_id": issued.grant["grant_id"], "body": unsigned}),
    )


def test_unsupported_consumer_fails_during_request_validation(context):
    changed = copy.deepcopy(context["request"])
    changed["consumer_code"] = "some-other-consumer"
    body = dict(changed)
    body.pop("request_id")
    changed["request_id"] = "ir-" + canonical_sha256(body)
    with pytest.raises(AuthorityError, match="provider, consumer, or action"):
        CaptureIssuanceRequest.from_dict(changed)


def test_purpose_outside_signed_activation_fails_at_plan_gate(context):
    changed = copy.deepcopy(context["request"])
    changed["purpose_code"] = "private-forensic-review"
    body = dict(changed)
    body.pop("request_id")
    changed["request_id"] = "ir-" + canonical_sha256(body)
    request = CaptureIssuanceRequest.from_dict(changed)
    activation = ProviderConsumerActivation.from_dict(context["activation"])
    trust = TrustStore.from_dict(context["trust"])
    with pytest.raises(AuthorityError, match="outside the active"):
        build_issuance_plan(request, activation, trust, now=context["now"])


def test_activation_host_tamper_fails_signature_or_trust(context):
    changed = copy.deepcopy(context["activation"])
    changed["host_id"] = "host-beta"
    body = dict(changed)
    body.pop("activation_id")
    body.pop("signature")
    changed["activation_id"] = "pa-" + canonical_sha256(body)
    activation = ProviderConsumerActivation.from_dict(changed)
    request = CaptureIssuanceRequest.from_dict(context["request"])
    trust = TrustStore.from_dict(context["trust"])
    with pytest.raises(AuthorityError, match="inactive or mis-scoped"):
        build_issuance_plan(request, activation, trust, now=context["now"])


def test_wrong_custody_key_fails_before_signing(context):
    request, activation, trust = _objects(context)
    wrong = MemoryCustody("wrong.key", "capture-2026-08", Ed25519PrivateKey.generate())
    with pytest.raises(AuthorityError, match="does not match"):
        issue_capture_grant(
            request,
            activation,
            trust,
            wrong,
            MemoryAuthorityResolver(request, now=context["now"]),
            key_handle="wrong.key",
            now=context["now"],
        )


def test_overdue_review_fails_closed(context):
    request, activation, trust = _objects(context)
    with pytest.raises(AuthorityError, match="review is overdue"):
        build_issuance_plan(
            request,
            activation,
            trust,
            now=datetime(2026, 8, 11, tzinfo=UTC),
        )


def test_sensitive_field_is_rejected(context):
    changed = copy.deepcopy(context["request"])
    changed["private" + "_key"] = "not-allowed"
    with pytest.raises(AuthorityError, match="fields do not match"):
        CaptureIssuanceRequest.from_dict(changed)


def test_request_longer_than_one_hour_is_rejected(context):
    changed = copy.deepcopy(context["request"])
    changed["expires_at"] = "2026-08-05T03:30:00Z"
    body = dict(changed)
    body.pop("request_id")
    changed["request_id"] = "ir-" + canonical_sha256(body)
    with pytest.raises(AuthorityError, match="exceeds one hour"):
        CaptureIssuanceRequest.from_dict(changed)


def test_request_cannot_be_signed_after_not_before(context):
    request, activation, trust = _objects(context)
    with pytest.raises(AuthorityError, match="outside its signing window"):
        build_issuance_plan(
            request,
            activation,
            trust,
            now=datetime(2026, 8, 5, 2, 2, tzinfo=UTC),
        )


def test_naive_runtime_clock_is_rejected(context):
    request, activation, trust = _objects(context)
    with pytest.raises(AuthorityError, match="explicit UTC"):
        build_issuance_plan(
            request,
            activation,
            trust,
            now=datetime(2026, 8, 5, 2, 0),
        )


def test_all_machine_readable_schemas_are_valid_json():
    schema_root = Path(__file__).parents[1] / "schemas"
    documents = [
        json.loads(path.read_text(encoding="utf-8")) for path in schema_root.glob("*.json")
    ]
    assert len(documents) == 3
    assert all(document["$schema"].endswith("2020-12/schema") for document in documents)


def test_repeated_issuance_is_idempotent_for_same_request(context):
    request, activation, trust = _objects(context)
    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    resolver = MemoryAuthorityResolver(request, now=context["now"])
    first = issue_capture_grant(
        request,
        activation,
        trust,
        custody,
        resolver,
        key_handle="capture.key",
        now=context["now"],
    )
    second = issue_capture_grant(
        request,
        activation,
        trust,
        custody,
        resolver,
        key_handle="capture.key",
        now=context["now"].replace(second=30),
    )
    assert first == second


def test_bad_custody_signature_is_rejected_before_return(context):
    request, activation, trust = _objects(context)
    custody = BadSigner("capture.key", "capture-2026-08", context["capture_private"])
    with pytest.raises(AuthorityError, match="unverifiable capture grant"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MemoryAuthorityResolver(request, now=context["now"]),
            key_handle="capture.key",
            now=context["now"],
        )


def test_path_shaped_key_handle_is_rejected(context):
    request, activation, trust = _objects(context)
    custody = MemoryCustody(
        "C:/vault/keys/capture.key",
        "capture-2026-08",
        context["capture_private"],
    )
    with pytest.raises(AuthorityError, match="opaque and path-free"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MemoryAuthorityResolver(request, now=context["now"]),
            key_handle="C:/vault/keys/capture.key",
            now=context["now"],
        )


def test_path_shaped_key_handle_is_rejected_before_custody_call(context):
    request, activation, trust = _objects(context)

    class TrackingCustody(MemoryCustody):
        calls: list[str]

        def __init__(self):
            super().__init__(
                "C:/vault/keys/capture.key",
                "capture-2026-08",
                context["capture_private"],
            )
            self.calls = []

        def describe(self, handle: str) -> KeyDescriptor:
            self.calls.append("describe")
            return super().describe(handle)

        def sign(self, handle: str, message: bytes) -> bytes:
            self.calls.append("sign")
            return super().sign(handle, message)

    custody = TrackingCustody()
    with pytest.raises(AuthorityError, match="opaque and path-free"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MemoryAuthorityResolver(request, now=context["now"]),
            key_handle="C:/vault/keys/capture.key",
            now=context["now"],
        )
    assert custody.calls == []


def test_custody_descriptor_handle_must_match_requested_handle(context):
    request, activation, trust = _objects(context)

    class AliasingCustody(MemoryCustody):
        def describe(self, handle: str) -> KeyDescriptor:
            descriptor = super().describe(handle)
            return KeyDescriptor(
                handle="other.key",
                key_id=descriptor.key_id,
                role=descriptor.role,
                algorithm=descriptor.algorithm,
                public_key=descriptor.public_key,
                fingerprint=descriptor.fingerprint,
                active=descriptor.active,
            )

    custody = AliasingCustody(
        "capture.key",
        "capture-2026-08",
        context["capture_private"],
    )
    with pytest.raises(AuthorityError, match="handle does not match"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MemoryAuthorityResolver(request, now=context["now"]),
            key_handle="capture.key",
            now=context["now"],
        )


def test_activation_and_capture_key_must_be_distinct(context):
    changed = copy.deepcopy(context["activation"])
    changed["issuer"]["key_fingerprint"] = changed["capture_authority"]["key_fingerprint"]
    body = dict(changed)
    body.pop("activation_id")
    body.pop("signature")
    changed["activation_id"] = "pa-" + canonical_sha256(body)
    changed["signature"] = base64.b64encode(
        context["capture_private"].sign(
            canonical_bytes({"activation_id": changed["activation_id"], "body": body})
        )
    ).decode("ascii")
    with pytest.raises(AuthorityError, match="distinct keys"):
        ProviderConsumerActivation.from_dict(changed)


def test_capture_key_must_not_overlap_any_trusted_activation_key(context):
    changed_trust = copy.deepcopy(context["trust"])
    changed_trust["keys"].append(
        {
            "issuer_id": "secondary-operator",
            "key_id": "activation-secondary",
            "algorithm": "ed25519",
            "public_key": base64.b64encode(context["capture_public"]).decode("ascii"),
            "key_fingerprint": hashlib.sha256(context["capture_public"]).hexdigest(),
            "role": "activation-authority",
            "system_id": "201miles-dev-system",
            "host_id": "host-alpha",
            "not_before": "2026-08-01T00:00:00Z",
            "expires_at": "2026-08-31T00:00:00Z",
            "active": True,
        }
    )
    request = CaptureIssuanceRequest.from_dict(context["request"])
    activation = ProviderConsumerActivation.from_dict(context["activation"])
    trust = TrustStore.from_dict(changed_trust)
    with pytest.raises(AuthorityError, match="trusted activation authority"):
        build_issuance_plan(request, activation, trust, now=context["now"])


def test_key_ids_are_path_free(context):
    changed = copy.deepcopy(context["activation"])
    changed["capture_authority"]["key_id"] = "keys/capture-2026-08"
    body = dict(changed)
    body.pop("activation_id")
    body.pop("signature")
    changed["activation_id"] = "pa-" + canonical_sha256(body)
    with pytest.raises(AuthorityError, match="path-free"):
        ProviderConsumerActivation.from_dict(changed)


def test_public_trust_constructor_revalidates_fingerprint(context):
    public = _public(Ed25519PrivateKey.generate())
    forged = TrustedActivationKey(
        issuer_id="local-operator",
        key_id="activation-2026-08",
        public_key=public,
        fingerprint="0" * 64,
        system_id="201miles-dev-system",
        host_id="host-alpha",
        not_before=datetime(2026, 8, 1, tzinfo=UTC),
        expires_at=datetime(2026, 8, 31, tzinfo=UTC),
        active=True,
    )
    with pytest.raises(AuthorityError, match="fingerprint mismatch"):
        TrustStore({("local-operator", "activation-2026-08"): forged})


def test_authority_resolution_must_match_request(context):
    request, activation, trust = _objects(context)
    changed_binding = dict(request.authority)
    changed_binding["source_content_hash"] = "a" * 64

    class MismatchedResolver:
        def verify(self, binding, *, request_binding, system_id, host_id, action_code, now):
            return VerifiedAuthority(
                **changed_binding,
                **request.authorization_binding(),
                system_id=system_id,
                host_id=host_id,
                action_code=action_code,
                authorizes_action=True,
                expires_at=context["now"].replace(minute=30),
            )

    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    with pytest.raises(AuthorityError, match="does not match"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MismatchedResolver(),
            key_handle="capture.key",
            now=context["now"],
        )


def test_authority_resolution_is_bound_to_exact_request_content(context):
    original_request, activation, trust = _objects(context)
    changed = copy.deepcopy(context["request"])
    changed["locator"]["content_hash"] = "a" * 64
    body = dict(changed)
    body.pop("request_id")
    changed["request_id"] = "ir-" + canonical_sha256(body)
    changed_request = CaptureIssuanceRequest.from_dict(changed)
    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])

    with pytest.raises(AuthorityError, match="exact issuance request"):
        issue_capture_grant(
            changed_request,
            activation,
            trust,
            custody,
            MemoryAuthorityResolver(original_request, now=context["now"]),
            key_handle="capture.key",
            now=context["now"],
        )


def test_receipt_algorithm_is_covered_by_id_and_signature(context):
    request, activation, trust = _objects(context)
    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    issued = issue_capture_grant(
        request,
        activation,
        trust,
        custody,
        MemoryAuthorityResolver(request, now=context["now"]),
        key_handle="capture.key",
        now=context["now"],
    )
    receipt_body = dict(issued.receipt)
    receipt_id = receipt_body.pop("receipt_id")
    signature = base64.b64decode(receipt_body.pop("signature"), validate=True)
    assert receipt_id == "irx-" + canonical_sha256(receipt_body)
    context["capture_private"].public_key().verify(
        signature,
        canonical_bytes({"receipt_id": receipt_id, "body": receipt_body}),
    )


def test_deep_cli_json_fails_closed_without_traceback(context, tmp_path, capsys):
    paths = {}
    for name, value in (
        ("activation", context["activation"]),
        ("trust", context["trust"]),
    ):
        paths[name] = tmp_path / f"{name}.json"
        paths[name].write_text(json.dumps(value), encoding="utf-8")
    paths["request"] = tmp_path / "request.json"
    paths["request"].write_text("[" * 5000 + "]" * 5000, encoding="utf-8")

    result = cli_main(
        [
            "issue-plan",
            "--request",
            str(paths["request"]),
            "--activation",
            str(paths["activation"]),
            "--trust-store",
            str(paths["trust"]),
        ]
    )
    captured = capsys.readouterr()
    assert result == 2
    assert "structure limits" in captured.err
    assert "Traceback" not in captured.err


def test_request_object_purpose_fails_closed_without_traceback(context, tmp_path, capsys):
    changed = copy.deepcopy(context["request"])
    changed["purpose_code"] = {}
    paths = {}
    for name, value in (
        ("request", changed),
        ("activation", context["activation"]),
        ("trust", context["trust"]),
    ):
        paths[name] = tmp_path / f"{name}.json"
        paths[name].write_text(json.dumps(value), encoding="utf-8")

    result = cli_main(
        [
            "issue-plan",
            "--request",
            str(paths["request"]),
            "--activation",
            str(paths["activation"]),
            "--trust-store",
            str(paths["trust"]),
        ]
    )
    captured = capsys.readouterr()
    assert result == 2
    assert "unsupported capture purpose" in captured.err
    assert "Traceback" not in captured.err


def test_malformed_activation_list_fails_as_authority_error(context):
    changed = copy.deepcopy(context["activation"])
    changed["purpose_codes"] = [{}]
    body = dict(changed)
    body.pop("activation_id")
    body.pop("signature")
    changed["activation_id"] = "pa-" + canonical_sha256(body)
    with pytest.raises(AuthorityError, match="invalid activation purposes"):
        ProviderConsumerActivation.from_dict(changed)


def test_malformed_activation_list_returns_cli_exit_2(context, tmp_path, capsys):
    changed = copy.deepcopy(context["activation"])
    changed["purpose_codes"] = [{}]
    body = dict(changed)
    body.pop("activation_id")
    body.pop("signature")
    changed["activation_id"] = "pa-" + canonical_sha256(body)
    paths = {}
    for name, value in (
        ("request", context["request"]),
        ("activation", changed),
        ("trust", context["trust"]),
    ):
        paths[name] = tmp_path / f"{name}.json"
        paths[name].write_text(json.dumps(value), encoding="utf-8")
    result = cli_main(
        [
            "issue-plan",
            "--request",
            str(paths["request"]),
            "--activation",
            str(paths["activation"]),
            "--trust-store",
            str(paths["trust"]),
        ]
    )
    captured = capsys.readouterr()
    assert result == 2
    assert "invalid activation purposes" in captured.err
    assert "Traceback" not in captured.err


def test_parsed_request_does_not_retain_source_dict_references(context):
    source = copy.deepcopy(context["request"])
    request = CaptureIssuanceRequest.from_dict(source)
    source["authority"]["source_content_hash"] = "a" * 64
    assert request.authority["source_content_hash"] == "7" * 64


def test_resolver_cannot_mutate_live_authority_binding(context):
    request, activation, trust = _objects(context)

    class MutatingResolver:
        def verify(self, binding, *, request_binding, system_id, host_id, action_code, now):
            with pytest.raises(TypeError):
                binding["source_content_hash"] = "a" * 64
            changed = dict(binding)
            changed["source_content_hash"] = "a" * 64
            return VerifiedAuthority(
                **changed,
                **request.authorization_binding(),
                system_id=system_id,
                host_id=host_id,
                action_code=action_code,
                authorizes_action=True,
                expires_at=context["now"].replace(minute=30),
            )

    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    with pytest.raises(AuthorityError, match="does not match"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            MutatingResolver(),
            key_handle="capture.key",
            now=context["now"],
        )
    assert request.authority["source_content_hash"] == "7" * 64


def test_grant_cannot_outlive_verified_authority(context):
    request, activation, trust = _objects(context)
    custody = MemoryCustody("capture.key", "capture-2026-08", context["capture_private"])
    resolver = MemoryAuthorityResolver(
        request,
        now=context["now"],
        expires_at=context["now"].replace(second=1),
    )
    with pytest.raises(AuthorityError, match="outlive"):
        issue_capture_grant(
            request,
            activation,
            trust,
            custody,
            resolver,
            key_handle="capture.key",
            now=context["now"],
        )
