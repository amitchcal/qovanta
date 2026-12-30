<?php
declare(strict_types=1);
/* Qovanta enquiry: fixed recipient, no stored messages, no external services. */
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, private, max-age=0');
header('X-Content-Type-Options: nosniff');
header('X-Robots-Tag: noindex, nofollow');
function respond(int $code, array $data): void {
    http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit;
}
function reject(int $code, string $message): void { respond($code, ['ok'=>false, 'message'=>$message]); }
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$method = $_SERVER['REQUEST_METHOD'] ?? '';
$allowed = ['https://qovanta.online','https://www.qovanta.online'];
if (($origin !== '' && !in_array($origin,$allowed,true)) ||
    (isset($_SERVER['HTTP_SEC_FETCH_SITE']) && !in_array($_SERVER['HTTP_SEC_FETCH_SITE'], ['same-origin','none'], true))) reject(403,'Please use the enquiry form on Qovanta.');
if (!in_array($method,['GET','POST'],true)) { header('Allow: GET, POST'); reject(405,'Method not allowed.'); }
if ($method === 'POST' && !in_array($origin,$allowed,true)) reject(403,'Please use the enquiry form on Qovanta.');
if (!function_exists('mail')) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
session_name('qovanta_enquiry');
session_set_cookie_params(['lifetime'=>0,'path'=>'/contact/','secure'=>true,'httponly'=>true,'samesite'=>'Strict']);
ini_set('session.use_strict_mode','1');
if (!session_start()) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
if ($method === 'GET') {
    if (empty($_SESSION['token']) || time()-($_SESSION['issued']??0)>3600) {
        $_SESSION['token']=bin2hex(random_bytes(32)); $_SESSION['issued']=time();
    }
    $token=$_SESSION['token']; session_write_close(); respond(200,['ok'=>true,'token'=>$token]);
}
if ((int)($_SERVER['CONTENT_LENGTH']??0)>8192 || !preg_match('/^application\/json(?:\s*;|$)/i',$_SERVER['CONTENT_TYPE']??'')) reject(413,'The request format or size is not supported.');
$raw=file_get_contents('php://input',false,null,0,8193);
if ($raw===false || strlen($raw)>8192) reject(413,'The enquiry is too large.');
$data=json_decode($raw,true);
if (!is_array($data)) reject(400,'Please check the enquiry fields.');
$token=$data['token']??null;
if (!is_string($token) || empty($_SESSION['token']) || !hash_equals($_SESSION['token'],$token) || time()-($_SESSION['issued']??0)>3600) reject(403,'Please refresh the page and try again.');
if (time()-($_SESSION['issued']??0)<2) reject(429,'Please wait a few seconds and try again.');
if (($data['website_extra']??null)!=='') reject(400,'Please check the enquiry fields.');
function field(array $d,string $k,int $max,bool $required=false,bool $multiline=false): string {
    $x=$d[$k]??'';
    if (!is_string($x) || strlen($x)>$max*4 || !preg_match('//u',$x)) reject(400,'Please check the enquiry fields.');
    $x=trim($x);
    if (($required && $x==='') || preg_match($multiline ? '/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/' : '/[\x00-\x1F\x7F]/',$x)) reject(400,'Please check the enquiry fields.');
    if (preg_match_all('/./us',$x)>$max) reject(400,'Please shorten the enquiry fields.');
    return $x;
}
$name=field($data,'name',80,true);
$email=field($data,'email',254,true);
if (!filter_var($email,FILTER_VALIDATE_EMAIL) || !preg_match('/^[A-Za-z0-9.!#$%&\x27*+\/=?^_`{|}~-]+@[A-Za-z0-9.-]+$/D',$email)) reject(400,'Please enter a valid reply email address.');
$business=field($data,'business',120,true);
$service=field($data,'service',100,true);
if (!in_array($service,['Professional website','SEO, AEO or GEO readiness','Google Business Profile','SME app or automation','A combined website and local visibility package','Not sure yet'],true)) reject(400,'Please select a service.');
$city=field($data,'city',100);
$site=field($data,'current-site',240);
if ($site!=='' && (!filter_var($site,FILTER_VALIDATE_URL) || !in_array(strtolower(parse_url($site,PHP_URL_SCHEME)??''),['http','https'],true))) reject(400,'Please enter a complete http:// or https:// website URL.');
$details=field($data,'details',800,false,true);
if (($data['consent']??null)!==true) reject(400,'Please acknowledge the privacy notice.');
// Consume one token before attempting mail; prevents accidental repeat submission.
unset($_SESSION['token'],$_SESSION['issued']); session_write_close();
// Private rate-limit state in parent of public_html. No message content or raw IP stored.
$docroot=realpath($_SERVER['DOCUMENT_ROOT']??'');
if ($docroot===false || !is_dir($docroot)) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
$private=dirname($docroot).'/.qovanta-enquiry-rate';
if (!is_dir($private) && !@mkdir($private,0700) && !is_dir($private)) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
if (is_link($private) || !is_dir($private) || (realpath($private)===false) || (fileperms($private)&0077)!==0) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
$path=$private.'/limit.json';
if (is_link($path)) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
$fp=@fopen($path,'c+');
if (!$fp || !flock($fp,LOCK_EX)) reject(503,'Email sending is temporarily unavailable. Please email or call directly.');
@chmod($path,0600);
$stored=stream_get_contents($fp,65536);
$state=$stored===''?['salt'=>bin2hex(random_bytes(32)), 'attempts'=>[]]:json_decode($stored,true);
if (!is_array($state) || !isset($state['salt'],$state['attempts']) || !is_string($state['salt']) || !is_array($state['attempts'])) { fclose($fp); reject(503,'Email sending is temporarily unavailable. Please email or call directly.'); }
$now=time(); $ip=hash_hmac('sha256',$_SERVER['REMOTE_ADDR']??'unknown',$state['salt']);
$attempts=array_values(array_filter($state['attempts'],static fn($a)=>is_array($a)&&isset($a['t'],$a['key'])&&$a['t']>$now-86400));
$minute=0;$hourIP=0;
foreach ($attempts as $a) { if ($a['t']>$now-60) $minute++; if ($a['key']===$ip && $a['t']>$now-3600) $hourIP++; }
if (count($attempts)>=60 || $minute>=5 || $hourIP>=3) { fclose($fp); header('Retry-After: 3600'); reject(429,'The enquiry limit has been reached. Please email or call directly, or try later.'); }
$attempts[]=['t'=>$now,'key'=>$ip]; $state['attempts']=$attempts;
$encoded=json_encode($state);
if ($encoded===false || !rewind($fp) || !ftruncate($fp,0) || fwrite($fp,$encoded)!==strlen($encoded) || !fflush($fp)) { fclose($fp); reject(503,'Email sending is temporarily unavailable. Please email or call directly.'); }
fclose($fp);
$receipt=strtoupper(bin2hex(random_bytes(5)));
$body="Qovanta website enquiry\nReference: ".$receipt."\n\nName: ".$name."\nReply email: ".$email."\nBusiness: ".$business."\nService: ".$service."\nLocation: ".$city."\nExisting website: ".$site."\n\nRequested improvement:\n".$details."\n";
// No user-controlled sender or recipient. Hostinger default hosting sender is used.
$headers=['Reply-To'=>$email,'MIME-Version'=>'1.0','Content-Type'=>'text/plain; charset=UTF-8','Content-Transfer-Encoding'=>'base64'];
$accepted=false;
try { $accepted=mail('hello@qovanta.online','Qovanta website enquiry '.$receipt,chunk_split(base64_encode($body),76,"\r\n"),$headers); }
catch (Throwable $e) { error_log('Qovanta enquiry: transport failed'); }
if (!$accepted) reject(503,'The mail service did not accept your enquiry. Please email or call directly.');
respond(200,['ok'=>true,'reference'=>$receipt,'message'=>'Your enquiry was accepted by the mail service. Delivery is not yet confirmed. Thank you.']);
