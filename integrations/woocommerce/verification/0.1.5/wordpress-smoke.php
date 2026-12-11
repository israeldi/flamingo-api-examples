<?php
// Run via wp eval-file on a fresh disposable QA site only.
if (!defined('WP_CLI') || !WP_CLI || !defined('WP_DEBUG') || !WP_DEBUG || !defined('WP_HTTP_BLOCK_EXTERNAL') || !WP_HTTP_BLOCK_EXTERNAL || !defined('DISABLE_WP_CRON') || !DISABLE_WP_CRON) { throw new RuntimeException('Isolated WP-CLI with debugging, HTTP and cron guards required.'); }
global $wpdb;
if (DB_HOST !== '127.0.0.1:33306' || DB_NAME !== 'shelfrelay_qa' || $wpdb->prefix !== 'srqa_') {
    throw new RuntimeException('Wrong disposable QA database host, name or table prefix.');
}
if (get_option('siteurl') !== 'http://shelfrelay.test' || get_option('home') !== 'http://shelfrelay.test') {
    throw new RuntimeException('Wrong disposable QA siteurl or home option.');
}
if (!class_exists('ShelfRelay') || !class_exists('WooCommerce') || SHELFRELAY_VERSION !== '0.1.5') { throw new RuntimeException('Wrong activated plugins/version.'); }
$passed = 0;
$srqa_expect = static function ($ok, $description) use (&$passed, $wpdb) {
    if (!$ok || $wpdb->last_error !== '') { throw new RuntimeException($description . ' failed: ' . $wpdb->last_error); }
    $passed++;
    echo "PASS: $description\n";
};
$jobs = $wpdb->prefix . 'shelfrelay_jobs';
$items = $wpdb->prefix . 'shelfrelay_items';
$states = $wpdb->prefix . 'shelfrelay_states';
$schema = [];
foreach ([$jobs, $items, $states] as $table) {
    $schema[$table] = $wpdb->get_row($wpdb->prepare('SHOW CREATE TABLE %i', $table), ARRAY_N);
    $srqa_expect(is_array($schema[$table]) && count($schema[$table]) === 2, 'Activated table ' . $table);
    $srqa_expect((int) $wpdb->get_var($wpdb->prepare('SELECT COUNT(*) FROM %i', $table)) === 0, 'Fresh empty table ' . $table);
}
$srqa_expect(get_option('shelfrelay_db_version') === '0.1.5', 'Database version 0.1.5');
$settings = get_option('shelfrelay_settings');
$srqa_expect(is_array($settings) && empty($settings['api_key']) && empty($settings['source_secret']) && empty($settings['consent']) && empty($settings['schedule_enabled']), 'No credentials, consent or recurring sync');
ShelfRelay::activate();
foreach ($schema as $table => $before) {
    $srqa_expect($wpdb->get_row($wpdb->prepare('SHOW CREATE TABLE %i', $table), ARRAY_N) === $before, 'Repeat activation preserves schema ' . $table);
}
$instance = ShelfRelay::instance();
$append = new ReflectionMethod(ShelfRelay::class, 'append_history');
$stateRead = new ReflectionMethod(ShelfRelay::class, 'state');
$policyHash = new ReflectionMethod(ShelfRelay::class, 'policy_hash');
$now = '2026-01-02 12:00:00';
$source = 'fixture-source-a';
$key = static fn($s) => hash('sha256', $s);
$fixture = [
    [$source, '9780000000001', 'old', '2026-01-01'],
    [$source, '9780000000002', 'current', '2026-01-02'],
    [$source, '9780000000003', 'covered-by-isbn', '2026-01-01'],
    [$source, '9780000000004', 'covered-by-key', '2026-01-01'],
    ['fixture-source-b', '9780000000005', 'different-source', '2026-01-01'],
];
foreach ($fixture as [$src, $isbn, $ref, $day]) {
    $srqa_expect($wpdb->insert($states, [
        'source_id'=>$src, 'record_key'=>$key($ref), 'record_reference'=>$ref, 'isbn'=>$isbn,
        'product_id'=>0, 'xml'=>'<Product/>', 'source_hash'=>$key($ref . '-source'),
        'checked_on'=>$day, 'updated_at'=>$now,
    ]) === 1, 'Insert synthetic history ' . $ref);
}
$retrieved = $stateRead->invoke($instance, $source, '9780000000001');
$srqa_expect(($retrieved['record_key'] ?? '') === $key('old'), 'Actual state() lookup');
$policy = ['as_of'=>'2026-01-02', 'market_country'=>'US'];
foreach ([false, true] as $changed) {
    $id = wp_generate_uuid4();
    $job = [
        'id'=>$id, 'source_id'=>$source, 'settings_hash'=>$key('settings'), 'status'=>'normalizing',
        'file_path'=>'', 'record_cursor'=>0, 'total'=>2, 'policy'=>wp_json_encode($policy),
        'message'=>'Synthetic history test', 'created_at'=>$now, 'updated_at'=>$now,
    ];
    $srqa_expect($wpdb->insert($jobs, $job) === 1, 'Insert fixture job');
    $pos = 0;
    foreach ([['9780000000003', $key('different-key')], ['9780000000099', $key('covered-by-key')]] as [$isbn, $recordKey]) {
        $srqa_expect($wpdb->insert($items, [
            'job_id'=>$id, 'position'=>$pos++, 'status'=>'preview', 'xml'=>'<Product/>',
            'result'=>'', 'baseline_hash'=>'', 'record_key'=>$recordKey, 'isbn'=>$isbn, 'message'=>'fixture'
        ]) === 1, 'Insert covered record');
    }
    update_option('shelfrelay_applied_policy_hash', $changed ? $key('different-policy') : $policyHash->invoke($instance, $policy));
    $srqa_expect($append->invoke($instance, $job, ['source_id'=>$source]) === true, 'Actual append_history() queues retained rows');
    $got = $wpdb->get_col($wpdb->prepare("SELECT isbn FROM %i WHERE job_id=%s AND origin='history' ORDER BY position", $items, $id));
    $expected = $changed ? ['9780000000001', '9780000000002'] : ['9780000000001'];
    $srqa_expect($got === $expected, $changed ? 'Changed policy queues old and current; excludes covered and other-source rows' : 'Unchanged policy queues only older; excludes covered and other-source rows');
    $total = (int) $wpdb->get_var($wpdb->prepare('SELECT total FROM %i WHERE id=%s', $jobs, $id));
    $srqa_expect($total === 2 + count($expected), 'Actual update_job() persists correct total');
}
echo 'SHELFRELAY_NATIVE_SMOKE_PASS ' . $passed . ' assertions; WordPress ' . get_bloginfo('version') . '; WooCommerce ' . WC_VERSION . '; PHP ' . PHP_VERSION . '; database ' . $wpdb->db_server_info() . "\n";
