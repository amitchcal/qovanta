<?php
declare(strict_types=1);
/* Public entry point; no config, secrets or data in the document root. */
ini_set('display_errors', '0');
umask(0077);
header('Cache-Control: no-store, private');
header('Pragma: no-cache');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: no-referrer');
header('X-Robots-Tag: noindex, nofollow');
header("Content-Security-Policy: default-src 'self'; style-src 'self'; img-src 'self' data:; script-src 'none'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'");
try {
    $configured = getenv('QOVANTA_PRIVATE_DIR');
    $candidate = is_string($configured) && $configured !== '' ? $configured : dirname(__DIR__, 2) . '/qovanta-private';
    $private = realpath($candidate);
    $webRoot = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? dirname(__DIR__)));
    if (!$private || !$webRoot || $private === $webRoot || str_starts_with($private . '/', $webRoot . '/') || !is_file($private . '/app/bootstrap.php')) {
        throw new RuntimeException('Portal not configured');
    }
    define('QOVANTA_PRIVATE', $private);
    require $private . '/app/bootstrap.php';
    qv_dispatch();
} catch (Throwable $e) {
    error_log('Qovanta portal request failed: ' . get_class($e));
    http_response_code(503);
    header('Content-Type: text/html; charset=UTF-8');
    echo '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Portal unavailable | Qovanta</title><h1>Portal unavailable</h1><p>Please contact the site administrator.</p><p><a href="/index.html">Return to Qovanta</a></p></html>';
}
