
def class_with_base() -> None:
    class Sample(BaseClass):
        pass


def class_with_keywords() -> None:
    class Sample(metaclass=MetaClass):
        pass


def class_with_decorator() -> None:
    @class_decorator
    class Sample:
        pass


def class_with_body() -> None:
    class Sample(BaseClass):
        value: str = "default"

        def get_value(self) -> str:
            return "value"


def class_with_nested_class() -> None:
    class Outer:
        class Inner:
            pass
