<?php

session_start();
require_once('ifa.inc.php');

if (!ADMIN) {
    http_response_code(403);
    exit;
}

$q = $_REQUEST["q"];

function get_meet_table() {
    global $db;
    $out = "";

    $res = $db->prepare('SELECT * FROM tanar');
    $res->execute();
    $tanarok = $res->fetchAll(PDO::FETCH_ASSOC);
    $out .= "<table>\n";
    foreach ($tanarok as $tanar) {
        $out .= "  <tr><td class='meetlink'>";
        $out .= "<a href='" . $tanar['meet'] . "'>" . $tanar['meet'] . "</a>\n";
        $out .= "</td><td>";
        $out .= $tanar['tnev'];
        $out .= "</td></tr>";
    }
    $out .= "</table>\n";
	return $out;
}

function toggle_online() {
    global $db, $FA;
    $new_online = 1 - $FA->online;

    $q = "UPDATE Admin SET online=$new_online WHERE id=" . fid;

    if ( $db->query($q) ) {
        Ulog(0, $q);
    }
    else {
        Ulog($user->id, "Légy került a levesbe: $q!");
    }

    $data = $new_online==1 ? '(ONLINE)' : '';
    return $data;
}

switch ($q) {
    case('meet'):
        print get_meet_table();
        break;
    case('online'):
        print toggle_online();
        break;
}

?>
