from datetime import date
from utils import logging_output, insert_csv_into_table
import logging
from disaster_helpers import copy_report, get_records
import config
import sys
import os


def main(row_date=None):
    """Report runs on mondays"""
    logging_output("Complete_Disaster")
    if row_date is None:
        row_date = date.today()

    with open("disaster_columns.txt") as f:
        column_names = f.read().split("\n")

    logging.info(f"Getting active disaster report for date {row_date}\n")
    # copy report
    report_path = copy_report(
        config.reports_source_folder,
        config.reports_archive_folder,
        "1265002STNDZDL*",
        row_date,
    )

    if report_path == "":
        logging.warning("No file today, exiting\n")
        sys.exit(1)

    logging.info(f"Getting records from report {str(report_path)}\n")
    with open(report_path) as f:
        report_lines = f.readlines()  # legacy, includes new line characters
    output = get_records(report_lines, row_date.isoformat())

    os.makedirs(config.csv_archive_folder, exist_ok=True)
    parsed_csv_path = config.csv_archive_folder + row_date.strftime(
        "complete_disaster_parsed_%Y%m%d.csv"
    )

    with open(parsed_csv_path, "w") as f:
        f.write(output)

    insert_csv_into_table(
        parsed_csv_path,
        "complete_disaster_data",
        column_names=column_names,
        if_exists="replace",
    )
    insert_csv_into_table(
        parsed_csv_path, "complete_disaster_archive", column_names=column_names
    )


if __name__ == "__main__":
    main()
