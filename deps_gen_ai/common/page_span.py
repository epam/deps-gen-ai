from dataclasses import dataclass

from deps_gen_ai.exceptions import InvalidPageSpan

__all__ = ["PageSpan"]


@dataclass
class PageSpan:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start > self.end:
            raise InvalidPageSpan("PageSpan start must be less or equal end!")
        if self.start <= 0:
            raise InvalidPageSpan("PageSpan start must be greater than 0!")

    def __contains__(self, item: int) -> bool:
        return self.start <= item <= self.end

    def indexes(self) -> list[int]:
        return list(range(self.start - 1, self.end))

    def bounded_to(self, max_pages: int) -> "PageSpan":
        return PageSpan(
            start=self.start,
            end=min(self.end, max_pages),
        )

    def to_dict(self):
        return {"start": self.start, "end": self.end}

    @classmethod
    def from_dict(cls, raw_data: dict) -> "PageSpan":
        return cls(start=raw_data.get("start"), end=raw_data.get("end"))
