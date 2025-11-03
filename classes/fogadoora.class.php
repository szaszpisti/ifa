<?php
/*
 *   Ez a fájl az IFA (Iskolai Fogadóóra Adminisztráció) csomag része,
 *   This file is part of the IFA suite,
 *   Copyright 2004-2005 Szász Imre.
 *
 *   Ez egy szabad szoftver; terjeszthető illetve módosítható a GNU
 *   Általános Közreadási Feltételek dokumentumában leírtak -- 2. vagy
 *   későbbi verzió -- szerint, melyet a Szabad Szoftver Alapítvány ad ki.
 *
 *   This program is free software; you can redistribute it and/or
 *   modify it under the terms of the GNU General Public License
 *   as published by the Free Software Foundation; either version
 *   2 of the License, or (at your option) any later version.
 */

/**
 * @file fogadoora.class.php
 *
 * Fogadóóra osztály
 */

require_once('ifa.inc.php');

/**
 * @class Fogadoora
 *
 * Az időponttal kapcsolatos változókat tartalmazza, *dátum* és *string* formában is
 */
class Fogadoora {

    /**
     * - id, datum, kezd, veg, tartam, valid_kezd, valid_veg - az adatbázisból
     * - valid    Ha bejelentkezési időszak van -- különben csak az admin éri el
     * - IDO_min  a kiírást ennél a páros időpontnál kell kezdeni
     * - IDO_max  ezt a páros időpontot már nem kell kiírni
     * - datum_str, valid_kezd_str, valid_veg_str: az idők stringben
     */
    function __construct() {
        global $db;

        // beolvassuk az legnagyobb id sorát, az éppen aktuális fogadóórát
        $row = $db->query("SELECT * FROM Admin ORDER BY id DESC LIMIT 1;")->fetch(PDO::FETCH_ASSOC);

        // az adatbázis sor minden mezőjét beemeljük
        foreach($row as $key => $value) {
            $this->$key = $value;
        }

        $formatter = new IntlDateFormatter('hu_HU', IntlDateFormatter::LONG, IntlDateFormatter::SHORT, 'Europe/Budapest');

        $formatter->setPattern('yyyy. MMM d., EEEE');
        $this->datum_str = $formatter->format(strtotime($this->datum));

        $formatter->setPattern('yyyy. MMM d., EEEE HH:mm');
        $this->valid_kezd_str = $formatter->format(strtotime($this->valid_kezd));
        $this->valid_veg_str = $formatter->format(strtotime($this->valid_veg));

        $formatter->setPattern('yyyy-MM-dd HH:mm:ss');
        $maiDatum = $formatter->format(time());

        $this->valid = ( ($this->valid_kezd <= $maiDatum) && ($maiDatum <= $this->valid_veg) );

        try { $res = $db->query("SELECT min(ido) AS min, max(ido) AS max FROM Fogado WHERE fid=" . $this->id);
        } catch (PDOException $e) { echo $e->getMessage(); }

        $Idoszak = $res->fetch(PDO::FETCH_ASSOC);
        $this->IDO_min = $Idoszak['min']-($Idoszak['min']%2);
        $this->IDO_max = $Idoszak['max']-($Idoszak['max']%2)+2;

    }
}

?>
