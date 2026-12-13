import psycopg
import config

try:
    pgconnect = psycopg.connect(dbname=config.dbname, user=config.dbusername,
                                password=config.dbpassword, host='pg.cf.net', port=config.dbport)
except:
    print("no connection")

cur = pgconnect.cursor()