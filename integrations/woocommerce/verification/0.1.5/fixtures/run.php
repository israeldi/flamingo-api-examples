<?php
/** Temporary isolated QA only. Never included in the distributed plugin. */
require '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';
wp_set_current_user(1);
header('Content-Type: application/json');
$qa_mode = ($_GET['mode'] ?? '') === 'baseline' ? 'baseline' : 'candidate';
$qa_results = array();
$qa_notices = array();
$qa_php_errors = array();
add_action('doing_it_wrong_run', function ($function, $message, $version) use (&$qa_notices) {
    $qa_notices[] = array('function' => $function, 'message' => wp_strip_all_tags($message), 'since' => $version);
}, 10, 3);
set_error_handler(function ($level, $message, $file, $line) use (&$qa_php_errors) {
    $qa_php_errors[] = array('level' => $level, 'message' => $message, 'file' => $file, 'line' => $line);
    return false;
});
function qa_assert($condition, $message) { if (!$condition) { throw new RuntimeException($message); } }
function qa_test($name, $callback) {
    global $qa_results, $wpdb;
    try { $detail = $callback(); qa_assert($wpdb->last_error === '', 'wpdb error: ' . $wpdb->last_error); $qa_results[] = array('name' => $name, 'passed' => true, 'detail' => $detail); }
    catch (Throwable $error) { $qa_results[] = array('name' => $name, 'passed' => false, 'error' => $error->getMessage()); }
}
function qa_call($name, ...$arguments) {
    $method = new ReflectionMethod(ShelfRelay::class, $name);
    $method->setAccessible(true);
    return $method->invoke(ShelfRelay::instance(), ...$arguments);
}
function qa_job($id, $status = 'normalizing', $extra = array()) {
    global $wpdb;
    $settings = ShelfRelay::instance()->settings();
    $row = array_merge(array('id' => $id, 'source_id' => $settings['source_id'], 'settings_hash' => qa_call('settings_hash', $settings),
        'status' => $status, 'auto_apply' => 0, 'allow_existing' => 0, 'file_path' => '', 'record_cursor' => 0, 'total' => 0,
        'policy' => wp_json_encode(qa_call('policy', $settings)), 'history_added' => 1, 'message' => 'Fictional local QA job',
        'created_at' => gmdate('Y-m-d H:i:s'), 'updated_at' => gmdate('Y-m-d H:i:s')), $extra);
    qa_assert($wpdb->insert($wpdb->prefix . 'shelfrelay_jobs', $row) === 1, 'Job insert failed: ' . $wpdb->last_error);
    return qa_read_job($id);
}
function qa_read_job($id) {
    global $wpdb;
    return $wpdb->get_row($wpdb->prepare('SELECT * FROM %i WHERE id=%s', $wpdb->prefix . 'shelfrelay_jobs', $id), ARRAY_A);
}
function qa_item($job, $position, $status, $extra = array()) {
    global $wpdb;
    $row = array_merge(array('job_id' => $job, 'position' => $position, 'status' => $status, 'xml' => '', 'result' => '',
        'baseline_hash' => '', 'record_key' => '', 'isbn' => '', 'product_id' => 0, 'attempts' => 0, 'origin' => 'feed', 'message' => 'Fictional QA item'), $extra);
    qa_assert($wpdb->insert($wpdb->prefix . 'shelfrelay_items', $row) === 1, 'Item insert failed: ' . $wpdb->last_error);
    return (int) $wpdb->insert_id;
}
function qa_state($source, $isbn, $reference, $date, $extra = array()) {
    global $wpdb;
    $row = array_merge(array('source_id' => $source, 'record_key' => hash('sha256', $reference), 'record_reference' => $reference,
        'isbn' => $isbn, 'product_id' => 0, 'xml' => '<Product><RecordReference>' . $reference . '</RecordReference></Product>',
        'source_hash' => hash('sha256', $reference), 'checked_on' => $date, 'updated_at' => gmdate('Y-m-d H:i:s')), $extra);
    qa_assert($wpdb->insert($wpdb->prefix . 'shelfrelay_states', $row) === 1, 'State insert failed: ' . $wpdb->last_error);
    return $row;
}
function qa_scalar($sql, ...$arguments) { global $wpdb; return $wpdb->get_var($wpdb->prepare($sql, ...$arguments)); }

$plugin = 'shelfrelay-for-woocommerce/shelfrelay-for-woocommerce.php';
$activation_output = '';
qa_test('clean activation creates all three schemas', function () use ($plugin, &$activation_output) {
    global $wpdb;
    qa_assert(class_exists('WooCommerce'), 'Real WooCommerce is not active');
    qa_assert(WP_DEBUG === true, 'WP_DEBUG is not enabled');
    ob_start(); $activation = activate_plugin($plugin); $activation_output = ob_get_clean();
    qa_assert(!is_wp_error($activation), is_wp_error($activation) ? $activation->get_error_message() : 'Activation failed');
    qa_assert($activation_output === '', 'Activation emitted output: ' . $activation_output);
    $schemas = array();
    foreach (array('jobs', 'items', 'states') as $suffix) {
        $table = $wpdb->prefix . 'shelfrelay_' . $suffix;
        $columns = $wpdb->get_col($wpdb->prepare('DESCRIBE %i', $table), 0);
        qa_assert(is_array($columns) && in_array('id', $columns, true), 'Missing schema: ' . $table);
        $schemas[$suffix] = $columns;
    }
    qa_assert(get_option('shelfrelay_db_version') === SHELFRELAY_VERSION, 'Wrong database version');
    qa_assert(is_plugin_active($plugin), 'Plugin did not remain active');
    ShelfRelay::instance();
    return $schemas;
});

if (class_exists('ShelfRelay')) {
    qa_test('queue cap preserves busy behavior and exposes prepare regression', function () use ($qa_mode) {
        global $qa_notices, $wpdb;
        foreach (array('staging', 'normalizing', 'applying') as $index => $status) { qa_job('qa-cap-' . $index, $status); }
        $before = count($qa_notices); $message = '';
        $path = tempnam(sys_get_temp_dir(), 'shelfrelay-qa-cap-');
        qa_assert(is_string($path) && is_file($path), 'Could not create queue-cap fixture file');
        file_put_contents($path, '<ONIXMessage/>');
        try { qa_call('new_job', ShelfRelay::instance()->settings(), $path, false); }
        catch (RuntimeException $error) { $message = $error->getMessage(); }
        $new_notices = array_slice($qa_notices, $before);
        $prepare_notices = array_values(array_filter($new_notices, function ($notice) { return $notice['function'] === 'wpdb::prepare'; }));
        qa_assert(str_contains($message, 'queue is busy'), 'Queue cap changed: ' . $message);
        qa_assert(count($prepare_notices) === ($qa_mode === 'baseline' ? 1 : 0), 'Unexpected prepare notice count');
        foreach (array(0, 1, 2) as $index) { $wpdb->delete($wpdb->prefix . 'shelfrelay_jobs', array('id' => 'qa-cap-' . $index)); }
        return array('exception' => $message, 'prepare_notices' => $prepare_notices);
    });
}

if ($qa_mode === 'candidate' && class_exists('ShelfRelay')) {
    qa_test('second activation preserves schema and existing data', function () {
        global $wpdb;
        $job = qa_job('qa-schema-preserved', 'preview');
        qa_item($job['id'], 0, 'rejected');
        $before = array();
        foreach (array('jobs', 'items', 'states') as $suffix) { $before[$suffix] = $wpdb->get_results($wpdb->prepare('DESCRIBE %i', $wpdb->prefix . 'shelfrelay_' . $suffix), ARRAY_A); }
        ob_start(); ShelfRelay::activate(); $output = ob_get_clean();
        qa_assert($output === '', 'Reactivation emitted output');
        foreach ($before as $suffix => $columns) { qa_assert($columns === $wpdb->get_results($wpdb->prepare('DESCRIBE %i', $wpdb->prefix . 'shelfrelay_' . $suffix), ARRAY_A), 'Reactivation changed schema ' . $suffix); }
        qa_assert(qa_read_job($job['id'])['status'] === 'preview', 'Reactivation lost the job');
        qa_assert((int) qa_scalar('SELECT COUNT(*) FROM %i WHERE job_id=%s', $wpdb->prefix . 'shelfrelay_items', $job['id']) === 1, 'Reactivation lost the item');
        return 'All three schemas identical; saved job and item retained.';
    });
    qa_test('quoted job ID and cancellation compare-and-set remain exact', function () {
        $id = "qa'quoted%_id"; qa_job($id, 'preview');
        qa_call('update_job', $id, array('status' => 'cancelled'));
        qa_call('update_job', $id, array('status' => 'applying'));
        qa_assert(qa_read_job($id)['status'] === 'cancelled', 'Cancelled job was resurrected');
        return 'Exact quoted/percent ID matched; cancelled state remained terminal.';
    });
    qa_test('scheduled path stops when an active job already exists', function () {
        global $wpdb;
        $old = ShelfRelay::instance()->settings(); $settings = $old;
        $settings['schedule_enabled'] = true; $settings['approved'] = true;
        update_option('shelfrelay_settings', $settings, false); qa_job('qa-scheduled-active', 'staging');
        $before = count($GLOBALS['shelfrelay_qa_http_blocked'] ?? array());
        ShelfRelay::instance()->scheduled();
        qa_assert(count($GLOBALS['shelfrelay_qa_http_blocked'] ?? array()) === $before, 'Scheduled busy guard attempted HTTP');
        qa_assert(qa_read_job('qa-scheduled-active')['status'] === 'staging', 'Scheduled guard changed existing job');
        $wpdb->delete($wpdb->prefix . 'shelfrelay_jobs', array('id' => 'qa-scheduled-active'));
        update_option('shelfrelay_settings', $old, false);
        return 'Active job selected; no outgoing request attempted.';
    });
    qa_test('rejected count retains manual approval while a clean automatic job advances', function () {
        $settings = ShelfRelay::instance()->settings();
        $rejected = qa_job('qa-normalize-rejected', 'normalizing', array('auto_apply' => 1));
        qa_item($rejected['id'], 0, 'rejected'); qa_call('normalize', $rejected, $settings);
        qa_assert(qa_read_job($rejected['id'])['status'] === 'preview', 'Rejected automatic job advanced without review');
        $clean = qa_job('qa-normalize-clean', 'normalizing', array('auto_apply' => 1));
        qa_call('normalize', $clean, $settings);
        qa_assert(qa_read_job($clean['id'])['status'] === 'applying', 'Clean automatic job did not advance');
        return array('rejected' => 'preview', 'clean_auto' => 'applying');
    });
    qa_test('unchanged policy queues only overdue absent history; same/future dates stay out', function () {
        global $wpdb;
        $settings = ShelfRelay::instance()->settings(); $settings['source_id'] = 'qa-history-source';
        $policy = qa_call('policy', $settings); $policy['as_of'] = '2026-12-14';
        qa_state($settings['source_id'], '9780000000001', 'qa-due', '2026-12-13');
        qa_state($settings['source_id'], '9780000000002', 'qa-today', '2026-12-14');
        qa_state($settings['source_id'], '9780000000003', 'qa-future', '2026-12-15');
        qa_state($settings['source_id'], '9780000000004', 'qa-present-isbn', '2026-12-13');
        qa_state($settings['source_id'], '9780000000005', 'qa-present-key', '2026-12-13');
        qa_state('qa-other-source', '9780000000006', 'qa-foreign', '2026-12-13');
        $job = qa_job('qa-history-unchanged', 'normalizing', array('source_id' => $settings['source_id'], 'policy' => wp_json_encode($policy), 'history_added' => 0));
        qa_item($job['id'], 0, 'preview', array('isbn' => '9780000000004', 'record_key' => hash('sha256', 'different-record')));
        qa_item($job['id'], 1, 'preview', array('isbn' => '9780000000099', 'record_key' => hash('sha256', 'qa-present-key')));
        update_option('shelfrelay_applied_policy_hash', qa_call('policy_hash', $policy), false);
        qa_assert(qa_call('append_history', $job, $settings) === true, 'Due history did not queue');
        $queued = $wpdb->get_col($wpdb->prepare("SELECT isbn FROM %i WHERE job_id=%s AND origin='history' ORDER BY isbn", $wpdb->prefix . 'shelfrelay_items', $job['id']));
        qa_assert($queued === array('9780000000001'), 'Wrong date/exclusion selection: ' . wp_json_encode($queued));
        qa_assert(qa_call('append_history', qa_read_job($job['id']), $settings) === false, 'Already queued history repeated');
        qa_assert((int) qa_read_job($job['id'])['history_added'] === 1, 'History completion checkpoint missing');
        return array('queued' => $queued, 'excluded' => 'same date, later date, present ISBN, present record key, other source', 'second_pass_added' => 0);
    });
    qa_test('changed policy queues absent history across dates and retains identity exclusions', function () {
        global $wpdb;
        $settings = ShelfRelay::instance()->settings(); $settings['source_id'] = 'qa-history-source';
        $policy = qa_call('policy', $settings); $policy['as_of'] = '2026-12-14';
        $job = qa_job('qa-history-changed', 'normalizing', array('source_id' => $settings['source_id'], 'policy' => wp_json_encode($policy), 'history_added' => 0));
        qa_item($job['id'], 0, 'preview', array('isbn' => '9780000000004', 'record_key' => hash('sha256', 'different-record')));
        qa_item($job['id'], 1, 'preview', array('isbn' => '9780000000099', 'record_key' => hash('sha256', 'qa-present-key')));
        update_option('shelfrelay_applied_policy_hash', 'different-policy', false);
        qa_assert(qa_call('append_history', $job, $settings) === true, 'Changed policy did not queue history');
        $queued = $wpdb->get_col($wpdb->prepare("SELECT isbn FROM %i WHERE job_id=%s AND origin='history' ORDER BY isbn", $wpdb->prefix . 'shelfrelay_items', $job['id']));
        qa_assert($queued === array('9780000000001', '9780000000002', '9780000000003'), 'Wrong changed-policy selection: ' . wp_json_encode($queued));
        qa_assert((int) qa_read_job($job['id'])['total'] === 5, 'History count/positions were not preserved');
        return array('queued' => $queued, 'total_including_existing' => 5);
    });
    qa_test('state lookup and applying-status guard preserve checkpoint recovery', function () {
        global $wpdb;
        $settings = ShelfRelay::instance()->settings();
        $product = new WC_Product_Simple(); $product->set_name('Fictional local QA book'); $product->set_status('draft'); $product->set_sku('9780000000100'); $product_id = $product->save();
        qa_assert($product_id > 0, 'Real WooCommerce product could not be created');
        $state = qa_state($settings['source_id'], '9780000000100', 'qa-checkpoint', '2026-12-13', array('product_id' => $product_id));
        qa_assert(qa_call('state', $settings['source_id'], $state['isbn'])['record_reference'] === 'qa-checkpoint', 'State lookup failed');
        qa_assert(qa_call('state', 'nonexistent-source', $state['isbn']) === null, 'State crossed source boundary');
        $job = qa_job('qa-checkpoint-apply', 'applying');
        $item = qa_item($job['id'], 0, 'preview', array('isbn' => $state['isbn'], 'record_key' => $state['record_key'], 'xml' => $state['xml'], 'baseline_hash' => $state['source_hash'],
            'result' => wp_json_encode(array('source_hash' => $state['source_hash'], 'next_xml' => $state['xml']))));
        qa_call('apply_batch', $job, $settings);
        qa_assert(qa_scalar('SELECT status FROM %i WHERE id=%d', $wpdb->prefix . 'shelfrelay_items', $item) === 'applied', 'Checkpoint was not recovered');
        qa_call('apply_batch', qa_read_job($job['id']), $settings);
        qa_assert(qa_read_job($job['id'])['status'] === 'completed', 'Applied count did not complete the job');
        qa_assert(ShelfRelay::instance()->settings()['approved'] === true, 'Successful manual apply did not retain approval');
        qa_assert(wc_get_product($product_id)->get_name() === 'Fictional local QA book', 'Checkpoint unnecessarily rewrote product');
        return array('product_id' => $product_id, 'item' => 'applied', 'job' => 'completed');
    });
    qa_test('cancelled applying batch does not mutate preview records', function () {
        global $wpdb;
        $job = qa_job('qa-cancelled-batch', 'cancelled'); $item = qa_item($job['id'], 0, 'preview');
        qa_call('apply_batch', $job, ShelfRelay::instance()->settings());
        qa_assert(qa_scalar('SELECT status FROM %i WHERE id=%d', $wpdb->prefix . 'shelfrelay_items', $item) === 'preview', 'Cancelled batch applied an item');
        return 'Per-item status guard returned before store mutation.';
    });
    qa_test('failed and rejected aggregation completes with exceptions intact', function () {
        $job = qa_job('qa-failed-counts', 'applying'); qa_item($job['id'], 0, 'failed'); qa_item($job['id'], 1, 'rejected');
        qa_call('apply_batch', $job, ShelfRelay::instance()->settings()); $after = qa_read_job($job['id']);
        qa_assert($after['status'] === 'completed' && str_contains($after['message'], 'remain'), 'Exception summary changed');
        return $after['message'];
    });
    qa_test('receipt renders status counts and second-page offset from real rows', function () {
        $job = qa_job('qa-receipt-page', 'preview', array('total' => 31));
        for ($i = 0; $i < 31; ++$i) { qa_item($job['id'], $i, $i === 30 ? 'rejected' : 'preview', array('result' => wp_json_encode(array('projection' => array('fields' => array('title' => 'Fictional title ' . $i)))))); }
        $_GET['job'] = $job['id']; $_GET['sr_page'] = 2;
        ob_start(); qa_call('receipt'); $html = ob_get_clean(); unset($_GET['job'], $_GET['sr_page']);
        qa_assert(str_contains($html, 'Fictional title 30') && !str_contains($html, 'Fictional title 0'), 'Receipt offset did not select row 31');
        qa_assert(str_contains($html, 'Previous 30') && str_contains($html, '30</strong> preview') && str_contains($html, '1</strong> rejected'), 'Receipt pagination/status totals missing');
        return 'Page 2 shows only the 31st row; 30 preview / 1 rejected counts remain correct.';
    });
    qa_test('cleanup abbreviates completed receipts and removes only expired jobs/items', function () {
        global $wpdb;
        $job = qa_job('qa-expired-job', 'cancelled', array('created_at' => gmdate('Y-m-d H:i:s', time() - 8 * DAY_IN_SECONDS)));
        qa_item($job['id'], 0, 'pending'); qa_call('cleanup');
        qa_assert(qa_read_job($job['id']) === null, 'Expired job remained');
        qa_assert((int) qa_scalar('SELECT COUNT(*) FROM %i WHERE job_id=%s', $wpdb->prefix . 'shelfrelay_items', $job['id']) === 0, 'Expired items remained');
        $receipt = $wpdb->get_row($wpdb->prepare('SELECT xml,result FROM %i WHERE job_id=%s', $wpdb->prefix . 'shelfrelay_items', 'qa-checkpoint-apply'), ARRAY_A);
        $result = json_decode($receipt['result'], true);
        qa_assert($receipt['xml'] === '' && !isset($result['next_xml']) && $result['receipt_abbreviated'] === true, 'Completed receipt was not abbreviated');
        qa_assert(qa_call('state', ShelfRelay::instance()->settings()['source_id'], '9780000000100') !== null, 'Cleanup removed retained source state');
        return 'Expired queue rows removed; completed receipt shortened; retained source preserved.';
    });
    qa_test('worker still selects active work and honors consent without network access', function () {
        $settings = ShelfRelay::instance()->settings(); $settings['consent'] = false; update_option('shelfrelay_settings', $settings, false);
        $before = count($GLOBALS['shelfrelay_qa_http_blocked'] ?? array()); ShelfRelay::instance()->worker();
        $error = get_option('shelfrelay_last_error');
        qa_assert(str_contains($error['message'] ?? '', 'consent'), 'Worker did not enforce consent');
        qa_assert(count($GLOBALS['shelfrelay_qa_http_blocked'] ?? array()) === $before, 'Worker attempted HTTP without consent');
        qa_assert(get_option('shelfrelay_worker_lock', false) === false, 'Worker lock leaked');
        return 'Consent guard preserved; no network attempt; lock released.';
    });
    qa_test('no prepare notices or plugin PHP errors occurred', function () use (&$qa_notices, &$qa_php_errors) {
        qa_assert(count($qa_notices) === 0, 'Unexpected doing_it_wrong notice: ' . wp_json_encode($qa_notices));
        $plugin_errors = array_values(array_filter($qa_php_errors, function ($error) { return str_contains($error['file'], 'shelfrelay-for-woocommerce'); }));
        qa_assert(count($plugin_errors) === 0, 'Plugin PHP errors: ' . wp_json_encode($plugin_errors));
        return array('doing_it_wrong' => 0, 'plugin_php_errors' => 0);
    });
}

$qa_environment = array('wordpress' => get_bloginfo('version'), 'php' => PHP_VERSION, 'database_class' => get_class($wpdb),
    'wpdb_reported_version' => $wpdb->db_version(), 'woocommerce' => defined('WC_VERSION') ? WC_VERSION : null,
    'plugin_check' => get_plugin_data(WP_PLUGIN_DIR . '/plugin-check/plugin.php')['Version'] ?? null,
    'shelfrelay' => defined('SHELFRELAY_VERSION') ? SHELFRELAY_VERSION : null,
    'WP_DEBUG' => WP_DEBUG, 'outbound_requests_attempted_and_blocked' => $GLOBALS['shelfrelay_qa_http_blocked'] ?? array());
if ($qa_mode === 'baseline' && class_exists('ShelfRelay')) {
    deactivate_plugins($plugin);
    foreach (array('items', 'states', 'jobs') as $suffix) { $wpdb->query($wpdb->prepare('DROP TABLE IF EXISTS %i', $wpdb->prefix . 'shelfrelay_' . $suffix)); }
    foreach (array('shelfrelay_db_version', 'shelfrelay_settings', 'shelfrelay_applied_policy_hash', 'shelfrelay_last_error') as $option) { delete_option($option); }
}
restore_error_handler();
echo wp_json_encode(array('mode' => $qa_mode, 'environment' => $qa_environment, 'tests' => $qa_results, 'notices' => $qa_notices, 'php_errors' => $qa_php_errors,
    'passed' => count(array_filter($qa_results, function ($result) { return $result['passed']; })), 'failed' => count(array_filter($qa_results, function ($result) { return !$result['passed']; }))), JSON_PRETTY_PRINT);
