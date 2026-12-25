#!/usr/bin/perl
# Server Dashboard: the button "I have read these" (hides the yellow lines about mails and answers until something new comes)
require './server-panel-lib.pl';
&ReadParse();
&error("Use the button on the Server Dashboard") if ($ENV{'REQUEST_METHOD'} ne 'POST');
&error("The helper program is missing") if (!-x $helper);
&backquote_command("$helper seen 2>/dev/null");
&webmin_log("seen");
&redirect("");
