from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    PythonPath,
    SymbolId,
)

from packages.schema.test_support.python_helpers import create_declaration_identity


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


class TestDeclarationIdentity_GetParent:
    def test_returns_none_for_top_level(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId("."),
        )

        assert identity.get_parent() is None

    def test_returns_parent_for_nested_declaration(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId(".::User::get_name"),
        )

        assert identity.get_parent() == create_declaration_identity(
            declaration_id=DeclarationId(".::User"),
        )

    def test_skips_special_double_asterisk_segment(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId(".::User::get_name::$**"),
        )

        assert identity.get_parent() == create_declaration_identity(
            declaration_id=DeclarationId(".::User::get_name"),
        )

    def test_skips_special_double_asterisk_segment_in_parent(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId(".::User::get_name::$**::user_id"),
        )

        assert identity.get_parent() == create_declaration_identity(
            declaration_id=DeclarationId(".::User::get_name"),
        )

    def test_returns_special_parameter_parent(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId(".::get_name::$parameter::user_id"),
        )

        assert identity.get_parent() == create_declaration_identity(
            declaration_id=DeclarationId(".::get_name::$parameter"),
        )


class TestDeclarationIdentity_IsTopLevel:
    def test_non_top(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId(".::get_name::$parameter::user_id"),
        )
        assert identity.is_top_level() is False

    def test_top(self) -> None:
        identity = create_declaration_identity(
            declaration_id=DeclarationId("."),
        )
        assert identity.is_top_level() is True
