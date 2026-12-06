from gyomu_schema.schemas.python.import_analysis import ImportKind
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    PythonPath,
    SymbolId,
)

from gyomu_python_analysis.analysis.query import find_symbol_by_name
from gyomu_python_analysis.resolve.models import ResolvedReference


def _is_dotted_name(value: str) -> bool:
    """Return whether the value is a dot-separated sequence of identifiers."""
    return bool(value) and all(part.isidentifier() for part in value.split("."))


BUILTIN_DECLARATION_IDENTITIES: dict[str, DeclarationIdentity] = {
    "tuple": DeclarationIdentity(
        symbol_id=SymbolId("tuple"), declaration_id=DeclarationId(".")
    ),
    "dict": DeclarationIdentity(
        symbol_id=SymbolId("dict"), declaration_id=DeclarationId(".")
    ),
    "list": DeclarationIdentity(
        symbol_id=SymbolId("list"), declaration_id=DeclarationId(".")
    ),
    "set": DeclarationIdentity(
        symbol_id=SymbolId("set"), declaration_id=DeclarationId(".")
    ),
    "frozenset": DeclarationIdentity(
        symbol_id=SymbolId("frozenset"), declaration_id=DeclarationId(".")
    ),
    "str": DeclarationIdentity(
        symbol_id=SymbolId("str"), declaration_id=DeclarationId(".")
    ),
}
"""A mapping of built-in type names to their declaration identities.

A mapping of built-in type names to their declaration identities.
"""


def resolve_declaration_identity(
    reference_name: str, module: ModuleAnalysis, internal_attribute: str | None = None
) -> DeclarationIdentity | None:
    """Resolve a reference name to a declaration identity within a module.

    Resolve a reference name to a declaration identity within a module.

    Args:
        reference_name (str): The reference name to resolve.
        module (ModuleAnalysis): The module containing the reference.
        internal_attribute (str | None): Optional internal attribute name.

    Returns:
        DeclarationIdentity | None: The resolved declaration identity, or None if not
            found.
    """
    target_reference = resolve_reference(reference_name, module)
    if target_reference is None:
        return BUILTIN_DECLARATION_IDENTITIES.get(reference_name)
    symbol_id = target_reference.symbol_id

    if symbol_id is None:
        return None

    if internal_attribute is None:
        return DeclarationIdentity(
            symbol_id=symbol_id,
            declaration_id=DeclarationId("."),
        )
    else:
        return DeclarationIdentity(
            symbol_id=symbol_id,
            declaration_id=DeclarationId(f".::{internal_attribute}"),
        )


def resolve_reference(
    reference_name: str,
    module: ModuleAnalysis,
) -> ResolvedReference | None:
    """Resolve a reference using imports and symbols in a module.

    Args:
        reference_name (str): A simple or dotted name from source code.
        module (ModuleAnalysis): The module containing the reference.

    Returns:
        ResolvedReference | None: The resolved reference. if not found, return None
    """
    if not _is_dotted_name(reference_name):
        return None

    candidates = sorted(
        (
            imp
            for imp in module.imports
            if _is_dotted_name(imp.local_name)
            and (
                reference_name == imp.local_name
                or reference_name.startswith(f"{imp.local_name}.")
            )
        ),
        key=lambda imp: len(imp.local_name),
        reverse=True,
    )

    for imp in candidates:
        if imp.kind == ImportKind.SYMBOL:
            if reference_name != imp.local_name:
                continue

            symbol_id = imp.get_symbol_id()
            if symbol_id is None:
                continue

            return ResolvedReference(
                import_analysis=imp,
                module_path=imp.get_module_path(),
                symbol_id=symbol_id,
            )

        if imp.kind == ImportKind.MODULE:
            if imp.imported_name.startswith(f"{imp.local_name}."):
                # `import package.submodule` binds `package`.
                if (
                    reference_name != imp.imported_name
                    and not reference_name.startswith(f"{imp.imported_name}.")
                ):
                    continue

                canonical_name = reference_name
                module_path = PythonPath(imp.imported_name)
            else:
                suffix = reference_name[len(imp.local_name) :]
                canonical_name = f"{imp.imported_name}{suffix}"
                module_path = PythonPath(imp.imported_name)

            if canonical_name == module_path:
                return ResolvedReference(
                    import_analysis=imp,
                    module_path=module_path,
                    symbol_id=None,
                )

            prefix = f"{module_path}."
            if not canonical_name.startswith(prefix):
                continue

            symbol_name = canonical_name[len(prefix) :]
            if not symbol_name.isidentifier():
                continue

            return ResolvedReference(
                import_analysis=imp,
                module_path=module_path,
                symbol_id=SymbolId(f"{module_path}::{symbol_name}"),
            )

    # If no import matches, look for a symbol defined in this module.
    symbol = find_symbol_by_name(reference_name, module)
    if symbol is not None:
        module_path = module.module_name
        return ResolvedReference(
            import_analysis=None,
            module_path=module_path,
            symbol_id=SymbolId(f"{module_path}::{symbol.name}"),
        )

    return None
