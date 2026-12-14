<?php
/** Local Plugin Check API entry. CLI_Runner initialized after WP means static checks only. */
register_shutdown_function(function () {
    file_put_contents('/qa-output/plugin-check-api-shutdown.json', json_encode(error_get_last(), JSON_PRETTY_PRINT));
});
require '/wordpress/wp-load.php';
wp_set_current_user(1);
require_once ABSPATH . 'wp-admin/includes/admin.php';
$runner = new WordPress\Plugin_Check\Checker\CLI_Runner();
$runner->set_plugin('shelfrelay-for-woocommerce');
$runner->set_slug('shelfrelay-for-woocommerce');
$runner->set_mode('new');
$runner->set_check_slugs(array());
$runner->set_check_exclude_slugs(array());
$runner->set_experimental_flag(false);
$runner->set_categories(array());
$runner->set_use_ai(false);
$checks = $runner->get_checks_to_run();
$cleanup = $runner->prepare();
try {
    $result = $runner->run();
    $output = array(
        'wordpress' => get_bloginfo('version'), 'php' => PHP_VERSION,
        'plugin_check' => get_plugin_data(WP_PLUGIN_DIR . '/plugin-check/plugin.php')['Version'],
        'scope' => 'All non-experimental static checks through the unmodified Plugin Check CLI_Runner API; runtime SQL behavior covered separately by run.php.',
        'checks' => array_keys($checks), 'errors' => $result->get_errors(), 'warnings' => $result->get_warnings(),
        'outbound_requests_attempted_and_blocked' => $GLOBALS['shelfrelay_qa_http_blocked'] ?? array()
    );
    file_put_contents('/qa-output/plugin-check-static.json', wp_json_encode($output, JSON_PRETTY_PRINT));
} catch (Throwable $error) {
    file_put_contents('/qa-output/plugin-check-api-error.json', json_encode(array('class' => get_class($error), 'message' => $error->getMessage(), 'file' => $error->getFile(), 'line' => $error->getLine(), 'trace' => $error->getTraceAsString()), JSON_PRETTY_PRINT));
    throw $error;
} finally { $cleanup(); }
