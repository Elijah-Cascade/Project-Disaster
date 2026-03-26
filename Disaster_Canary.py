from pathlib import Path
import sys
import pyodbc
import pandas as pd
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import base64

LOGS = Path('data_change_logs')
LOGS.mkdir(exist_ok=True)

SAVE_PATHS = ['fema', 'prop', 'disa', 'apii']


def main():
    logger = get_logger(__name__)
    dataframes = fetch_sql_data('Disaster Canary.sql')
    assert len(dataframes) == 4

    updates = [False for _ in dataframes]
    email = ''
    for i, p in enumerate(SAVE_PATHS):
        current_logs = list(LOGS.glob(f"{p}*"))
        latest_version = max(
            map(lambda x: int(x.name.split('.')[0][5:]), current_logs))
        latest_file = LOGS / f"{p}_{latest_version}.pkl"
        latest_data = pd.read_pickle(latest_file)
        if not latest_data.equals(dataframes[i]):
            updates[i] = True
            new_file = LOGS / f"{p}_{latest_version + 1}.pkl"
            dataframes[i].to_pickle(new_file)
            log_string = f"Updated '{p}' query data. Old length: {len(latest_data)}, new length: {len(dataframes[i])}. Saved new data version to '{str(new_file)}'"
            logger.info(log_string)
            email += f'{log_string}\n'
    if any(updates):
        sendEmail(['gerard.bentley@cascadeloans.com'],
                  'Disaster API query new data', email)
    else:
        logger.info('No updates.')


def sendEmail(email_list, subject, body):
    email_from = 'ServicingSupport@cascadeloans.com'
    password = bytes('RGFuY2luZ01vbmtleSEx', encoding='utf-8')
    email_to = ';'.join(email_list)
    password = base64.b64decode(password).decode()

    msg = MIMEMultipart()
    msg['FROM'] = email_from
    msg['TO'] = email_to
    msg['SUBJECT'] = subject  # ADD YOUR MESSAGE CODE
    msg.attach(MIMEText(body, 'plain'))

    with smtplib.SMTP('smtp.office365.com', 587) as smtp:
        smtp.starttls()
        smtp.login(email_from, password)
        text = msg.as_string()
        smtp.sendmail(email_from, email_list, text)


def get_logger(logger_name):
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter("[%(asctime)s]: %(levelname)s - %(message)s")

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(LOGS / '_log.txt')
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.propagate = False
    return logger


def fetch_sql_data(data_file_path, report_date=''):
    """
    Uses Pandas to load sql query data into self.data
    Produces a list of Dataframes if multiple queries
    else a single Dataframe
    """
    with open('Disaster Canary.sql', 'r') as f_in:
        query_string = f_in.read()
    try:
        print("Beginning SQL Query")

        connection = pyodbc.connect('Driver={SQL Server};'
                                    'Server=SQLODS;'
                                    'Database=AdhocData;'
                                    'Trusted_Connection=yes;')
        cursor = connection.cursor()

        sql = query_string.split(';')

        results = []
        for statement in sql[:-4]:
            cursor.execute(statement)
        cursor.close()
        for statement in sql[-4:]:
            print(statement)
            results.append(pd.read_sql(statement, connection))
    except Exception as e:
        print(e)
        print("Could not read SQL Query into Dataframe")
    else:
        connection.close()
    return results[0] if len(results) == 1 else results


if __name__ == "__main__":
    main()
