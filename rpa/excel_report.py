from typing import Any

import xlsxwriter

from rpa.config import REPORT_DIR, REPORT_FILE


def create_excel_report(
    books: list[dict[str, Any]],
) -> None:
    """
    Generate a formatted Excel report of five-star books.
    """

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    workbook = xlsxwriter.Workbook(
        str(REPORT_FILE)
    )

    worksheet = workbook.add_worksheet(
        "Five-Star Books"
    )

    title_format = workbook.add_format(
        {
            "bold": True,
            "font_size": 18,
            "align": "center",
            "valign": "vcenter",
            "font_color": "#FFFFFF",
            "bg_color": "#1F4E78",
        }
    )

    header_format = workbook.add_format(
        {
            "bold": True,
            "font_color": "#FFFFFF",
            "bg_color": "#5B9BD5",
            "border": 1,
            "align": "center",
            "valign": "vcenter",
        }
    )

    text_format = workbook.add_format(
        {
            "border": 1,
            "valign": "top",
            "text_wrap": True,
        }
    )

    price_format = workbook.add_format(
        {
            "border": 1,
            "align": "center",
            "valign": "top",
        }
    )

    link_format = workbook.add_format(
        {
            "border": 1,
            "font_color": "#0563C1",
            "underline": True,
            "valign": "top",
            "text_wrap": True,
        }
    )

    no_result_format = workbook.add_format(
        {
            "border": 1,
            "font_color": "#C00000",
            "valign": "top",
        }
    )

    worksheet.merge_range(
        "A1:D1",
        "Five-Star Books – Wikipedia Search Report",
        title_format,
    )
    worksheet.set_row(0, 28)

    headers = [
        "Title",
        "Price",
        "Publisher Country",
        "Wikipedia URL",
    ]

    for column_index, header in enumerate(headers):
        worksheet.write(
            2,
            column_index,
            header,
            header_format,
        )

    for row_index, book in enumerate(
        books,
        start=3,
    ):
        title = str(book.get("title", ""))
        price = str(book.get("price", ""))
        country = str(
            book.get("publisher_country", "")
        )
        wikipedia_url = str(
            book.get(
                "wikipedia_url",
                "No result",
            )
        )

        worksheet.write(
            row_index,
            0,
            title,
            text_format,
        )
        worksheet.write(
            row_index,
            1,
            price,
            price_format,
        )
        worksheet.write(
            row_index,
            2,
            country,
            text_format,
        )

        if wikipedia_url == "No result":
            worksheet.write(
                row_index,
                3,
                wikipedia_url,
                no_result_format,
            )
        else:
            worksheet.write_url(
                row_index,
                3,
                wikipedia_url,
                link_format,
                string=wikipedia_url,
            )

    final_row = max(3, len(books) + 3)

    worksheet.autofilter(
        2,
        0,
        final_row - 1,
        3,
    )
    worksheet.freeze_panes(3, 0)

    worksheet.set_column("A:A", 55)
    worksheet.set_column("B:B", 14)
    worksheet.set_column("C:C", 24)
    worksheet.set_column("D:D", 65)

    worksheet.set_default_row(32)

    worksheet.write(
        1,
        0,
        f"Total five-star books: {len(books)}",
    )

    workbook.close()
