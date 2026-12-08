from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    PythonPath,
    SymbolId,
)


def test_declaration_identity_is_hashable() -> None:
    identity = DeclarationIdentity(
        symbol_id=SymbolId("test.user::User"),
        declaration_id=DeclarationId(".::User"),
    )

    assert hash(identity) == hash(identity)


def test_declaration_identity_get_symbol_name() -> None:
    identity = DeclarationIdentity(
        symbol_id=SymbolId("test.user::User"),
        declaration_id=DeclarationId(".::User"),
    )
    assert identity.get_symbol_name() == "User"


def test_declaration_identity_get_module_name() -> None:
    identity = DeclarationIdentity(
        symbol_id=SymbolId("gyomu_schema.schemas.python.user::User"),
        declaration_id=DeclarationId(".::User"),
    )
    assert identity.get_module_name() == PythonPath("gyomu_schema.schemas.python.user")

    identity = DeclarationIdentity(
        symbol_id=SymbolId("frozenset"),
        declaration_id=DeclarationId("."),
    )
    assert identity.get_module_name() == PythonPath("")


class TestDeclarationIdentity_GetDeclarationName:
    def test_for_classmethod(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate"),
        )

        assert identity.get_declaration_name() == "validate"

    def test_for_class(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId("."),
        )

        assert identity.get_declaration_name() is None
