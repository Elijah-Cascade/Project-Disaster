import requests
import os
import datetime
import time
import sys
import psycopg2
import json
import utils
import glob
import config

# logger, logFileName = utils.logging_output()

# CTA6
# url = 'https://loanserv-test.sagentapps.com:3361/PI00WBDC/FWT6/PI00WBDT?XXXXXXX'
# PROD
url = 'https://cip5r1sb.sagentapps.com:3441/PI00WBDC/FBSG/PI00WBDT?XXXXXXX'

user_id = 'D618API1'
password = ''
script = 'APIDISSV'
script = script.rjust(10,' ')

finput = 'pg_Disaster_Selection.sql'
jinput = 'data_structure.json'
sinput = 'State Parameters.json'
#foutput = '.\\'
foutput = '\\\\fileserver\\data\\Fiserv Scripting\\INSDISASTER\\Output\\'
#logger.info(f'Query:\n{finput}')
#logger.info(f'Query:\n{jinput}')
#logger.info(f'Query:\n{sinput}')
#logger.info(f'Query:\n{foutput}')

try:
    with open(finput, 'r') as f:
        query = f.read()
    print('making SQL query')
    conn = psycopg2.connect(dbname=config.postgres_database, host=config.postgres_host, user=config.postgres_user, password=config.postgres_password)
    results = None
    with conn.cursor() as cur:
        cur.execute(query)
        sql_results = cur.fetchall()

    if len(sql_results) == 0:
        print('NO SQL RESULTS')
        sys.exit(0)
    print(len(sql_results), ' SQL rows SQL Results: ',sql_results )
    file = open(jinput,'r')
    data_structure = json.load(file)
    file.close()

    file = open(sinput,'r')
    state_parameters = json.load(file)
    file.close()

    dt = datetime
    t = dt.date.today()
    n = dt.date.today() - dt.timedelta(1)
    a = n
    date = a.strftime('%m%d%Y')

    outfile = open(foutput + 'Output_' + date + '.txt','a')
    outfile.write('Error Data:\n')
    fvalue = ''

    for result in sql_results:
        permissions = ''
        data = script
        for i,item in enumerate(data_structure):
            length = data_structure[item]['Length']
            justify = data_structure[item]['Justify']
            if item in ['Individual Assistance','Public Assistance','Hazard Mitigation Assistance']:
                s_param = state_parameters[result[9]][result[10]][item]
                if s_param == True:
                    permissions += 'Y'
                else:
                    permissions += 'N'
            if justify == 'L':
                data += str(result[i]).ljust(length,' ')
            else:
                data += str(result[i]).rjust(length,' ')
        for parameter in ['Block Foreclosure Referrals','Foreclosure Hold','Set Foreclosure Moratorium Flag','Set Hold for Breach']:
            s_param = state_parameters[result[9]][result[10]][parameter]
            if s_param == True:
                permissions += 'Y'
            else:
                permissions += 'N'
        data += permissions
        print(data)

        payload = {'USERID': user_id, 'PASSWORD': password, 'DATA': data}
        rtry = 1
        while True:
            try:
                r = requests.post(url, data=payload)
            except Exception as e:
                if rtry == 6:
                    print('Connection Issue, cannot resolve quitting')
                    outfile.write('Connection Issue, cannot resolve quitting\n')
                    raise e
                print('Connection Issues, pausing and retrying - ' + str(rtry))
                outfile.write('Connection Issues, pausing and retrying\n')
                time.sleep(5)
                rtry += 1
                continue
            break
        print(r.text)
        fvalue += r.text + '\n'
        try:
            outlist = r.text.split('|')
            outfile.write(outlist[1] + '\n')
        except:
            #print(r.text)
            outfile.write(r.text + '\n')
        try:
            outfile.flush()
            os.fsync(outfile.fileno())
        except:
            print('not able to flush data')
        if r.status_code >= 400:
            print(str(r.status_code) + ' error occurred' )
            break

    fileo = open(foutput + 'Output_' + date + '_raw.txt','w')
    fileo.write(fvalue)
    fileo.close()
except Exception as e:
    # logger.exception("Uncaught exception: {0}".format(str(e)))
    print("Uncaught exception: {0}".format(str(e)))
    exit(1)

print('Complete')