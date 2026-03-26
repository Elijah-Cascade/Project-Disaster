from datetime import timedelta, date
import os
from utils import logging_output, insert_csv_into_table
import logging
import sys
from disaster_helpers import copy_report, get_records
import config


def main(row_date=None):
    logging_output("Active_Disaster")
    if row_date is None:
        row_date = date.today() - timedelta(days=1)

    with open("disaster_columns.txt") as f:
        column_names = f.read().split("\n")

    print(f"Getting active disaster report for date {row_date}")
    logging.info(f"Getting active disaster report for date {row_date}")
    report_path = copy_report(
        config.reports_source_folder,
        config.reports_archive_folder,
        "1265001STNDZDL*",
        row_date,
    )

    if report_path == "":
        logging.warning("No file today, exiting")
        sys.exit(1)

    print(f"Getting records from report {str(report_path)}")
    logging.info(f"Getting records from report {str(report_path)}")

    with open(report_path) as f:
        report_lines = f.readlines()  # legacy, includes new line characters
    output = get_records(report_lines, row_date.isoformat())
    print(output)

    os.makedirs(config.csv_archive_folder, exist_ok=True)
    parsed_csv_path = config.csv_archive_folder + row_date.strftime(
        "active_disaster_parsed_%Y%m%d.csv"
    )
    print(f"Parsed csv path: {str(parsed_csv_path)}")

    with open(parsed_csv_path, "w") as f:
        f.write(output)
    print("insert csv into table active_disaster_data")
    insert_csv_into_table(
        parsed_csv_path,
        "active_disaster_data",
        column_names=column_names,
        if_exists="replace",
    )
    insert_csv_into_table(
        parsed_csv_path, "active_disaster_archive", column_names=column_names
    )


if __name__ == "__main__":
    main()
