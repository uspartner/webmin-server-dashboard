#!/usr/bin/perl
# postinstall.pl - runs once when Webmin installs the plugin: makes the helper runnable and adds the 10-minute task
# of the urgent warnings (it only sends mail when the setting alert_to is filled in).
require 'server-panel-lib.pl';

sub module_install
{
my $h = "$module_root_directory/server-panel-info";
chmod(0755, $h) if (-e $h);
my $cron = "/etc/cron.d/server-panel-alert";
if (-d "/etc/cron.d") {
	&open_tempfile(CRON, ">$cron", 0, 1);
	&print_tempfile(CRON, "# Server Dashboard (Webmin plugin): urgent warnings by mail, see the setting alert_to\n");
	&print_tempfile(CRON, "*/10 * * * * root $h alert >/dev/null 2>&1\n");
	&close_tempfile(CRON);
	chmod(0644, $cron);
	}
}

1;