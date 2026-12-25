# server-panel-lib.pl - Server Dashboard for Webmin, by USPartner.ca
BEGIN { push(@INC, ".."); };
use WebminCore;
use JSON::PP;
&init_config();

# The helper is in the folder of the plugin (older installs: /usr/local/sbin)
our $helper = -x "$module_root_directory/server-panel-info" ? "$module_root_directory/server-panel-info" : "/usr/local/sbin/server-panel-info";

# Runs the helper (it only reads) and gives back its answer
sub panel_info {
	my ($what) = @_;
	$what =~ /^(status|attention|bots|errors|mail|complaints|internet|history|domains)$/ || return undef;
	return undef if (!-x $helper);
	my $out = &backquote_command("$helper $what 2>/dev/null");
	return eval { JSON::PP->new->utf8(0)->decode($out) };
}

# The look of the buttons: the colour says what to do
#   white = nothing to do (information only), soft yellow = needs your attention, soft red = urgent (colour only for warnings)
# The page background: white (Module Config: white_page = 1) or the background of the theme (0, the default)
our $white_css = <<'EOF';
html body,html body .container-fluid,html body .panel,html body .panel-default,html body .panel-body,html body .panel-heading,html body .panel-footer,html body .ui_form,html body #headln2l,html body #headln2r,html body #headln2c{background:#fff !important;color:#2b2f33 !important;border-color:#d9dde1 !important}
html body .panel-heading *,html body .panel-body > h1,html body h1,html body .ui_subheading,html body #headln2c *{color:#2b2f33 !important}
html body .btn-default:not(.spb){background:#fff !important;color:#2b2f33 !important;border-color:#c8ccd0 !important}
.usp-panel{background:#fff !important;color:#2b2f33 !important;padding:10px 12px;border-radius:4px}
html body .usp-panel table,html body .usp-panel tbody,html body .usp-panel tr{background:#fff !important}
html body .usp-panel td,html body .usp-panel th{background:#fff !important;color:#2b2f33 !important;border-color:#d9dde1 !important}
html body .usp-panel thead th,html body .usp-panel thead td,html body .usp-panel .ui_table_head,html body .usp-panel .panel-heading{background:#f5f6f7 !important;color:#2b2f33 !important;border-color:#d9dde1 !important}
html body .usp-panel .panel,html body .usp-panel .table-responsive{background:#fff !important;border-color:#d9dde1 !important}
html body .usp-panel p,html body .usp-panel li,html body .usp-panel h3,html body .usp-panel pre,html body .usp-panel tt{color:#2b2f33}
html body .usp-panel pre{background:#f7f8f9 !important;border-color:#d9dde1 !important}
html body .usp-panel a{color:#1f5fa8}
EOF

sub panel_style {
	return "<style>
.spb{display:inline-flex;align-items:center;gap:8px;margin:3px 4px 3px 0;padding:5px 10px;border:1px solid #c8ccd0;border-radius:4px;
background:#fff;color:#2b2f33 !important;text-decoration:none !important;font-size:13px;line-height:18px}
.spb:hover{filter:brightness(0.96)}
.spb:focus{outline:2px solid #1f5fa8;outline-offset:1px}
.spb.g{background:#fff;border-color:#c8ccd0;color:#2b2f33 !important}
.spb.lg{background:#fff;border-color:#c8ccd0;color:#2b2f33 !important}
.spb.bl{background:#fff5c7;border-color:#e3c96a;color:#5e4c12 !important}
.spb.r{background:#fde6e3;border-color:#df9790;color:#8a2f2a !important}
.spn{min-width:22px;padding:0 6px;border-radius:9px;font-size:12px;font-weight:bold;text-align:center;background:#eef0f2;color:#3b4248}
.spb.bl .spn{background:#f3e09a;color:#5e4c12}.spb.r .spn{background:#f4c9c4;color:#8a2f2a}
.spg{font-size:12px;font-weight:bold;color:#5f6b75;margin:10px 0 2px 0}
.spk{display:inline-block;width:11px;height:11px;border-radius:2px;vertical-align:-1px;margin:0 3px 0 8px}
.how{font-size:12px;opacity:.8;margin:1px 0 0 2px}
.usp-panel{overflow-x:auto}
.usp-panel td,.usp-panel th{overflow-wrap:break-word;word-break:normal;min-width:130px}
.usp-panel table{min-width:100%}
".($config{'white_page'} ? $white_css : "")."</style>\n".&col_resize_js();
}

# Every table with more than 1 column: put the mouse on a line between 2 columns, hold a mouse
# button, move left or right, let go: it stays (like the File Explorer of Windows). The script is usp-columns.js.
sub col_resize_js {
	my $js = &read_file_contents("$module_root_directory/usp-columns.js");
	return $js ? "<script>$js</script>\n" : "";
	}

# A button. $count: undef = no number (plain white); $kind: 'info', 'watch' or 'bad' (what a number above 0 means)
sub panel_button {
	my ($url, $label, $help, $count, $kind) = @_;
	my ($n, $c) = ('', '');
	if (defined($count)) {
		$c = !$count ? ' g' : $kind eq 'bad' ? ' r' : $kind eq 'watch' ? ' bl' : ' lg';
		$n = "<span class='spn'>".&html_escape($count)."</span>";
		}
	return "<a class='spb$c' href='".&html_escape($url)."' title='".&html_escape($help)."'>".&html_escape($label)."$n</a>";
}
# The button of another Webmin page, only if it is installed and allowed
sub module_button {
	my ($mod, $page, $label, $help, $count, $kind) = @_;
	return '' if (!&foreign_available($mod));
	return &panel_button("$gconfig{'webprefix'}/$mod/$page", $label, $help, $count, $kind);
}

# A small coloured word: good, watch or bad
sub light {
	my ($level, $text) = @_;
	my %c = $config{'white_page'} ? ('watch' => '#8a6d2a', 'bad' => '#a8453f') : ('watch' => '#e3c96a', 'bad' => '#ef9a92');
	return "<b>".&html_escape($text)."</b>" if ($level eq 'good');
	return "<b style='color:$c{$level}'>".&html_escape($text)."</b>";
}

1;
