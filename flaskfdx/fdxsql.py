#!/bin/python
"""
process fdx excel files into existing sqlite3 database
processREPORTNAME functions all expect a file and database connection
as arguments and return a date and error message if there is one
standalone usage fdxtools TYPE INFILE DATABASE where TYPE is the
report type, ie dsw, INFILE is an excel file, DATABASE is an sqlite file
"""

import sys
import mmap
import xlrd
import argparse
import sqlite3
from sqlite3 import Error

def openDatabase(database):
    conn = None
    try:
        conn = sqlite3.connect(database)
    except Error as e:
        print(e)

    return conn

def insertData(conn, table, values):
    """
    add values to sqlite3 database
    """
    holders = ','.join('?' * len(values))
    c = conn.cursor()
    c.execute('INSERT INTO {} VALUES ({})'.format(table, holders), values)
    conn.commit()

def sanitizeTotals(unsanitized):
    """
    checks indexes 2+ and replaces empty string with 0
    """
    values = unsanitized[0:2]
    for value in unsanitized[2:]:
        if value:
            values.append(value)
        else:
            values.append(0)
    return tuple(values)

def sanitizeWorkarea(unsanitized):
    """
    checks indexes 6+ and replaces empty string with 0
    """
    values = unsanitized[0:6]
    for value in unsanitized[6:]:
        if value:
            values.append(value)
        else:
            values.append(0)
    return tuple(values)

def extractDsw(srcSheet, conn, reportDate):
    """
    get dsw data from srcSheet and call insertData with values
    """
    # we dont extract data until we find a particular spot in the worksheet
    # there may be a search or other better way to do this
    extract = False
    # loop through the data
    for i in range(srcSheet.nrows):
        #exit test comes first
        if 'Total' in srcSheet.cell(i,0).value:
            # We need to get the contract totals so we'll do that here
            unsanitized = ['contract', reportDate, srcSheet.cell(i,6).value,
                srcSheet.cell(i,7).value, srcSheet.cell(i,8).value,
                srcSheet.cell(i,10).value, srcSheet.cell(i,11).value,
                srcSheet.cell(i,12).value, srcSheet.cell(i,13).value,
                srcSheet.cell(i,14).value, srcSheet.cell(i,20).value,
                srcSheet.cell(i,18).value, srcSheet.cell(i,32).value,
                srcSheet.cell(i,33).value, srcSheet.cell(i,34).value]
            values = sanitizeTotals(unsanitized)
            insertData(conn, 'totals', values)
            i += 1
            unsanitized = ['terminal', reportDate, srcSheet.cell(i,6).value,
                srcSheet.cell(i,7).value, srcSheet.cell(i,8).value,
                srcSheet.cell(i,10).value, srcSheet.cell(i,11).value,
                srcSheet.cell(i,12).value, srcSheet.cell(i,13).value,
                srcSheet.cell(i,14).value, srcSheet.cell(i,20).value,
                srcSheet.cell(i,18).value, srcSheet.cell(i,32).value,
                srcSheet.cell(i,33).value, srcSheet.cell(i,34).value]
            values = sanitizeTotals(unsanitized)
            insertData(conn, 'totals', values)
            #we're done so exit
            break
        # get the individual route totals, need to figure a way to get skip double trip lines and get times for drivers on same
        if extract and srcSheet.cell(i,3).value and srcSheet.cell(i,1).value:
            #times for multi recorded driver are in cell i+1,32 and i+1,34
            if not srcSheet.cell(i,26).value:
                tod = srcSheet.cell(i+1,31).value
                nod = srcSheet.cell(i+1,33).value
            else:
                tod = srcSheet.cell(i,26).value
                nod = srcSheet.cell(i,28).value
            unsanitized = [srcSheet.cell(i,0).value, reportDate, srcSheet.cell(i,1).value,
                srcSheet.cell(i,3).value, tod, nod,
                srcSheet.cell(i,9).value,
                srcSheet.cell(i,10).value, srcSheet.cell(i,11).value,
                srcSheet.cell(i,12).value, srcSheet.cell(i,2).value,
                srcSheet.cell(i,24).value, srcSheet.cell(i,13).value,
                srcSheet.cell(i,19).value, srcSheet.cell(i,17).value]
            values = sanitizeWorkarea(unsanitized)
            print(values)
            insertData(conn, 'dsw', values)
        if 'Svc' in srcSheet.cell(i,0).value:
            extract = True

def checkDate(conn, thisDate):
    """
    check the date for this report against processed reports
    return true if we have or false if we have not.
    need to do this against sql database
    """
    # todo add a cli flag to disable date check for when they break to report format
    query = '''SELECT EXISTS(SELECT 1 FROM totals WHERE date="{}");'''.format(thisDate)
    c = conn.cursor()
    c.execute(query)
    if c.fetchone()[0]:
        return True
        #return False
    else:
        return False

def getDate(srcSheet):
    #set the date for the report and check
    #if we have already processed this date
    datestring = srcSheet.cell(0,0).value
    tempDate = str.split(datestring)[7]
    #convert the yyyymmdd to yyyy-mm-dd
    reportDate = tempDate[6:10]+'-'+tempDate[0:2]+'-'+tempDate[3:5]
    return reportDate

def processDsw(file, database):
    # open the excel sheet for reading
    srcBook = xlrd.open_workbook(file_contents=file.read())
    srcSheet = srcBook.sheet_by_index(0)

    reportDate = getDate(srcSheet)

    # check if records already exist and then add records if not
    if checkDate(database, reportDate):
        return reportDate, "we have already processed " + reportDate
    else:
        extractDsw(srcSheet, database, reportDate)
        return reportDate, None

def main():
    # get filename and database rom cmdline
    parser = argparse.ArgumentParser()
    parser.add_argument("type")
    parser.add_argument("inFile")
    parser.add_argument("database")
    args = parser.parse_args()

    # open the file and create mmap object
    file = open(args.inFile, 'r')
    mmapfile = mmap.mmap(file.fileno(), length=0, access=mmap.ACCESS_READ)

    #open the database
    conn = openDatabase(args.database)
    if conn == None:
        sys.exit('database could not be opened, does it exist')

    if args.type == 'dsw':
        date, error = processDsw(mmapfile, conn)
        if not error:
            print(date)
        else:
            print(error)
    else:
        print('type not found or not entered')

if __name__ == '__main__':
    main()
