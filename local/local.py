#!/usr/bin/env python3

"""
Elkészíti a "local.sql"-t, felhasználva a
- g/tanév/KIR-tanar.csv
- utils -> osztalyfonok
- diak-jelszo.csv
fájlokat. Az első kettő a google könyvárban van,
a "diak-jelszo.csv"-t az uj-diak-jelszo.py generálja.
- meet.csv
"""

import sys
base_dir = '/usr/local/google/' # innen jön az utils
sys.path.append(base_dir)

import hashlib
import utils
import os.path
import configuration
from subprocess import run

config = configuration.config
LOCAL = 'local.sql'

# ha már van "local.sql", akkor kilépünk
if os.path.isfile(LOCAL):
    print('Töröld a %s filet!' % LOCAL)
    sys.exit()

meets = {}
# ID=1SoAgND9_R_qu_p8Mk8-XIDka2sF6iQ3jsOnbDf_ZdC8
# gam user szasz.imre get drivefile $ID format csv targetfolder . targetname - | awk -F, '/@.*meet/{ print $2 "," $3 }' > meet.csv
for sor in open('meet.csv'):
    email, name, meet = map(str.strip, sor.split(','))
    if meet.startswith('meet'):
        meet = 'https://' + meet
    meets[email] = meet

i = 1000
tanarok = []
tanar = {} # oid -> id összerendelés
sorok = (open(base_dir + '%d/KIR-tanar.csv' % configuration.tanev)).readlines() + open('KIR-tanar-add.csv').read().splitlines()
for sor in sorok:
    i += 1
    oid, vnev, knev = sor.strip().split(',')
    tanar[oid] = i
    nev = vnev + ' ' + knev
    email = utils.get_email(oid)
    meet = meets.get(email, '')
    if meet == '':
        try:
            meet = meets.get(email.replace('szeged.', ''), '') # Van, hogy az email-cím ...@piarista.hu
        except AttributeError:
            print(f'{sor.strip().split(",")}\n - elment, de még benne van: KIR-tanar.csv\n - vagy nincs rendben az oktatási azonosítója.')
            sys.exit()
    tanarok.append("INSERT INTO 'Tanar' VALUES (%s, NULL, '%s', '%s', '%s');" % (i, email, nev, meet))

osztalyok = []
for fonok in utils.osztalyfonok:
    fonok['osztaly'] = utils.Osztaly(fonok['oszt']).osztaly
    fonok['id'] = tanar[fonok['fonok']]
    osztalyok.append("INSERT INTO 'Osztaly' VALUES ('%(oszt)s', '%(osztaly)s', %(id)s);" % fonok)

i = 2000
diakok = []
for sor in open('%s/%s/%s' % (base_dir, configuration.stanev, config['kir'])):
    i += 1
    d = sor.strip().split(',')
    oid, vnev, knev, osztaly = tuple(d)
    nev = vnev + ' ' + knev
    o = utils.Osztaly(osztaly, upper=True)
    digest = hashlib.sha256(oid.encode('utf-8')).hexdigest()
    diakok.append("INSERT INTO 'Diak_base' VALUES (%s, '%s', '%s', '%s');" % (i, digest, nev, o.oszt))

with open(LOCAL, 'w') as out:
    print('PRAGMA foreign_keys=ON;\nBEGIN TRANSACTION;', file=out)
    print(file=out)
    print('\n'.join(tanarok), file=out)
    print(file=out)
    print('\n'.join(osztalyok), file=out)
    print(file=out)
    print('\n'.join(diakok), file=out)
    print(file=out)
    print('END TRANSACTION;', file=out)

DB = 'ifa.db'

if os.path.exists(DB):
    os.remove(DB)
ADMINPW = open('admin.password').read().strip()
SQL = open('schema.sql').read().replace('#ADMINPW#', ADMINPW)
SQL += open('local.sql').read()
SQL += "INSERT INTO Admin VALUES (0, '2000-01-01', 192, 228, 2, '2000-01-01 08:00', '3000-01-01 12:00', 0);"
run(['sqlite3', DB], input=SQL, text=True)
run(['chmod', '660', DB])
run(['sudo', 'chgrp', 'www-data', DB])

print('Utána az ifa.db-t át kell rakni a "db" mappába!')
