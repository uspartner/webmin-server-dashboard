#!/usr/bin/perl
# uninstall.pl - runs when the plugin is deleted in Webmin: removes the 10-minute task and the small memory file
require 'server-panel-lib.pl';

sub module_uninstall
{
unlink("/etc/cron.d/server-panel-alert");
unlink("/var/lib/server-panel/alert.json");
rmdir("/var/lib/server-panel");
}

1;