<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
umask(0077);
define('QOVANTA_PRIVATE', dirname(__DIR__));
require QOVANTA_PRIVATE . '/app/bootstrap.php';
function die_cli(string $message, int $code=1): never { fwrite(STDERR,$message.PHP_EOL); exit($code); }
function read_secret(string $label): string {
    fwrite(STDERR,$label);
    $tty = function_exists('stream_isatty') && stream_isatty(STDIN);
    $old = '';
    if ($tty) {
        if (!function_exists('shell_exec') || !function_exists('exec')) die_cli('Hidden prompt unavailable; use the documented Bash read -s method.');
        $old = trim((string)shell_exec('stty -g'));
        if ($old === '' || !preg_match('/\A[0-9a-fA-F:;]+\z/D',$old)) die_cli('Unable to secure terminal input.');
        exec('stty -echo', $unused, $status);
        if ($status !== 0) die_cli('Unable to disable terminal echo.');
    }
    try {
        $line = fgets(STDIN, 256);
        if ($line === false || !str_ends_with($line,"\n")) throw new RuntimeException('Password input missing or too long.');
        return rtrim($line,"\r\n");
    } finally {
        if ($tty && $old !== '') { exec('stty ' . escapeshellarg($old)); fwrite(STDERR,PHP_EOL); }
    }
}
try {
    $cmd=$argv[1]??'';
    if ($cmd==='init') {
        $file=QOVANTA_PRIVATE.'/config.php';
        if (file_exists($file)) die_cli('Already initialized. Existing configuration was not changed.');
        foreach ([QOVANTA_PRIVATE.'/storage',QOVANTA_PRIVATE.'/storage/sessions'] as $d) {
            if (!is_dir($d) && !mkdir($d,0700,true)) die_cli('Unable to create private storage.');
            chmod($d,0700);
        }
        $config=['rate_key'=>bin2hex(random_bytes(32)), 'dummy_hash'=>password_hash(bin2hex(random_bytes(24)),PASSWORD_DEFAULT)];
        $handle=fopen($file,'x');
        if (!$handle) die_cli('Unable to create config.');
        chmod($file,0600);
        $source="<?php\nreturn ".var_export($config,true).";\n";
        if (fwrite($handle,$source)!==strlen($source)) { fclose($handle);unlink($file);die_cli('Configuration write failed.'); }
        fclose($handle);
        echo "Initialized private portal configuration. No accounts created.\n";
        exit;
    }
    qv_config();
    if (!in_array($cmd,['add','reset','disable'],true)) die_cli('Usage: php account.php init | add ROLE USERNAME | reset USERNAME | disable USERNAME');
    $role=$cmd==='add'?($argv[2]??''):'';
    $username=qv_username($cmd==='add'?($argv[3]??''):($argv[2]??''));
    if (!qv_valid_username($username) || ($cmd==='add'&&!in_array($role,QV_ROLES,true))) die_cli('Invalid account name or role.');
    if ($cmd==='disable') {
        qv_json('users',function($data) use($username) {
            if (!isset($data[$username])) throw new RuntimeException('Account not found');
            $data[$username]['active']=false;
            $data[$username]['version']=bin2hex(random_bytes(16));
            return [null,$data];
        });
        echo "Account disabled; existing sessions will be rejected.\n";exit;
    }
    $one=read_secret('Password (14–72 bytes): ');
    $two=read_secret('Confirm password: ');
    if (!qv_password_valid($one) || !hash_equals($one,$two)) die_cli('Passwords did not match or failed length requirements.');
    $hash=password_hash($one,PASSWORD_DEFAULT);
    unset($one,$two);
    qv_json('users',function($data) use($cmd,$username,$role,$hash) {
        if ($cmd==='add' && isset($data[$username])) throw new RuntimeException('Account already exists');
        if ($cmd==='reset' && !isset($data[$username])) throw new RuntimeException('Account not found');
        $resolved=$cmd==='add'?$role:$data[$username]['role'];
        $data[$username]=['role'=>$resolved,'hash'=>$hash,'active'=>true,'version'=>bin2hex(random_bytes(16))];
        return [null,$data];
    });
    echo "Account saved. Existing sessions for this account are invalidated.\n";
} catch(Throwable $e) { die_cli('Account operation failed. Verify configuration, permissions, or whether the account exists.'); }
