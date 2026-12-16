<?php
/**
 * Agent-Marketer Agency OAuth Bridge Relay (Zero-Storage)
 *
 * Deploy on any agency HTTPS domain (e.g. https://your-agency.com/auth/google/callback
 * or https://your-agency.com/auth/meta/callback) to relay OAuth authorization codes
 * safely back to the operator's local Agent-Marketer instance (127.0.0.1 / localhost).
 *
 * Security:
 * - Never stores tokens or client secrets on the web server.
 * - Strictly validates that the decoded callback target is a loopback URL.
 */

declare(strict_types=1);

$code = isset($_GET['code']) ? (string)$_GET['code'] : '';
$state = isset($_GET['state']) ? (string)$_GET['state'] : '';
$error = isset($_GET['error']) ? (string)$_GET['error'] : '';

$target = 'http://127.0.0.1:8020/auth/google/callback';
if (strpos($_SERVER['REQUEST_URI'] ?? '', '/auth/meta/') !== false) {
    $target = 'http://127.0.0.1:8020/auth/meta/callback';
}

// Decode optional loopback callback URL from base64url JSON `state`.
if ($state !== '') {
    $padded = strtr($state, '-_', '+/') . str_repeat('=', (4 - strlen($state) % 4) % 4);
    $decoded = base64_decode($padded, true);
    if ($decoded !== false) {
        $json = json_decode($decoded, true);
        if (is_array($json) && !empty($json['cb']) && is_string($json['cb'])) {
            $parsed = parse_url($json['cb']);
            $scheme = strtolower((string)($parsed['scheme'] ?? ''));
            $host = strtolower((string)($parsed['host'] ?? ''));
            if ($scheme === 'http' && ($host === '127.0.0.1' || $host === 'localhost')) {
                $target = $json['cb'];
            }
        }
    }
}

$params = [];
if ($code !== '') {
    $params['code'] = $code;
}
if ($state !== '') {
    $params['state'] = $state;
}
if ($error !== '') {
    $params['error'] = $error;
}

$sep = (strpos($target, '?') !== false) ? '&' : '?';
$redirectUrl = $target . ($params ? ($sep . http_build_query($params)) : '');

header('Cache-Control: no-store, no-cache, must-revalidate');
header('Location: ' . $redirectUrl, true, 302);
exit;
