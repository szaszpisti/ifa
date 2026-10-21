#!/bin/bash

# Letölti a honlapról a tanárlistát, ebből kigyűjti a tanárokhoz tartozó meeteket,
# és egy CSV-t készít belőle, soronként "email,név,meet" formában"

TANARAINK=$( curl -s https://www.szepi.hu/tanaraink )
if egrep 'https?://meet' $TANARAINK; then
	echo $TANARAINK \
	| egrep '(/tanar/|^[^<].*@|https?://meet)' \
	| tr -d '\r\n' \
	| sed 's,</a></p>,</a></p>\n,g' \
	| sed 's+.*>\(.*\)</a>\(.*@.*\)<p><a href="\(.*\)".*+\2,\1,\3+' \
	> meet.csv
else
	> meet.csv
fi

# Utána:
# awk -F, '{ print "UPDATE Tanar SET meet=\"" $3 "\" WHERE emil=\"" $1 "\";" }' meet.csv

