from pathlib import Path

from gyomu_python_analysis.resolve.search import find_project_symbols_by_name
from gyomu_schema.schemas.python.types import ProjectRelativePath
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_analysis_error,
    create_project_symbol_cache,
)
from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_file_analysis_context,
    create_module_analysis,
)


class TestFindProjectSymbolsByName:
    def test_return_symbol(self, mocker: MockerFixture) -> None:
        workspace_context = build_workspace_context()
        file_path = ProjectRelativePath(Path("package/user.py"))
        class_symbol = create_class_analysis()
        file_analysis_context = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(class_symbol,))
        )
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context, _cache={file_path: ("test_class",)}
        )
        get_project_symbol_index_mock = mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            return_value=Success(file_analysis_context),
        )

        find_result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )
        assert isinstance(find_result, Success)
        search_result = find_result.unwrap()
        assert len(search_result) == 1
        assert search_result[0] is class_symbol

        load_file_analysis_context_mock.assert_called_once_with(
            context=project_symbol_cache.project_context, file_path=file_path
        )
        get_project_symbol_index_mock.assert_called_once_with(project_context=None)

    def test_when_get_project_symbol_index_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        original_error = create_analysis_error("index load failed")

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Failure(original_error),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert isinstance(result, Failure)

        error = result.failure()
        assert error.message == "fail to retrieve symbol index"
        assert error.reference == "test_class"

    def test_when_loading_file_analysis_context_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        file_path = ProjectRelativePath(Path("package/user.py"))
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={file_path: ("test_class",)},
        )

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            return_value=Failure(create_analysis_error("file load failed")),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert isinstance(result, Failure)

        error = result.failure()
        assert error.message == "fail to load file"
        assert error.reference == file_path

    def test_when_no_file_contains_symbol(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={},
        )

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success(tuple())
        load_file_analysis_context_mock.assert_not_called()

    def test_when_symbol_is_missing_from_loaded_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        file_path = ProjectRelativePath(Path("package/user.py"))
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={file_path: ("test_class",)},
        )
        file_analysis_context = create_file_analysis_context(
            analysis=create_module_analysis(symbols=tuple()),
        )

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            return_value=Success(file_analysis_context),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success(tuple())
        load_file_analysis_context_mock.assert_called_once_with(
            context=project_symbol_cache.project_context,
            file_path=file_path,
        )

    def test_returns_symbols_from_multiple_projects(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()

        first_file_path = ProjectRelativePath(Path("package/first.py"))
        first_project_context = build_project_context()
        first_project_cache = create_project_symbol_cache(
            project_context=first_project_context,
            _cache={first_file_path: ("test_class",)},
        )
        first_symbol = create_class_analysis(name="test_class")

        second_file_path = ProjectRelativePath(Path("package/second.py"))
        second_project_context = build_project_context()
        second_project_cache = create_project_symbol_cache(
            project_context=second_project_context,
            _cache={second_file_path: ("test_class",)},
        )
        second_symbol = create_class_analysis(name="test_class")

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((first_project_cache, second_project_cache)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            side_effect=[
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(first_symbol,)),
                    )
                ),
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(second_symbol,)),
                    )
                ),
            ],
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((first_symbol, second_symbol))
        assert load_file_analysis_context_mock.call_count == 2

    def test_returns_only_symbols_matching_name(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        file_path = ProjectRelativePath(Path("package/user.py"))
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={file_path: ("test_class", "other_class")},
        )

        target_symbol = create_class_analysis(name="test_class")
        other_symbol = create_class_analysis(name="other_class")
        file_analysis_context = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(other_symbol, target_symbol),
            )
        )

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            return_value=Success(file_analysis_context),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((target_symbol,))

    def test_returns_symbols_from_multiple_files(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        project_context = build_project_context()

        first_file_path = ProjectRelativePath(Path("package/first.py"))
        second_file_path = ProjectRelativePath(Path("package/second.py"))
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={
                first_file_path: ("test_class",),
                second_file_path: ("test_class",),
            },
        )

        first_symbol = create_class_analysis(name="test_class")
        second_symbol = create_class_analysis(name="test_class")

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            side_effect=[
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(first_symbol,)),
                    )
                ),
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(second_symbol,)),
                    )
                ),
            ],
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((first_symbol, second_symbol))
        assert load_file_analysis_context_mock.call_count == 2

    def test_when_loading_a_later_file_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        project_context = build_project_context()

        first_file_path = ProjectRelativePath(Path("package/first.py"))
        second_file_path = ProjectRelativePath(Path("package/second.py"))
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={
                first_file_path: ("test_class",),
                second_file_path: ("test_class",),
            },
        )

        first_symbol = create_class_analysis(name="test_class")
        file_load_error = create_analysis_error("second file load failed")

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            side_effect=[
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(first_symbol,)),
                    )
                ),
                Failure(file_load_error),
            ],
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert error.message == "fail to load file"
        assert error.reference == second_file_path
        assert load_file_analysis_context_mock.call_count == 2

    def test_when_project_symbol_index_is_empty(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success(tuple()),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success(tuple())
        load_file_analysis_context_mock.assert_not_called()

    def test_passes_project_context_to_get_project_symbol_index(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        project_context = build_project_context()

        get_project_symbol_index_mock = mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success(tuple()),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=project_context,
        )

        assert result == Success(tuple())
        get_project_symbol_index_mock.assert_called_once_with(
            project_context=project_context,
        )

    def test_skips_file_without_symbol_and_returns_match_from_another_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        project_context = build_project_context()

        first_file_path = ProjectRelativePath(Path("package/first.py"))
        second_file_path = ProjectRelativePath(Path("package/second.py"))
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={
                first_file_path: ("test_class",),
                second_file_path: ("test_class",),
            },
        )

        target_symbol = create_class_analysis(name="test_class")
        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            side_effect=[
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=tuple()),
                    )
                ),
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(target_symbol,)),
                    )
                ),
            ],
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((target_symbol,))
        assert load_file_analysis_context_mock.call_count == 2

    def test_skips_missing_symbol_in_one_project_and_returns_match_from_another(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()

        first_file_path = ProjectRelativePath(Path("package/first.py"))
        first_project_context = build_project_context()
        first_project_cache = create_project_symbol_cache(
            project_context=first_project_context,
            _cache={first_file_path: ("test_class",)},
        )

        second_file_path = ProjectRelativePath(Path("package/second.py"))
        second_project_context = build_project_context()
        second_project_cache = create_project_symbol_cache(
            project_context=second_project_context,
            _cache={second_file_path: ("test_class",)},
        )

        target_symbol = create_class_analysis(name="test_class")

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((first_project_cache, second_project_cache)),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            side_effect=[
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=tuple()),
                    )
                ),
                Success(
                    create_file_analysis_context(
                        analysis=create_module_analysis(symbols=(target_symbol,)),
                    )
                ),
            ],
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((target_symbol,))
        assert load_file_analysis_context_mock.call_count == 2

    def test_returns_first_matching_symbol_in_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        file_path = ProjectRelativePath(Path("package/user.py"))
        project_context = build_project_context()
        project_symbol_cache = create_project_symbol_cache(
            project_context=project_context,
            _cache={file_path: ("test_class",)},
        )

        first_symbol = create_class_analysis(name="test_class")
        second_symbol = create_class_analysis(name="test_class")
        file_analysis_context = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(first_symbol, second_symbol),
            )
        )

        mocker.patch.object(
            workspace_context,
            "get_project_symbol_index",
            return_value=Success((project_symbol_cache,)),
        )
        mocker.patch(
            "gyomu_python_analysis.resolve.search.load_file_analysis_context",
            return_value=Success(file_analysis_context),
        )

        result = find_project_symbols_by_name(
            name="test_class",
            workspace_context=workspace_context,
            project_context=None,
        )

        assert result == Success((first_symbol,))
