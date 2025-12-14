"""Value objects representing domain concepts."""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Currency:
    """Currency value object."""
    
    code: str
    
    def __post_init__(self) -> None:
        """Validate currency code."""
        if not self.code or len(self.code) != 3:
            raise ValueError("Currency code must be 3 characters")


@dataclass(frozen=True)
class DateRange:
    """Date range value object."""
    
    start: date
    end: date
    
    def __post_init__(self) -> None:
        """Validate date range."""
        if self.start > self.end:
            raise ValueError("Start date must be before or equal to end date")
    
    def contains(self, check_date: date) -> bool:
        """Check if a date is within this range."""
        return self.start <= check_date <= self.end


@dataclass(frozen=True)
class Category:
    """Category value object."""
    
    name: str
    
    def __post_init__(self) -> None:
        """Validate category name."""
        if not self.name or not self.name.strip():
            raise ValueError("Category name cannot be empty")

