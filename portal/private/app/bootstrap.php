<?php
declare(strict_types=1);
const QV_PATH = '/portal/index.php';
const QV_ROLES = ['admin', 'client'];
const QV_IDLE = 1800;
const QV_ABSOLUTE = 28800;
const QV_RATE_WINDOW = 900;
const QV_RATE_LIMIT = 5;

function qv_html(mixed $value): string {
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
function qv_url(string $route, ?string $role = null): string {
    return QV_PATH . '?route=' . rawurlencode($route) . ($role === null ? '' : '&role=' . rawurlencode($role));
}
function qv_redirect(string $route, ?string $role = null): never {
    header('Location: ' . qv_url($route, $role), true, 303);
    exit;
}
function qv_fail(int $status, string $title, string $message): never {
    http_response_code($status);
    qv_page($title, '<div class="panel"><h1>' . qv_html($title) . '</h1><p>' . qv_html($message) . '</p><a class="button" href="' . qv_html(qv_url('home')) . '">Portal home</a></div>');
    exit;
}
function qv_str(mixed $value): string { return is_string($value) ? $value : ''; }
function qv_config(): array {
    static $config;
    if (isset($config)) return $config;
    $file = QOVANTA_PRIVATE . '/config.php';
    if (!is_file($file) || !is_readable($file)) throw new RuntimeException('Missing configuration');
    $config = require $file;
    if (!is_array($config) || !is_string($config['rate_key'] ?? null) || strlen($config['rate_key']) < 64 || !is_string($config['dummy_hash'] ?? null)) throw new RuntimeException('Invalid configuration');
    $dir = QOVANTA_PRIVATE . '/storage';
    if (!is_dir($dir) || !is_writable($dir) || !is_dir($dir . '/sessions') || !is_writable($dir . '/sessions')) throw new RuntimeException('Private storage unavailable');
    return $config;
}
function qv_https(): bool {
    return strtolower(qv_str($_SERVER['HTTPS'] ?? '')) === 'on' || (string)($_SERVER['SERVER_PORT'] ?? '') === '443';
}
function qv_local_http(): bool {
    return PHP_SAPI === 'cli-server' && getenv('QOVANTA_ALLOW_HTTP_LOCAL') === '1' && in_array($_SERVER['REMOTE_ADDR'] ?? '', ['127.0.0.1','::1'], true);
}
function qv_session_start(): void {
    qv_config();
    if (!qv_https() && !qv_local_http()) qv_fail(403, 'Secure connection required', 'The portal is available over HTTPS only.');
    ini_set('session.use_strict_mode', '1');
    ini_set('session.use_only_cookies', '1');
    ini_set('session.use_trans_sid', '0');
    ini_set('session.gc_maxlifetime', (string)QV_ABSOLUTE);
    session_cache_limiter('');
    session_name('QOVANTA_PORTAL');
    session_save_path(QOVANTA_PRIVATE . '/storage/sessions');
    session_set_cookie_params(['lifetime'=>0, 'path'=>'/portal/', 'secure'=>!qv_local_http(), 'httponly'=>true, 'samesite'=>'Lax']);
    if (!session_start()) throw new RuntimeException('Session unavailable');
    if (!is_string($_SESSION['csrf'] ?? null)) $_SESSION['csrf'] = bin2hex(random_bytes(32));
}
function qv_json(string $name, callable $update): mixed {
    if (!in_array($name, ['users','rate','crm'], true)) throw new RuntimeException('Invalid storage name');
    $path = QOVANTA_PRIVATE . '/storage/' . $name . '.json';
    $lock = fopen($path . '.lock', 'c');
    if (!$lock) throw new RuntimeException('Lock unavailable');
    chmod($path . '.lock', 0600);
    try {
        if (!flock($lock, LOCK_EX)) throw new RuntimeException('Lock unavailable');
        $data = [];
        if (is_file($path)) {
            $raw = file_get_contents($path);
            if ($raw === false) throw new RuntimeException('Read failed');
            $data = json_decode($raw, true, 64, JSON_THROW_ON_ERROR);
            if (!is_array($data)) throw new RuntimeException('Invalid storage');
        }
        [$result, $next] = $update($data);
        if ($next !== null) {
            $tmp = tempnam(dirname($path), 'qv-');
            if ($tmp === false) throw new RuntimeException('Temp file unavailable');
            try {
                chmod($tmp, 0600);
                $encoded = json_encode($next, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
                if (file_put_contents($tmp, $encoded) !== strlen($encoded) || !rename($tmp, $path)) throw new RuntimeException('Write failed');
            } finally { if (is_file($tmp)) unlink($tmp); }
        }
        return $result;
    } finally { flock($lock, LOCK_UN); fclose($lock); }
}
function qv_users(): array { return qv_json('users', fn($x) => [$x, null]); }
function qv_username(string $username): string { return strtolower(trim($username)); }
function qv_valid_username(string $username): bool { return preg_match('/\A[a-z0-9][a-z0-9._@+-]{2,95}\z/D', $username) === 1; }
function qv_password_valid(string $password): bool { return strlen($password) >= 14 && strlen($password) <= 72 && !str_contains($password, "\0"); }
function qv_identity(): ?array {
    $id = $_SESSION['uid'] ?? null;
    if (!is_string($id)) return null;
    $now = time();
    if (!is_int($_SESSION['issued'] ?? null) || !is_int($_SESSION['seen'] ?? null) || $now - $_SESSION['issued'] >= QV_ABSOLUTE || $now - $_SESSION['seen'] >= QV_IDLE) {
        qv_clear_session(); return null;
    }
    $record = qv_users()[$id] ?? null;
    if (!is_array($record) || ($record['active'] ?? false) !== true || !in_array($record['role'] ?? '', QV_ROLES, true) || !hash_equals(qv_str($record['version'] ?? ''), qv_str($_SESSION['version'] ?? '')) || ($record['role'] ?? '') !== ($_SESSION['role'] ?? '')) {
        qv_clear_session(); return null;
    }
    $_SESSION['seen'] = $now;
    return ['id'=>$id, 'role'=>$record['role']];
}
function qv_clear_session(): void {
    $_SESSION = [];
    if (!session_regenerate_id(true)) throw new RuntimeException('Session rotation failed');
    $_SESSION['csrf'] = bin2hex(random_bytes(32));
}
function qv_logout(): never {
    $_SESSION = [];
    $p = session_get_cookie_params();
    setcookie(session_name(), '', ['expires'=>time()-42000, 'path'=>$p['path'], 'secure'=>$p['secure'], 'httponly'=>true, 'samesite'=>'Lax']);
    if (!session_regenerate_id(true)) throw new RuntimeException('Session rotation failed');
    if (!session_destroy()) throw new RuntimeException('Session destruction failed');
    qv_redirect('home');
}
function qv_require(string $role): array {
    $user = qv_identity();
    if (!$user) qv_redirect('login', $role);
    if ($user['role'] !== $role) qv_fail(403, 'Access denied', 'This area is not available for your account.');
    return $user;
}
function qv_csrf(): string { return '<input type="hidden" name="csrf" value="' . qv_html($_SESSION['csrf'] ?? '') . '">'; }
function qv_check_csrf(): void {
    $supplied = qv_str($_POST['csrf'] ?? '');
    if ($supplied === '' || !is_string($_SESSION['csrf'] ?? null) || !hash_equals($_SESSION['csrf'], $supplied)) qv_fail(403, 'Request rejected', 'The request could not be verified. Please return to the portal and try again.');
}
function qv_throttle(string $username): bool {
    $key = qv_config()['rate_key'];
    // Trust only the transport's REMOTE_ADDR, never client-supplied forwarded headers.
    $ip = qv_str($_SERVER['REMOTE_ADDR'] ?? 'unknown');
    $keys = [hash_hmac('sha256', 'ip:' . $ip, $key), hash_hmac('sha256', 'account:' . $username, $key)];
    $now = time();
    return qv_json('rate', function($data) use ($keys, $now) {
        foreach ($data as $k=>$entry) if (!is_array($entry) || (int)($entry['until'] ?? 0) <= $now) unset($data[$k]);
        // Hard bound prevents unbounded disk growth from fabricated names.
        if (count($data) > 20000) return [false, $data];
        foreach ($keys as $k) if ((int)($data[$k]['count'] ?? 0) >= QV_RATE_LIMIT) return [false, $data];
        foreach ($keys as $k) {
            if (!isset($data[$k])) $data[$k] = ['count'=>0,'until'=>$now+QV_RATE_WINDOW];
            $data[$k]['count']++;
        }
        return [true, $data];
    });
}
function qv_login(string $role): void {
    $username = qv_username(qv_str($_POST['username'] ?? ''));
    $password = qv_str($_POST['password'] ?? '');
    // Bound attacker-controlled material before hashing and disk operations.
    if (strlen($username) > 96) $username = 'invalid';
    if (!qv_throttle($username)) {
        http_response_code(429);
        header('Retry-After: ' . QV_RATE_WINDOW);
        qv_login_page($role, 'Unable to sign in. Please wait before trying again.');
        return;
    }
    $record = qv_users()[$username] ?? null;
    $hash = is_array($record) && is_string($record['hash'] ?? null) ? $record['hash'] : qv_config()['dummy_hash'];
    $valid = qv_password_valid($password);
    $verified = password_verify($valid ? $password : 'invalid-password', $hash);
    if (!$valid || !$verified || !qv_valid_username($username) || !is_array($record) || ($record['active'] ?? false) !== true || ($record['role'] ?? null) !== $role || !is_string($record['version'] ?? null)) {
        http_response_code(401);
        qv_login_page($role, 'Unable to sign in with those details.');
        return;
    }
    if (!session_regenerate_id(true)) throw new RuntimeException('Session rotation failed');
    $_SESSION = ['uid'=>$username, 'role'=>$role, 'version'=>$record['version'], 'issued'=>time(), 'seen'=>time(), 'csrf'=>bin2hex(random_bytes(32))];
    qv_redirect($role);
}
function qv_page(string $title, string $body, ?array $user=null): void {
    header('Content-Type: text/html; charset=UTF-8');
    $nav = '<a href="/index.html">Public website</a><a href="/portfolio/index.html">Concept portfolio</a>';
    if ($user) {
        $nav .= '<a href="' . qv_html(qv_url($user['role'])) . '">Dashboard</a>';
        if ($user['role'] === 'admin') $nav .= '<a href="' . qv_html(qv_url('crm')) . '">CRM &amp; draft queue</a>';
        $nav .= '<form method="post" action="' . qv_html(qv_url('logout')) . '">' . qv_csrf() . '<button class="nav-button" type="submit">Sign out</button></form>';
    } else {
        $nav .= '<a href="' . qv_html(qv_url('login','client')) . '">Client Login</a><a href="' . qv_html(qv_url('login','admin')) . '">Admin Login</a>';
    }
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>' . qv_html($title) . ' | Qovanta</title><link rel="stylesheet" href="/portal/assets/portal.css"></head><body><a class="skip" href="#main">Skip to content</a><header><div class="shell header"><a class="brand" href="' . qv_html(qv_url('home')) . '">Qovanta<span>.</span><small>Secure workspace · Preview</small></a><nav aria-label="Portal navigation">' . $nav . '</nav></div></header><main id="main" class="shell">' . $body . '</main><footer class="shell">Qovanta · Phase 1 portal preview. No external integrations or messages are enabled.</footer></body></html>';
}
function qv_login_page(string $role, string $error=''): void {
    $label = $role === 'admin' ? 'Admin Login' : 'Client Login';
    $notice = $error === '' ? '' : '<p class="error" role="alert">' . qv_html($error) . '</p>';
    qv_page($label, '<section class="login panel"><p class="eyebrow">Restricted workspace</p><h1>' . $label . '</h1><p>Sign in using the account assigned to you. There is no public registration.</p>' . $notice . '<form class="fields" method="post" action="' . qv_html(qv_url('login',$role)) . '">' . qv_csrf() . '<label>Username<input name="username" required maxlength="96" autocomplete="username" autocapitalize="none" spellcheck="false"></label><label>Password<input name="password" type="password" required maxlength="72" autocomplete="current-password"></label><button class="button" type="submit">Sign in</button></form><p class="muted">Use only your assigned account. Contact the administrator for account setup or password reset.</p></section>');
}
function qv_dashboard(array $user): void {
    $role = $user['role'];
    if ($role === 'admin') {
        $crm = '<article class="card"><span class="badge">Draft-only preview</span><h2>CRM &amp; outreach queue</h2><p>Create fictional lead notes and prepare local message drafts. No action sends, schedules or contacts anyone.</p><a class="button" href="' . qv_html(qv_url('crm')) . '">Open CRM preview</a></article>';
        $cards = $crm . '<article class="card"><span class="badge pending">Not connected</span><h2>SiteAudit · SEO / AEO / GEO</h2><p>Planned audit tool integration. No external request or account access is enabled.</p></article><article class="card"><span class="badge pending">Not connected</span><h2>Website builder</h2><p>Planned private workspace for approved client site development.</p></article><article class="card"><span class="badge pending">Not connected</span><h2>n8n automation</h2><p>Future workflow and outreach integration. No send capability exists in this preview.</p></article>';
        qv_page('Admin dashboard','<div class="intro"><p class="eyebrow">Administrator workspace</p><h1>Dashboard</h1><p>Signed in as ' . qv_html($user['id']) . '. Manage this preview independently of the public site.</p></div><div class="grid">' . $cards . '</div>', $user);
    } else {
        qv_page('Client dashboard','<div class="intro"><p class="eyebrow">Client workspace</p><h1>Your project dashboard</h1><p>Signed in as ' . qv_html($user['id']) . '. This Phase 1 workspace is read-only; no private project has been assigned.</p></div><div class="grid"><article class="card"><span class="badge pending">Not yet assigned</span><h2>Your project</h2><p>Project status, agreed milestones and deliverables will appear only after the administrator assigns a project to your account in a later phase.</p></article><article class="card"><span class="badge">Public</span><h2>Explore website concepts</h2><p>Browse Qovanta’s illustrative public portfolio without needing an account.</p><a class="button" href="/portfolio/index.html">View concepts</a></article><article class="card"><span class="badge">Public</span><h2>Software UI concepts</h2><p>Explore Qovanta’s planned white-label application services.</p><a class="button" href="/software/index.html">View concepts</a></article></div>', $user);
    }
}
function qv_crm_data(): array { return qv_json('crm', fn($x)=>[array_merge(['leads'=>[],'drafts'=>[]],$x),null]); }
function qv_field(string $name, int $max): string {
    $v = trim(qv_str($_POST[$name] ?? ''));
    if ($v === '' || strlen($v) > $max || !preg_match('//u', $v)) qv_fail(422, 'Invalid input', 'Check the required fields and use a shorter valid value.');
    return $v;
}
function qv_save_crm(): never {
    $action = qv_str($_POST['action'] ?? '');
    if ($action === 'lead') {
        $kind = 'leads'; $record = ['name'=>qv_field('name',120),'note'=>qv_field('note',500)];
    } elseif ($action === 'draft') {
        $kind = 'drafts'; $record = ['name'=>qv_field('name',120),'note'=>qv_field('note',1500)];
    } else qv_fail(400, 'Invalid action', 'This action is not supported.');
    qv_json('crm', function($data) use($kind,$record) {
        $data = array_merge(['leads'=>[],'drafts'=>[]],$data);
        if (!is_array($data[$kind]) || count($data[$kind]) >= 500) throw new RuntimeException('Preview storage limit');
        $data[$kind][] = ['id'=>bin2hex(random_bytes(12)), 'created'=>gmdate('c')] + $record;
        return [null,$data];
    });
    qv_redirect('crm');
}
function qv_crm_page(array $user): void {
    $data=qv_crm_data();
    $html='<div class="intro"><p class="eyebrow">Admin-only · Drafts</p><h1>CRM &amp; outreach queue</h1><p>Preview with fictional information only. Records are stored on this server, outside the public web root. There is no send, scheduling, scraping or automation integration.</p></div><div class="grid">';
    foreach (['leads'=>'Lead notes','drafts'=>'Outreach drafts'] as $key=>$title) {
        $action=$key==='leads'?'lead':'draft';$max=$action==='lead'?500:1500;
        $html.='<section class="panel"><h2>'.qv_html($title).'</h2><form class="fields" method="post" action="'.qv_html(qv_url('crm')).'">'.qv_csrf().'<input type="hidden" name="action" value="'.$action.'"><label>Fictional business label<input name="name" required maxlength="120" autocomplete="off"></label><label>'.($action==='lead'?'Note':'Draft message').'<textarea name="note" required maxlength="'.$max.'" rows="4"></textarea></label><button class="button" type="submit">Save '.($action==='lead'?'note':'draft locally').'</button></form><div class="record-list">';
        if (!$data[$key]) $html.='<p class="muted">No entries yet.</p>';
        foreach (array_reverse($data[$key]) as $item) $html.='<article class="record"><strong>'.qv_html($item['name']??'').'</strong><p>'.nl2br(qv_html($item['note']??''),false).'</p><small>'.qv_html($item['created']??'').' · Local preview</small></article>';
        $html.='</div></section>';
    }
    qv_page('CRM preview',$html.'</div>', $user);
}
function qv_dispatch(): void {
    qv_session_start();
    $route = qv_str($_GET['route'] ?? 'home');
    $method = qv_str($_SERVER['REQUEST_METHOD'] ?? 'GET');
    if (!in_array($method,['GET','POST'],true)) qv_fail(405, 'Method not allowed','This request method is not supported.');
    if ($route === 'home') {
        if ($method !== 'GET') qv_fail(405,'Method not allowed','Use the sign-in page.');
        $u=qv_identity();if($u)qv_redirect($u['role']);
        qv_page('Portal','<div class="intro"><p class="eyebrow">Phase 1 · Secure workspace</p><h1>Welcome to Qovanta.</h1><p>The public website is open. Assigned accounts use either the client or administrator workspace.</p></div><div class="grid"><article class="card"><h2>Client Login</h2><p>Read-only project workspace for assigned customers.</p><a class="button" href="'.qv_html(qv_url('login','client')).'">Client Login</a></article><article class="card"><h2>Admin Login</h2><p>Restricted administration and draft-only preview tools.</p><a class="button" href="'.qv_html(qv_url('login','admin')).'">Admin Login</a></article></div>');
        return;
    }
    if ($route === 'login') {
        $role=qv_str($_GET['role']??'');
        if (!in_array($role,QV_ROLES,true)) qv_fail(404,'Page not found','Choose a valid workspace.');
        $u=qv_identity();if($u)qv_redirect($u['role']);
        if ($method === 'POST') { qv_check_csrf(); qv_login($role); } else qv_login_page($role);
        return;
    }
    if ($route === 'logout') {
        if ($method !== 'POST') qv_fail(405,'Method not allowed','Use the Sign out button.');
        qv_check_csrf();qv_logout();
    }
    if ($route === 'admin' || $route === 'client') {
        $u=qv_require($route);
        if ($method !== 'GET') qv_fail(405,'Method not allowed','The dashboard is read-only.');
        qv_dashboard($u);return;
    }
    if ($route === 'crm') {
        $u=qv_require('admin');
        if ($method === 'POST') { qv_check_csrf();qv_save_crm(); }
        qv_crm_page($u);return;
    }
    qv_fail(404,'Page not found','This route is not available.');
}
