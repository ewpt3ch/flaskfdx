# flaskfdx

## fedex business analysis webapp

Converts daily report excel files and inserts into an SQLite database using a python ETL pipline. Displays stops and packages for the last 7 days by route and driver. Compares current data to historical information.

## Technology stack

- Flask
- SQLite
- xlrd - an excel .xls parsing library
- uWSGI - web server
- Pytest
