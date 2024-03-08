#!/bin/bash

DB=ifa.db
SQL=local.sql

curl -s https://www.szepi.hu/tanaraink \
	| egrep '(/tanar/|^[^<].*@|https?://meet)' \
	| tr -d '\r\n' \
	| sed 's,</a></p>,</a></p>\n,g' \
	| sed 's+.*>\(.*\)</a>\(.*@.*\)<p><a href="\(.*\)".*+\2,\1,\3+' \
> meet.csv

# Utána:
# awk -F, '{ print "UPDATE Tanar SET meet=\"" $3 "\" WHERE emil=\"" $1 "\";" }' meet.csv

