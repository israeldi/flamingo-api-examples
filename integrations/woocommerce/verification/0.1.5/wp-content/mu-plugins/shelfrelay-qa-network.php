<?php
/** Isolated test fixture: no external requests, no email, no private data. */
add_filter('pre_http_request', function ($pre, $args, $url) {
    $GLOBALS['shelfrelay_qa_http_blocked'][] = $url;
    return new WP_Error('shelfrelay_qa_http_blocked', 'External HTTP is disabled in this isolated QA fixture.');
}, PHP_INT_MAX, 3);
add_filter('pre_wp_mail', function () { return false; }, PHP_INT_MAX);
