import re
import logging
import fnmatch
import shutil
import os


def copy_report(source_folder, archive_folder, report_start, row_date):
    target_file = row_date.strftime(f"{report_start}%Y%m%d.txt")

    print(f"Trying to copy {target_file} from {source_folder} to {archive_folder}\n")
    logging.info(
        f"Trying to copy {target_file} from {source_folder} to {archive_folder}\n"
    )
    os.makedirs(archive_folder, exist_ok=True)
    for file in os.listdir(source_folder):
        # logging.info(file)
        # print(f"checking {source_folder + file}")
        # logging.info(f"checking {source_folder + file}")
        if fnmatch.fnmatch(file, target_file):
            print(f"Copying {source_folder + file}\n")
            logging.info(f"Copying {source_folder + file}\n")
            shutil.copy(source_folder + file, archive_folder + file)
            print(f"Copied to {archive_folder + file}\n")
            logging.info(f"Copied to {archive_folder + file}\n")
            return archive_folder + file
    print("No matching file found in folder")
    logging.info("No matching file found in folder")
    return ""


def get_records(report_lines, dbtime):
    output = 'Report_Date,LOAN_NUMBER,DIS_OCCURRENCE,DIS_STATUS,DIS_NUMBER,DIS_NAME,DIS_START,DIS_END,DIS_EXTENDED_END,DIS_LOAN_TYPE,DIS_PAID-TO-DATE,DIS_APPLICANT,'
    output += 'DIS_PROP_IMPACT,DIS_WORK_IMPACT,DIS_IND_ASSISTANCE,DIS_PUB_ASSISTANCE,DIS_HAZ_MIT_ASSISTANCE\n'

    delim = ','
    logging.info(f"Parsing {len(report_lines)} report lines for records")
    for line in report_lines:
        if line[0:10].isdigit():
            loanno = line[0:10]  # Account Number
            disocc = line[11:14]  # Disaster Occurrence Number
            status = line[15:23].strip()  # Disaster Status
            loantp = line[24]  # Loan Type
            disnam = re.sub(",", "", line[27:47].strip())  # Disaster Name
            loanptd = line[48:56]  # Interest Paid To Date
            disstar = line[57:65]  # Disaster Designation Date
            disend = line[66:74]  # Disaster End Date
            disxend = line[75:83]  # Disaster Extended End Date
            if disxend == "00/00/00":
                disxend = ""
            disnum = line[85:95]  # Disaster Declaration Number
            appnum = line[97:107].strip()  # Disaster Applicant Number
            propimp = line[110].strip()  # Property Impact Determination
            workimp = line[116].strip()  # Workplace Impact Determination
            iassist = line[123].strip()  # Individual Assistance
            passist = line[127].strip()  # Public Assistance
            hassist = line[130].strip()  # Hazard Mitigation Assistance

            output += (
                dbtime
                + delim
                + loanno
                + delim
                + disocc
                + delim
                + status
                + delim
                + disnum
                + delim
                + disnam
                + delim
                + disstar
                + delim
                + disend
                + delim
                + disxend
                + delim
                + loantp
                + delim
                + loanptd
                + delim
                + appnum
                + delim
                + propimp
                + delim
                + workimp
                + delim
                + iassist + delim + passist + delim + hassist + "\n")
    num_records = len(output.split('\n'))
    logging.info(f"Parsed {num_records} records")
    return output
