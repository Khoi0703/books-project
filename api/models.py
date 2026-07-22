from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Book(BaseModel):
    """Schema for validating book data sent to the API."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    title: str = Field(
        ...,
        min_length=1,
        description="Book title",
    )

    price: str = Field(
        ...,
        min_length=1,
        description="Book price, for example £25.50",
    )

    availability: str = Field(
        ...,
        min_length=1,
        description="Availability information",
    )

    product_page_link: HttpUrl = Field(
        ...,
        description="Product page URL",
    )

    star_rating: int = Field(
        ...,
        ge=1,
        le=5,
        description="Star rating from 1 to 5",
    )

    publisher_country: str = Field(
        ...,
        min_length=1,
        description="Country where the book was published",
    )
