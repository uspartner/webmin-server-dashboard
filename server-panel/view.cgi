#!/usr/bin/perl
# view.cgi - Server Dashboard: one view (bots, complaints, errors or mail), it only reads
require './server-panel-lib.pl';
&ReadParse();
my $what = $in{'what'};
my %titles = ('bots' => 'The bad bots (last 24 hours)', 'complaints' => 'Complaints we sent',
	      'errors' => 'The errors (last 24 hours)', 'mail' => 'Mail received (last 24 hours)',
	      'history' => 'Site History (the last changes of each site)');
$titles{$what} || &error("Unknown view");
&ui_print_header(undef, $titles{$what}, "", undef, 0, 1);
my $o = &panel_info($what);
print &panel_style();
print "<div class='usp-panel'>\n";
if (!$o) {
	print "<p><b>No answer from $helper.</b></p>\n";
	print "</div>\n";
&ui_print_footer("index.cgi", "Server Dashboard");
	exit;
	}
sub e { return &html_escape(defined($_[0]) ? $_[0] : '') }
sub small_list {
	my ($title, $lines) = @_;
	return if (!$lines || !@$lines);
	print "<p><b>".&e($title)."</b></p><pre style='white-space:pre-wrap;font-size:12px;max-height:420px;overflow:auto'>";
	print &e($_)."\n" foreach (@$lines);
	print "</pre>\n";
	}

if ($what eq 'bots') {
	print &ui_table_start("In one look", "width=100%", 2);
	print &ui_table_row("Blocks", &e($o->{'blocks'})." blocks, ".&e($o->{'machines'})." different machines");
	print &ui_table_row("Blocked right now", &e($o->{'blocked_now'}));
	print &ui_table_row("Blocked forever", &e($o->{'blocked_forever'} || 0)." (asked for a secret file: blocked at the first try, for good)");
	my $pct = $o->{'visits'} ? sprintf("%.1f", 100 * $o->{'bot_visits'} / $o->{'visits'}) : 0;
	print &ui_table_row("Web visits", &e($o->{'visits'})." visits, ".&e($o->{'bot_visits'})." from the blocked machines ($pct %)");
	print &ui_table_row("Reports sent today", @{$o->{'reports'}} ? join("<br>", map { &e($_) } @{$o->{'reports'}}) : "none yet");
	print &ui_table_end();
	print &ui_columns_start(["Blocks", "What they did"], 100);
	print &ui_columns_row([&e($_->[0]), &e($_->[1])]) foreach (@{$o->{'what'}});
	print &ui_columns_end();
	my $max = 1; foreach (@{$o->{'hours'}}) { $max = $_ if ($_ > $max) }
	print "<p><b>Blocks by hour</b></p><div style='display:flex;align-items:flex-end;height:90px;gap:3px'>";
	for my $h (0..23) {
		my $n = $o->{'hours'}->[$h] || 0; my $px = int(80 * $n / $max) + 1;
		print "<div title='$h h: $n' style='width:20px;text-align:center;font-size:10px'><div style='height:${px}px;background:#4b5320'></div>$h</div>";
		}
	print "</div>\n";
	print &ui_columns_start(["Times", "What they asked for"], 100);
	print &ui_columns_row([&e($_->[0]), "<tt>".&e($_->[1])."</tt>"]) foreach (@{$o->{'asked'}});
	print &ui_columns_end();
	print &ui_columns_start(["Answer code", "Times"], 100);
	print &ui_columns_row([&e($_->[0]), &e($_->[1])]) foreach (@{$o->{'answers'}});
	print &ui_columns_end();
	print &ui_columns_start(["Visits", "Machine (IP)"], 100);
	print &ui_columns_row([&e($_->[0]), &e($_->[1])]) foreach (@{$o->{'top'}});
	print &ui_columns_end();
	}
elsif ($what eq 'complaints') {
	if (!$o->{'installed'}) { print "<p>Report Bad Bots is not installed on this server.</p>\n"; }
	else {
		print &ui_table_start("In one look", "width=100%", 2);
		print &ui_table_row("Mode", $o->{'mode'} eq 'send' ? "send (letters really go out)" : &e($o->{'mode'})." (no letter goes out)");
		print &ui_table_row("Reports", &e($o->{'total'})." in all, ".&e($o->{'today'})." today, ".&e($o->{'answered'})." answered");
		print &ui_table_end();
		my $rbb = &foreign_available('report-bad-bots');
		print "<p>Click a blue report number to read the letter we sent.</p>\n" if ($rbb);
		print &ui_columns_start(["Date", "Report", "Sent to", "Machines (IP)", "Answer"], 100);
		foreach my $r (@{$o->{'reports'}}) {
			my $tag = &e($r->{'tag'});
			$tag = "<a href='$gconfig{'webprefix'}/report-bad-bots/view.cgi?tag=".&urlize($r->{'tag'})."'>$tag</a>" if ($rbb && $r->{'copy'});
			$tag .= " (again)" if ($r->{'followup'});
			print &ui_columns_row([&e($r->{'date'}), $tag, &e($r->{'to'}), &e($r->{'ips'}), $r->{'answered'} ? "yes" : "-"]);
			}
		print &ui_columns_end();
		print "<h3>The answers we received</h3>\n";
		if (@{$o->{'answers'}}) {
			print &ui_columns_start(["Date", "Report", "From", "Subject"], 100);
			print &ui_columns_row([&e($_->{'date'}), &e($_->{'tag'}), &e($_->{'from'}), &e($_->{'subject'}).($_->{'bounce'} ? " (could not be delivered)" : "")]) foreach (@{$o->{'answers'}});
			print &ui_columns_end();
			}
		else { print "<p>No answer yet.</p>\n"; }
		}
	}
elsif ($what eq 'errors') {
	print "<p>Errors caused by bots (asking for files that do not exist) and by our own automatic checks are only counted. The real errors are shown.</p>\n";
	print &ui_columns_start(["Log file", "Real errors", "Bots or our own checks"], 100);
	foreach my $f (@{$o->{'files'}}) {
		print &ui_columns_row(["<tt>".&e($f->{'file'})."</tt>", $f->{'real'} ? &light('watch', $f->{'real'}) : &light('good', 0), &e($f->{'bots'})]);
		}
	print &ui_columns_end();
	foreach my $f (@{$o->{'files'}}) { &small_list("Last real errors in $f->{'file'}", $f->{'last'}) if ($f->{'real'}); }
	print "<p><b>System errors:</b> ".($o->{'system'} ? &light('watch', $o->{'system'}) : &light('good', 0))."</p>\n";
	&small_list("Last system errors", $o->{'system_last'});
	print "<p><b>Mails that did not arrive or are delayed:</b> ".($o->{'mail'} ? &light('watch', $o->{'mail'}) : &light('good', 0)).
	      " (and ".&e($o->{'mail_noise'})." warnings from strangers knocking badly, only counted)</p>\n";
	&small_list("Last mail errors", $o->{'mail_last'});
	}
elsif ($what eq 'mail') {
	print &ui_table_start("In one look", "width=100%", 2);
	print &ui_table_row("Delivered here", &e($o->{'delivered_here'}));
	print &ui_table_row("Sent out", &e($o->{'sent_out'}));
	print &ui_table_row("Refused at the door", &e($o->{'refused'}));
	print &ui_table_row("Bounced / delayed", &e($o->{'bounced'})." / ".&e($o->{'deferred'}));
	print &ui_table_row("Waiting to leave", &e($o->{'queue'}));
	print &ui_table_end();
	foreach my $b (@{$o->{'boxes'}}) {
		print "<h3>".&e($b->{'box'})."</h3><p>".&e($b->{'day'})." new in 24 hours, ".&e($b->{'unread'})." not read, ".&e($b->{'spam'})." in spam</p>\n";
		next if (!@{$b->{'last'}});
		print &ui_columns_start(["Date", "From", "Subject"], 100);
		print &ui_columns_row([&e($_->[0]), &e($_->[1]), &e($_->[2])]) foreach (@{$b->{'last'}});
		print &ui_columns_end();
		}
	}
elsif ($what eq 'history') {
	if (!$o->{'installed'}) { print "<p>Site History is not installed on this server.</p>\n"; }
	else {
		print "<p>Every hour, Site History records what changed in the files of each site (private, kept in /root/SiteHistory). ".
		      "To put back a file as it was, use <b>Command Shell</b> (or SSH) and type:<br>".
		      "<tt>usp-site-history restore SITE FILE RECORD</tt> (the record is the short code below). The file of now is saved first.</p>\n";
		foreach my $s (@{$o->{'sites'}}) {
			print "<h3>".&e($s->{'site'})." <span style='font-weight:normal;font-size:13px'>(".&e($s->{'records'})." records)</span></h3>\n";
			print &ui_columns_start(["Record", "When and how many", "Files"], 100);
			foreach my $r (@{$s->{'last'}}) {
				my $fl = join("<br>", map { &e($_->[0]).": <tt>".&e($_->[1])."</tt>" } @{$r->{'files'}});
				$fl .= "<br>... and ".&e($r->{'more'})." more" if ($r->{'more'});
				print &ui_columns_row(["<tt>".&e($r->{'id'})."</tt>", &e($r->{'what'}), $fl]);
				}
			print &ui_columns_end();
			}
		}
	}
print "</div>\n";
&ui_print_footer("index.cgi", "Server Dashboard");
