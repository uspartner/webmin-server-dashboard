#!/usr/bin/perl
# index.cgi - Server Dashboard: the health of the server and the buttons
require './server-panel-lib.pl';
&ReadParse();
&ui_print_header("The health of this server and direct buttons", "Server Dashboard", "", undef, 1, 1);

if (!-x $helper) {
	print "<p><b>The helper $helper is missing.</b> Install it first.</p>\n";
	print "</div>\n";
&ui_print_footer("/", "Webmin index");
	exit;
	}
my $att = &panel_info('attention') || {};
print &panel_style();
print "<div class='usp-panel'>\n";

# The address of a "look" or "fix" place: our own view, or a Webmin page if it is installed and allowed
sub att_url {
	my ($u) = @_;
	return '' if (!$u);
	return $u if ($u =~ /^view\.cgi\?what=\w+$/);
	my ($mod) = split(/\//, $u);
	return '' if (!&foreign_available($mod));
	return "$gconfig{'webprefix'}/$u";
	}
my $s = $att->{'status'} || {};

# 0. Needs your attention (only what a person must look at)
my @items = @{$att->{'items'} || []};
my @red = grep { $_->{'level'} eq 'bad' } @items;
my $bg = $config{'white_page'} ? (@red ? '#fdecea' : @items ? '#fff9e0' : '#f7f8f9') : (@red ? 'rgba(223,151,144,.14)' : @items ? 'rgba(227,201,106,.12)' : 'rgba(128,128,128,.08)');
my $bd = @red ? '#df9790' : @items ? '#e3c96a' : '#d9dde1';
print "<div style='border:1px solid $bd;border-left:5px solid $bd;background:$bg;border-radius:4px;padding:8px 12px;margin:6px 0 12px 0'>";
if (!@items) {
	print "<b style='font-size:15px'>All good: nothing needs your attention.</b>";
	}
else {
	print "<b style='font-size:15px'>Needs your attention: ".scalar(@items)."</b><ul style='margin:8px 0 0 0'>";
	foreach my $i ((grep { $_->{'level'} eq 'bad' } @items), (grep { $_->{'level'} ne 'bad' } @items)) {
		my $t = &light($i->{'level'}, ($i->{'level'} eq 'bad' ? 'NOW: ' : 'Soon: ').$i->{'text'});
		my @b;
		my $lk = &att_url($i->{'look'});
		push(@b, &panel_button($lk, "1. Look", "see the details", undef)) if ($lk);
		my ($fu, $fh) = @{$i->{'fix'} || []};
		my $fx = &att_url($fu);
		push(@b, &panel_button($fx, ($lk ? "2. " : "")."Fix it", $fh, undef)) if ($fx);
		my $how = $fh ? "<div class='how'>How: ".&html_escape($fh)."</div>" : "";
		print "<li style='margin:6px 0'>$t<div>".join("", @b)."</div>$how</li>";
		}
	print "</ul>";
	if (grep { $_->{'read'} && $_->{'level'} ne 'bad' } @items) {
		# only the yellow lines to READ (mails, answers); the red lines never go away by a click
		print "<form method='post' action='seen.cgi' style='margin:8px 0 0 0'>".
		      "<button type='submit' class='spb'>I have read these</button>".
		      "<span class='how' style='margin-left:8px'>Hides the lines about mails and answers until something new comes. Urgent (red) lines always stay.</span></form>";
		}
	}
print "<div style='font-size:12px;margin-top:6px'>Checked: ".&html_escape(scalar(localtime()))."</div></div>\n";

# 1. The health of the server
print &ui_table_start("This server: ".&html_escape($s->{'host'}), "width=100%", 2);
my $ld = $s->{'load'} ? $s->{'load'}->[0] : '?';
my $cpu = $s->{'cpus'} || 1;
print &ui_table_row("Running for", &html_escape($s->{'uptime_days'})." days");
print &ui_table_row("Work load (now)", ($ld < $cpu * 0.7 ? &light('good', "$ld - calm") : $ld < $cpu ? &light('watch', "$ld - busy") : &light('bad', "$ld - overloaded"))." ($cpu processors)");
my $m = $s->{'mem_used_pct'};
print &ui_table_row("Memory used", defined($m) ? ($m < 80 ? &light('good', "$m %") : $m < 92 ? &light('watch', "$m %") : &light('bad', "$m %"))." of $s->{'mem_gb'} GB" : '?');
my @d;
foreach my $x (@{$s->{'disks'} || []}) {
	my $p = $x->{'used_pct'};
	push(@d, &html_escape($x->{'mount'}).": ".($p < 80 ? &light('good', "$p % full") : $p < 90 ? &light('watch', "$p % full") : &light('bad', "$p % full"))." of $x->{'size_gb'} GB");
	}
print &ui_table_row("Disks", join("<br>", @d) || '?');
my @f = @{$s->{'failed_services'} || []};
print &ui_table_row("Services", @f ? &light('bad', scalar(@f)." stopped by an error: ".join(", ", @f)) : &light('good', "all running"));
my $b = $s->{'last_backup'};
print &ui_table_row("Last backup", !$s->{'backup_checked'} ? "not checked (to check it, fill <b>Where your backups are</b> in Module Config, the gear icon)" : $b ? ($b->{'hours_ago'} < 26 ? &light('good', "$b->{'hours_ago'} hours ago") : &light('bad', "$b->{'hours_ago'} hours ago"))." (".&html_escape($b->{'file'}).")" : &light('bad', "none found"));
print &ui_table_row("Updates waiting", $s->{'security_updates'} ? &light('bad', "$s->{'updates'} ($s->{'security_updates'} for security)") : $s->{'updates'} ? &light('watch', $s->{'updates'}) : &light('good', "none"));
print &ui_table_row("Restart needed", $s->{'reboot_needed'} ? &light('watch', "yes, after an update (choose a quiet moment)") : &light('good', "no"));
my $dn = &panel_info('domains') || {};
my @dl = map { !defined($_->{'days'}) ? &html_escape($_->{'domain'}).": date not found" :
	       ($_->{'days'} < ($config{'domain_bad'} || 7) ? &light('bad', "$_->{'domain'}: $_->{'days'} days") : $_->{'days'} < ($config{'domain_watch'} || 30) ? &light('watch', "$_->{'domain'}: $_->{'days'} days") : &light('good', "$_->{'domain'}: $_->{'days'} days")).
	       " (".&html_escape($_->{'expires'}).")" } @{$dn->{'domains'} || []};
print &ui_table_row("Domain names expire in", join("<br>", @dl) || "none to watch");
print &ui_table_row("Mail waiting to leave", $s->{'mail_queue'} ? &light('watch', $s->{'mail_queue'}) : &light('good', "none"));
print &ui_table_end();

# 1b. Internet use: the whole line (vnstat) and each site (Virtualmin counting, from the logs)
my $net = &panel_info('internet') || {};
my $sz = sub { my $v = $_[0] || 0; return $v >= 1073741824 ? sprintf("%.2f GB", $v / 1073741824) : $v >= 1048576 ? sprintf("%.0f MB", $v / 1048576) : sprintf("%.0f KB", $v / 1024); };
print &ui_table_start("Internet use", "width=100%", 2);
my $ln = $net->{'line'};
if ($ln) {
	my ($t, $y, $mo) = ($ln->{'today'} || {}, $ln->{'yesterday'} || {}, $ln->{'month'} || {});
	my @lt = localtime(); my $secs = $lt[2] * 3600 + $lt[1] * 60 + $lt[0] || 1;
	my $mbps = ($t->{'tx'} || 0) * 8 / $secs / 1000000;
	print &ui_table_row("Sent out today (upload)", $sz->($t->{'tx'})." (average ".sprintf("%.2f", $mbps)." Mbps)");
	print &ui_table_row("Received today", $sz->($t->{'rx'}));
	print &ui_table_row("Yesterday", $y->{'tx'} || $y->{'rx'} ? "sent ".$sz->($y->{'tx'}).", received ".$sz->($y->{'rx'}) : "counting since ".&html_escape($ln->{'since'}));
	print &ui_table_row("This month", "sent ".$sz->($mo->{'tx'}).", received ".$sz->($mo->{'rx'}));
	}
else {
	print &ui_table_row("The whole line", "not counted (install the program vnstat to count it)");
	}
my @st = @{$net->{'sites'} || []};
if (@st) {
	print &ui_table_row("Each site (today / yesterday / 30 days)", join("<br>", map { "<b>".&html_escape($_->{'site'})."</b>: ".$sz->($_->{'today'})." / ".$sz->($_->{'yesterday'})." / ".$sz->($_->{'days30'}) } @st));
	}
print &ui_table_end();

# 2. Look quickly (our own pages, they only read). The number = how many in the last 24 hours
my $n = $att->{'counts'} || {};
print "<div class='spg'>Look quickly (the numbers are for the last 24 hours)</div><div>\n";
print &panel_button("view.cgi?what=bots", "Bad bots blocked", "blocks in 24 hours, what they did, what they asked for", $n->{'bots'}, 'info');
print &panel_button("view.cgi?what=bots", "Blocked forever", "bad bots that asked for a secret file: blocked at the first try, for good (all, not only 24 hours)", $n->{'blocked_forever'}, 'info');
print &panel_button("view.cgi?what=complaints", "Complaints sent", "our letters to the owners of the bad bots", $n->{'reports'}, 'info');
print &panel_button("view.cgi?what=complaints", "Answers received", "answers to our complaints", $n->{'answers'}, 'watch');
print &panel_button("view.cgi?what=errors", "Errors", "real errors: web sites, system and mail", ($n->{'web_errors'} || 0) + ($n->{'system_errors'} || 0) + ($n->{'mail_failed'} || 0), 'watch');
print &panel_button("view.cgi?what=mail", "Mail received", "new mails in 24 hours", $n->{'mail_new'}, 'info');
print &panel_button("view.cgi?what=history", "Site History", "the last changes of the files of each site (recorded every hour)", undef, 'info') if (-d "/root/SiteHistory");
print "</div>\n";

# 3. Go directly to (the Webmin pages of each service); [module, page, label, help, number, kind]
my @groups = (
	[ "Security", [ ['report-bad-bots', '', 'Report Bad Bots', 'complaints sent in 24 hours', $n->{'reports'}, 'info'],
			['fail2ban', '', 'Fail2Ban', 'machines blocked right now', $n->{'blocked_now'}, 'info'],
			['firewalld', '', 'Firewall', 'the doors of the server'],
			['webminlog', '', 'Webmin Actions Log', 'changes made in Webmin in 24 hours', $n->{'webmin_actions'}, 'info'] ] ],
	[ "Logs", [ ['logviewer', '', 'System Logs', 'system errors in 24 hours', $n->{'system_errors'}, 'watch'] ] ],
	[ "Mail", [ ['mailboxes', '', 'Read Mail', 'new mails not read yet', $n->{'mail_unread'}, 'watch'],
		    ['postfix', 'mailq.cgi', 'Mail Queue', 'mails waiting to leave', $n->{'queue'}, 'watch'],
		    ['postfix', '', 'Postfix', 'mails that did not arrive or are delayed (24 hours)', $n->{'mail_failed'}, 'watch'],
		    ['spam', '', 'Spam Filter', 'mails put in spam in 24 hours', $n->{'spam'}, 'info'],
		    ['dovecot', '', 'Dovecot', 'the mailboxes server (IMAP, POP3)'] ] ],
	[ "Web sites", [ ['virtual-server', '', 'Virtualmin', 'real web site errors in 24 hours', $n->{'web_errors'}, 'watch'],
			 ['apache', '', 'Apache', 'the web server'],
			 ['bind8', '', 'DNS (BIND)', 'the name server'],
			 ['mysql', '', 'MariaDB', 'the databases'] ] ],
	[ "Server", [ ['init', '', 'Services', 'services stopped by an error', $n->{'failed'}, 'bad'],
		      ['package-updates', '', 'Software Updates', 'updates waiting', $n->{'updates'}, 'watch'],
		      ['cron', '', 'Scheduled Tasks', 'the daily tasks'],
		      ['at', '', 'Scheduled Commands', 'a job that runs ONCE at the time you choose'],
		      ['proc', '', 'Running Programs', 'what uses the processor'],
		      ['mount', '', 'Disks', 'the disks and partitions'],
		      ['smart-status', '', 'Disk Health', 'SMART: temperature, errors and age of each disk'],
		      ['backup-config', '', 'Backup of Settings', 'Webmin settings backups'],
		      ['updown', '', 'Upload and Download', 'send or get a file'] ] ],
	);
foreach my $g (@groups) {
	my $row = join('', map { &module_button(@$_) } @{$g->[1]});
	print "<div class='spg'>".&html_escape($g->[0])."</div><div>$row</div>\n" if ($row);
	}
print "<p style='font-size:12px;color:#5f6b75;margin-top:10px'>Colours are used only for warnings:<span class='spk' style='background:#fff5c7;border:1px solid #e3c96a'></span>needs your attention<span class='spk' style='background:#fde6e3;border:1px solid #df9790'></span>urgent. White = nothing to do.</p>\n";
&ui_print_footer("/", "Webmin index");