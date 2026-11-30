# デフォルト値があるだろうに、Document Interactionが走る

# 毎回？設定をProjectレベル設定に保存するか聞かれる（デフォルト値があるだろうに）

# まだ自分をImportしようとするヘルパー関数がある

# reasonの初期化がうまく行かない
class NonDocumentableContext(BaseModel):
    """Indicates that a declaration context is non-documentable with a given reason."""

    reason: Literal["generated", "external", "non-documentable-member"]
    """The reason why the element is non-documentable."""

    documentable: Literal[False] = False
    """Flag indicating whether the element is documentable."""




# 自己参照クラスにおいて、ヘルパー関数を使わないようにする。

class ContextEntry(BaseModel):
    """Context for generating a docstring for a Python declaration."""

    target: DeclarationIdentity
    """The declaration identity of the target."""

    member: DeclarationInfo
    """The member information."""

    existing_docstring: ExistingDocstring | None
    """The existing docstring information, if any."""

    children: tuple[Self, ...]
    """Child context entries."""

    documentable: DocumentableContext | NonDocumentableContext
    """Indicates whether the entry is documentable."""
