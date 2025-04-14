#!/usr/bin/python3

# Összehasonlítja a KIR és az ifa.db aktuális névsorát

import sys
base_dir = '/usr/local/google/'
sys.path.append(base_dir)

import sqlite3
import utils
import hashlib
import configuration

config = configuration.config
DB = '../db/ifa.db'

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Az ifa.db diákok adatai
diak_db = {} # {'d12a-Pumpa Pál': 2001, ... }
q = "SELECT oszt || '-' || dnev, id FROM Diak_base"
for row in cur.execute(q):
    diak_db[row[0]] = row[1]

# Az aktuális (KIR) diákok adatai
diak_kir = {} # {'d12a-Pumpa Pál': '12345678901', ... }
for row in open('%s/%s/%s' % (base_dir, configuration.stanev, config['kir'])):
    oid, vnev, knev, osztaly = row.strip().split(',')
    o = utils.Osztaly(osztaly, upper=True)
    nev = vnev + ' ' + knev
    diak_kir[o.oszt + '-' + nev] = {'nev': nev, 'oszt': o.oszt, 'oid': oid}

A = set(diak_db)
B = set(diak_kir)

print('sqlite3', DB)
print('PRAGMA foreign_keys=ON;')
# Ezek csak az SQL-ben vannak, törölhetők
for nev in A-B:
    print('DELETE FROM Diak_base WHERE id=%s; -- %s' % (diak_db[nev], nev))

# Az új diákokat föl kell venni
i = max(diak_db.values())
for nev in B-A:
    i += 1
    d = diak_kir[nev]
    digest = hashlib.sha256(d['oid'].encode('utf-8')).hexdigest()
    print("INSERT INTO 'Diak_base' VALUES (%s, '%s', '%s', '%s');" % (i, digest, d['nev'], d['oszt']))

